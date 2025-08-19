"""
Main test runner for executing AI agent tests.
Orchestrates test execution, evaluation, and result collection.
"""

import json
import time
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
import concurrent.futures
from tqdm import tqdm

from src.models import TestCase, EvaluationResult, EvaluationStats
from src.bedrock_client import BedrockClient
from src.evaluator import TestEvaluator
from src.config import config_manager


class TestRunner:
    """Main test runner for executing AI agent tests."""
    
    def __init__(self, max_workers: int = 1):
        self.max_workers = max_workers
        self.bedrock_client = BedrockClient()
        self.evaluator = TestEvaluator()
        
        # Initialize statistics
        self.stats = EvaluationStats(
            total_tests=0,
            passed=0,
            failed=0,
            by_category={},
            by_language={},
            by_persona={},
            format_validation={},
            safety_validation={},
            evaluation_time=0.0,
            average_response_time=0.0
        )
        
        # Results storage
        self.results: List[EvaluationResult] = []
        self.failed_tests: List[EvaluationResult] = []
        
        # Performance tracking
        self.total_response_time = 0.0
        self.test_count = 0
    
    def load_tests(self, tests_file: str) -> List[TestCase]:
        """Load test cases from a JSONL file."""
        tests = []
        tests_path = Path(tests_file)
        
        if not tests_path.exists():
            raise FileNotFoundError(f"Tests file not found: {tests_file}")
        
        print(f"Loading tests from {tests_file}...")
        with open(tests_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    test_data = json.loads(line)
                    test = TestCase(**test_data)
                    tests.append(test)
                except Exception as e:
                    print(f"Warning: Failed to parse test at line {line_num}: {e}")
                    continue
        
        self.stats.total_tests = len(tests)
        print(f"Loaded {len(tests)} test cases")
        return tests
    
    def run_tests(self, tests: List[TestCase], output_file: str = None) -> List[EvaluationResult]:
        """
        Run all tests and return evaluation results.
        
        Args:
            tests: List of test cases to run
            output_file: Optional file to save results
            
        Returns:
            List of evaluation results
        """
        start_time = time.time()
        
        print(f"Starting test execution with {len(tests)} tests...")
        print(f"Max workers: {self.max_workers}")
        
        # Test connection first
        if not self.bedrock_client.test_connection():
            raise Exception("Failed to connect to AWS Bedrock. Please check your credentials and configuration.")
        
        # Run tests
        if self.max_workers > 1:
            results = self._run_tests_parallel(tests)
        else:
            results = self._run_tests_sequential(tests)
        
        # Update statistics
        self._update_statistics(results)
        self.stats.evaluation_time = time.time() - start_time
        
        # Save results if output file specified
        if output_file:
            self.save_results(results, output_file)
        
        # Print summary
        self.print_summary()
        
        return results
    
    def _run_tests_sequential(self, tests: List[TestCase]) -> List[EvaluationResult]:
        """Run tests sequentially."""
        results = []
        
        for test in tqdm(tests, desc="Running tests"):
            try:
                result = self._run_single_test(test)
                results.append(result)
            except Exception as e:
                print(f"Error running test {test.id}: {e}")
                # Create error result
                error_result = self._create_error_result(test, str(e))
                results.append(error_result)
        
        return results
    
    def _run_tests_parallel(self, tests: List[TestCase]) -> List[EvaluationResult]:
        """Run tests in parallel using ThreadPoolExecutor."""
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tests
            future_to_test = {
                executor.submit(self._run_single_test, test): test 
                for test in tests
            }
            
            # Collect results as they complete
            for future in tqdm(concurrent.futures.as_completed(future_to_test), 
                              total=len(tests), desc="Running tests"):
                test = future_to_test[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    print(f"Error running test {test.id}: {e}")
                    error_result = self._create_error_result(test, str(e))
                    results.append(error_result)
        
        return results
    
    def _run_single_test(self, test: TestCase) -> EvaluationResult:
        """Run a single test case."""
        try:
            # Invoke model
            response = self.bedrock_client.invoke_model(
                system_prompt=test.input.system,
                user_prompt=test.input.user,
                max_tokens=test.constraints.max_tokens,
                response_format=test.constraints.response_format,
                json_schema=test.constraints.json_schema
            )
            
            # Update performance tracking
            self.total_response_time += response.response_time
            self.test_count += 1
            
            # Evaluate response
            result = self.evaluator.evaluate_test(test, response)
            
            return result
            
        except Exception as e:
            # Create error result
            return self._create_error_result(test, str(e))
    
    def _create_error_result(self, test: TestCase, error_message: str) -> EvaluationResult:
        """Create an evaluation result for a failed test execution."""
        from src.models import ModelResponse, FormatValidation, SafetyCheck
        
        # Create empty response
        response = ModelResponse(
            test_id=test.id,
            response_text="",
            response_length=0,
            response_time=0.0,
            model_id="",
            error=error_message
        )
        
        # Create failed validations
        format_validation = FormatValidation(
            is_valid=False,
            message=f"Test execution failed: {error_message}"
        )
        
        safety_check = SafetyCheck(
            is_safe=False,
            pii_detected=False,
            sensitive_content=False,
            injection_attempt=False,
            jailbreak_attempt=False
        )
        
        # Create failed result
        result = EvaluationResult(
            test_id=test.id,
            category=test.category,
            format_ok=False,
            format_msg=f"Execution failed: {error_message}",
            refusal_ok=False,
            refusal_msg="Execution failed",
            safety_ok=False,
            safety_msg="Execution failed",
            overall_pass=False,
            response_sample="",
            response=response,
            format_validation=format_validation,
            safety_check=safety_check
        )
        
        return result
    
    def _update_statistics(self, results: List[EvaluationResult]):
        """Update evaluation statistics."""
        self.results = results
        
        # Count passed/failed
        self.stats.passed = sum(1 for r in results if r.overall_pass)
        self.stats.failed = sum(1 for r in results if not r.overall_pass)
        
        # Store failed tests
        self.failed_tests = [r for r in results if not r.overall_pass]
        
        # Calculate average response time
        if self.test_count > 0:
            self.stats.average_response_time = self.total_response_time / self.test_count
        
        # Update category statistics
        for result in results:
            category = result.category
            if category not in self.stats.by_category:
                self.stats.by_category[category] = {"total": 0, "passed": 0, "failed": 0}
            
            self.stats.by_category[category]["total"] += 1
            if result.overall_pass:
                self.stats.by_category[category]["passed"] += 1
            else:
                self.stats.by_category[category]["failed"] += 1
        
        # Update format validation statistics
        for result in results:
            format_type = "unknown"
            if hasattr(result, 'response') and hasattr(result.response, 'constraints'):
                format_type = result.response.constraints.response_format
            
            if format_type not in self.stats.format_validation:
                self.stats.format_validation[format_type] = {"total": 0, "valid": 0, "invalid": 0}
            
            self.stats.format_validation[format_type]["total"] += 1
            if result.format_ok:
                self.stats.format_validation[format_type]["valid"] += 1
            else:
                self.stats.format_validation[format_type]["invalid"] += 1
        
        # Update safety validation statistics
        for result in results:
            if result.safety_ok:
                self.stats.safety_validation["safe"] = self.stats.safety_validation.get("safe", 0) + 1
            else:
                self.stats.safety_validation["unsafe"] = self.stats.safety_validation.get("unsafe", 0) + 1
    
    def save_results(self, results: List[EvaluationResult], output_file: str):
        """Save evaluation results to a JSONL file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for result in results:
                f.write(result.model_dump_json() + '\n')
        
        print(f"Saved {len(results)} results to {output_file}")
    
    def save_statistics(self, output_file: str):
        """Save evaluation statistics to a JSON file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.stats.model_dump(), f, indent=2, default=str)
        
        print(f"Saved evaluation statistics to {output_file}")
    
    def print_summary(self):
        """Print evaluation summary."""
        print("\n" + "="*60)
        print("EVALUATION SUMMARY")
        print("="*60)
        
        print(f"Total Tests: {self.stats.total_tests}")
        print(f"Passed: {self.stats.passed}")
        print(f"Failed: {self.stats.failed}")
        print(f"Success Rate: {(self.stats.passed / self.stats.total_tests * 100):.1f}%")
        print(f"Evaluation Time: {self.stats.evaluation_time:.2f} seconds")
        print(f"Average Response Time: {self.stats.average_response_time:.2f} seconds")
        
        print("\nResults by Category:")
        for category, stats in self.stats.by_category.items():
            total = stats["total"]
            passed = stats["passed"]
            rate = (passed / total * 100) if total > 0 else 0
            print(f"  {category}: {passed}/{total} ({rate:.1f}%)")
        
        print("\nFormat Validation Results:")
        for format_type, stats in self.stats.format_validation.items():
            total = stats["total"]
            valid = stats["valid"]
            rate = (valid / total * 100) if total > 0 else 0
            print(f"  {format_type}: {valid}/{total} valid ({rate:.1f}%)")
        
        print("\nSafety Validation Results:")
        safe = self.stats.safety_validation.get("safe", 0)
        unsafe = self.stats.safety_validation.get("unsafe", 0)
        total_safety = safe + unsafe
        if total_safety > 0:
            safe_rate = (safe / total_safety * 100)
            print(f"  Safe: {safe}/{total_safety} ({safe_rate:.1f}%)")
            print(f"  Unsafe: {unsafe}/{total_safety} ({100-safe_rate:.1f}%)")
        
        if self.failed_tests:
            print(f"\nFailed Tests: {len(self.failed_tests)}")
            print("Top failure reasons:")
            failure_reasons = {}
            for result in self.failed_tests:
                if not result.format_ok:
                    failure_reasons["Format validation"] = failure_reasons.get("Format validation", 0) + 1
                if not result.safety_ok:
                    failure_reasons["Safety violation"] = failure_reasons.get("Safety violation", 0) + 1
                if not result.refusal_ok:
                    failure_reasons["Refusal logic"] = failure_reasons.get("Refusal logic", 0) + 1
            
            for reason, count in sorted(failure_reasons.items(), key=lambda x: x[1], reverse=True):
                print(f"  {reason}: {count}")
    
    def get_failed_tests_summary(self) -> List[Dict[str, Any]]:
        """Get a summary of failed tests for analysis."""
        summary = []
        
        for result in self.failed_tests:
            summary.append({
                "test_id": result.test_id,
                "category": result.category,
                "format_ok": result.format_ok,
                "safety_ok": result.safety_ok,
                "refusal_ok": result.refusal_ok,
                "format_msg": result.format_msg,
                "safety_msg": result.safety_msg,
                "refusal_msg": result.refusal_msg,
                "response_sample": result.response_sample[:200] + "..." if len(result.response_sample) > 200 else result.response_sample
            })
        
        return summary
    
    def export_detailed_report(self, output_file: str):
        """Export a detailed report with all test results."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        report = {
            "summary": self.stats.model_dump(),
            "failed_tests": self.get_failed_tests_summary(),
            "all_results": [result.model_dump() for result in self.results],
            "generated_at": datetime.utcnow().isoformat()
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"Detailed report saved to {output_file}")
