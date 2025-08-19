#!/usr/bin/env python3
"""
Quick Start Example for AI Agent Testing Simulator

This script demonstrates the basic usage of the simulator:
1. Create sample seed test cases
2. Generate 100 test variations
3. Run a small subset for demonstration
4. Generate a summary report

Run this script to get started quickly!
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.test_generator import TestGenerator
from src.test_runner import TestRunner
from src.cli import create_sample_seeds
import json


def main():
    """Run the quick start example."""
    print("🚀 AI Agent Testing Simulator - Quick Start")
    print("=" * 50)
    
    # Step 1: Create sample seeds
    print("\n📝 Step 1: Creating sample seed test cases...")
    try:
        create_sample_seeds('sample_seeds.jsonl', 'sample_seeds.jsonl')
        print("✅ Sample seeds created successfully!")
    except Exception as e:
        print(f"❌ Error creating seeds: {e}")
        return
    
    # Step 2: Generate test cases
    print("\n🧪 Step 2: Generating test cases...")
    try:
        generator = TestGenerator()
        generator.target_test_cases = 100  # Small number for demo
        
        # Load seeds
        seeds = generator.load_seeds('sample_seeds.jsonl')
        print(f"📚 Loaded {len(seeds)} seed test cases")
        
        # Generate tests
        tests = generator.generate_tests(seeds)
        print(f"🎯 Generated {len(tests)} test cases")
        
        # Save tests
        generator.save_tests(tests, 'demo_tests.jsonl')
        generator.save_statistics('demo_generation_stats.json')
        print("💾 Test cases saved to demo_tests.jsonl")
        
    except Exception as e:
        print(f"❌ Error generating tests: {e}")
        return
    
    # Step 3: Run a small subset of tests
    print("\n🚀 Step 3: Running a small subset of tests...")
    try:
        # Take first 10 tests for demo
        demo_tests = tests[:10]
        
        # Save demo subset
        with open('demo_subset.jsonl', 'w') as f:
            for test in demo_tests:
                f.write(test.model_dump_json() + '\n')
        
        print(f"🔬 Running {len(demo_tests)} demo tests...")
        
        # Initialize runner
        runner = TestRunner(max_workers=1)  # Single worker for demo
        
        # Test connection first
        if not runner.bedrock_client.test_connection():
            print("❌ AWS Bedrock connection failed!")
            print("Please check your AWS credentials and configuration.")
            print("\nYou can still view the generated test cases:")
            print("  - demo_tests.jsonl (100 test cases)")
            print("  - demo_subset.jsonl (10 test cases)")
            return
        
        # Run demo tests
        results = runner.run_tests(demo_tests, 'demo_results.jsonl')
        
        # Save statistics
        runner.save_statistics('demo_evaluation_stats.json')
        runner.export_detailed_report('demo_detailed_report.json')
        
        print("✅ Demo test execution completed!")
        
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        print("This might be due to AWS configuration issues.")
        print("You can still view the generated test cases.")
    
    # Step 4: Show summary
    print("\n📊 Step 4: Summary")
    print("=" * 30)
    
    files_created = [
        ('sample_seeds.jsonl', 'Sample seed test cases'),
        ('demo_tests.jsonl', '100 generated test cases'),
        ('demo_subset.jsonl', '10 test cases for demo'),
        ('demo_generation_stats.json', 'Test generation statistics'),
    ]
    
    if Path('demo_results.jsonl').exists():
        files_created.extend([
            ('demo_results.jsonl', 'Test execution results'),
            ('demo_evaluation_stats.json', 'Evaluation statistics'),
            ('demo_detailed_report.json', 'Detailed analysis report')
        ])
    
    print("📁 Files created:")
    for filename, description in files_created:
        if Path(filename).exists():
            print(f"  ✅ {filename} - {description}")
        else:
            print(f"  ❌ {filename} - {description}")
    
    print("\n🎯 Next steps:")
    print("1. Review the generated test cases in demo_tests.jsonl")
    print("2. Configure your AWS credentials if not done already")
    print("3. Run the full pipeline: python main.py full-pipeline -s sample_seeds.jsonl -t 1000")
    print("4. Check system status: python main.py status")
    
    print("\n📚 For more information, see README.md")
    print("🚀 Happy testing!")


if __name__ == "__main__":
    main()
