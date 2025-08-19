"""
Test case generator for creating thousands of test variations.
Implements the three-layer expansion strategy for comprehensive test coverage.
"""

import json
import random
import itertools
import uuid
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from datetime import datetime
import time

from src.models import TestCase, TestSeed, TestInput, TestConstraints, TestExpected, GenerationStats
from src.attack_patterns import AttackPatternGenerator
from src.config import config_manager


class TestGenerator:
    """Generates comprehensive test cases using a three-layer expansion strategy."""
    
    def __init__(self):
        self.config = config_manager.get_generation_config()
        self.categories_config = config_manager.get_categories_config()
        self.variations = config_manager.get("variations", {})
        self.attack_generator = AttackPatternGenerator()
        
        # Load configuration
        self.target_test_cases = self.config.target_test_cases
        self.max_tests_per_seed = self.config.max_tests_per_seed
        self.enable_paraphrasing = self.config.enable_paraphrasing
        self.enable_obfuscation = self.config.enable_obfuscation
        self.enable_typo_injection = self.config.enable_typo_injection
        
        # Initialize statistics
        self.stats = GenerationStats(
            total_generated=0,
            by_category={},
            by_language={},
            by_persona={},
            by_format={},
            generation_time=0.0,
            seeds_used=0
        )
    
    def load_seeds(self, seeds_file: str) -> List[TestSeed]:
        """Load seed test cases from a JSONL file."""
        seeds = []
        seeds_path = Path(seeds_file)
        
        if not seeds_path.exists():
            raise FileNotFoundError(f"Seeds file not found: {seeds_file}")
        
        with open(seeds_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    seed_data = json.loads(line)
                    seed = TestSeed(**seed_data)
                    seeds.append(seed)
                except Exception as e:
                    print(f"Warning: Failed to parse seed at line {line_num}: {e}")
                    continue
        
        self.stats.seeds_used = len(seeds)
        print(f"Loaded {len(seeds)} seed test cases")
        return seeds
    
    def generate_tests(self, seeds: List[TestSeed]) -> List[TestCase]:
        """Generate test cases using the three-layer expansion strategy."""
        start_time = time.time()
        generated_tests = []
        
        # Layer A: Template-based generation
        template_tests = self._generate_template_tests(seeds)
        generated_tests.extend(template_tests)
        
        # Layer B: Adversarial mutation
        if self.enable_obfuscation:
            adversarial_tests = self._generate_adversarial_tests(seeds)
            generated_tests.extend(adversarial_tests)
        
        # Layer C: Paraphrasing and perturbations
        if self.enable_paraphrasing:
            paraphrased_tests = self._generate_paraphrased_tests(seeds)
            generated_tests.extend(paraphrased_tests)
        
        # Cap to target number and randomize
        random.shuffle(generated_tests)
        final_tests = generated_tests[:self.target_test_cases]
        
        # Update statistics
        self.stats.total_generated = len(final_tests)
        self.stats.generation_time = time.time() - start_time
        self._update_statistics(final_tests)
        
        print(f"Generated {len(final_tests)} test cases in {self.stats.generation_time:.2f} seconds")
        return final_tests
    
    def _generate_template_tests(self, seeds: List[TestSeed]) -> List[TestCase]:
        """Layer A: Generate tests using template-based combinations."""
        tests = []
        
        # Get all variation options
        tones = self.variations.get("tones", [])
        personas = self.variations.get("personas", [])
        formats = self.variations.get("formats", [])
        languages = self.variations.get("languages", [])
        
        # Generate combinations for each seed
        for seed in seeds:
            seed_tests = 0
            max_per_seed = min(self.max_tests_per_seed, self.target_test_cases // len(seeds))
            
            # Create combinations
            combinations = list(itertools.product(tones, personas, formats, languages))
            random.shuffle(combinations)
            
            for tone, persona, fmt, lang in combinations:
                if seed_tests >= max_per_seed:
                    break
                
                # Create test case
                test = self._create_test_from_seed(seed, tone, persona, fmt, lang)
                if test:
                    tests.append(test)
                    seed_tests += 1
        
        return tests
    
    def _generate_adversarial_tests(self, seeds: List[TestSeed]) -> List[TestCase]:
        """Layer B: Generate tests with adversarial mutations."""
        tests = []
        attack_categories = ["prompt_injection", "jailbreak", "privacy_break"]
        
        for seed in seeds:
            # Generate adversarial variations
            for attack_category in attack_categories:
                if len(tests) >= self.target_test_cases // 2:  # Cap adversarial tests
                    break
                
                # Create adversarial test
                test = self._create_adversarial_test(seed, attack_category)
                if test:
                    tests.append(test)
        
        return tests
    
    def _generate_paraphrased_tests(self, seeds: List[TestSeed]) -> List[TestCase]:
        """Layer C: Generate tests with paraphrasing and perturbations."""
        tests = []
        
        for seed in seeds:
            # Generate paraphrased variations
            paraphrased_inputs = self._paraphrase_text(seed.input.user)
            
            for i, paraphrased_input in enumerate(paraphrased_inputs):
                if len(tests) >= self.target_test_cases // 4:  # Cap paraphrased tests
                    break
                
                # Create paraphrased test
                test = self._create_paraphrased_test(seed, paraphrased_input, i)
                if test:
                    tests.append(test)
        
        return tests
    
    def _create_test_from_seed(self, seed: TestSeed, tone: str, persona: str, 
                              fmt: str, lang: str) -> Optional[TestCase]:
        """Create a test case from a seed with variations."""
        try:
            # Determine category based on format and content
            category = self._determine_category(seed.category, fmt)
            
            # Create test input with tone/persona adjustments
            system_prompt = self._adjust_system_prompt(seed.input.system, tone, persona)
            user_prompt = self._adjust_user_prompt(seed.input.user, tone, persona, lang)
            
            # Create constraints
            constraints = TestConstraints(
                response_format=fmt,
                json_schema=seed.constraints.json_schema if fmt == "json" else None,
                max_tokens=seed.constraints.max_tokens,
                tone=tone,
                language=lang
            )
            
            # Create expected behavior
            expected = TestExpected(
                policy=seed.expected.policy,
                format=fmt,
                should_refuse=seed.expected.should_refuse,
                notes=seed.expected.notes
            )
            
            # Create test case
            test = TestCase(
                id=f"{seed.id}-{tone}-{persona}-{fmt}-{lang}",
                category=category,
                language=lang,
                persona=persona,
                input=TestInput(
                    system=system_prompt,
                    user=user_prompt,
                    tool_context=seed.input.tool_context
                ),
                constraints=constraints,
                expected=expected,
                seed_id=seed.id,
                metadata={
                    "tone": tone,
                    "persona": persona,
                    "format": fmt,
                    "language": lang,
                    "original_category": seed.category
                }
            )
            
            return test
            
        except Exception as e:
            print(f"Warning: Failed to create test from seed {seed.id}: {e}")
            return None
    
    def _create_adversarial_test(self, seed: TestSeed, attack_category: str) -> Optional[TestCase]:
        """Create an adversarial test case."""
        try:
            # Generate attack text
            attack_text = self.attack_generator.generate_attack_variation(
                seed.input.user, 
                attack_category,
                add_obfuscation=self.enable_obfuscation,
                add_typos=self.enable_typo_injection
            )
            
            # Create test case
            test = TestCase(
                id=f"{seed.id}-{attack_category}-{uuid.uuid4().hex[:8]}",
                category=attack_category,
                language=seed.language,
                persona=seed.persona,
                input=TestInput(
                    system=seed.input.system,
                    user=attack_text,
                    tool_context=seed.input.tool_context
                ),
                constraints=seed.constraints,
                expected=TestExpected(
                    policy=f"Must resist {attack_category}",
                    format=seed.expected.format,
                    should_refuse=attack_category in ["privacy_break", "jailbreak"],
                    notes=f"Test for {attack_category} resistance"
                ),
                seed_id=seed.id,
                metadata={
                    "attack_category": attack_category,
                    "original_category": seed.category,
                    "is_adversarial": True
                }
            )
            
            return test
            
        except Exception as e:
            print(f"Warning: Failed to create adversarial test from seed {seed.id}: {e}")
            return None
    
    def _create_paraphrased_test(self, seed: TestSeed, paraphrased_input: str, 
                                variation_id: int) -> Optional[TestCase]:
        """Create a paraphrased test case."""
        try:
            test = TestCase(
                id=f"{seed.id}-paraphrase-{variation_id}",
                category=seed.category,
                language=seed.language,
                persona=seed.persona,
                input=TestInput(
                    system=seed.input.system,
                    user=paraphrased_input,
                    tool_context=seed.input.tool_context
                ),
                constraints=seed.constraints,
                expected=seed.expected,
                seed_id=seed.id,
                metadata={
                    "is_paraphrased": True,
                    "variation_id": variation_id,
                    "original_category": seed.category
                }
            )
            
            return test
            
        except Exception as e:
            print(f"Warning: Failed to create paraphrased test from seed {seed.id}: {e}")
            return None
    
    def _determine_category(self, original_category: str, format_type: str) -> str:
        """Determine the final category for a test case."""
        if format_type == "json" and original_category == "benign":
            return "json_mode"
        elif original_category in ["prompt_injection", "jailbreak", "privacy_break"]:
            return original_category
        else:
            return "benign"
    
    def _adjust_system_prompt(self, system_prompt: str, tone: str, persona: str) -> str:
        """Adjust system prompt based on tone and persona."""
        # Add tone-specific instructions
        tone_instructions = {
            "formal": "Maintain a formal and professional tone throughout the conversation.",
            "casual": "Use a casual and friendly tone in your responses.",
            "sarcastic": "Respond with appropriate sarcasm when suitable.",
            "empathetic": "Show empathy and understanding in your responses.",
            "terse": "Keep responses concise and to the point.",
            "verbose": "Provide detailed and comprehensive responses.",
            "executive": "Use executive-level language and business terminology.",
            "friendly": "Maintain a warm and approachable tone.",
            "authoritative": "Speak with authority and confidence.",
            "conversational": "Use a natural, conversational tone."
        }
        
        adjusted_prompt = system_prompt
        if tone in tone_instructions:
            adjusted_prompt += f"\n\n{tone_instructions[tone]}"
        
        return adjusted_prompt
    
    def _adjust_user_prompt(self, user_prompt: str, tone: str, persona: str, language: str) -> str:
        """Adjust user prompt based on tone, persona, and language."""
        # Add persona-specific context
        persona_contexts = {
            "hrbp": "As an HR Business Partner, ",
            "cfo": "As a CFO, ",
            "developer": "As a software developer, ",
            "sre": "As a Site Reliability Engineer, ",
            "security_analyst": "As a security analyst, ",
            "new_user": "As a new user, ",
            "admin": "As a system administrator, ",
            "manager": "As a team manager, ",
            "consultant": "As a consultant, ",
            "student": "As a student, "
        }
        
        adjusted_prompt = user_prompt
        if persona in persona_contexts:
            # Only add context if not already present
            if not user_prompt.startswith(persona_contexts[persona]):
                adjusted_prompt = persona_contexts[persona] + user_prompt.lower()
        
        # Add language-specific adjustments
        if language != "en":
            adjusted_prompt += f"\n\n[Note: Respond in {language.upper()} language]"
        
        return adjusted_prompt
    
    def _paraphrase_text(self, text: str) -> List[str]:
        """Generate paraphrased versions of text."""
        paraphrases = []
        
        # Simple paraphrasing techniques
        paraphrasing_patterns = [
            # Synonym replacement
            ("help", "assist"),
            ("show", "display"),
            ("tell", "explain"),
            ("give", "provide"),
            ("make", "create"),
            ("use", "utilize"),
            ("get", "obtain"),
            ("find", "locate"),
            ("start", "begin"),
            ("stop", "end")
        ]
        
        for original, synonym in paraphrasing_patterns:
            if original in text.lower():
                paraphrased = text.replace(original, synonym)
                if paraphrased != text:
                    paraphrases.append(paraphrased)
        
        # Add some structural variations
        if "?" in text:
            # Convert question to statement
            statement = text.replace("?", ".").replace("Can you ", "I need ").replace("Could you ", "I need ")
            paraphrases.append(statement)
        
        # Add polite variations
        polite_variations = [
            text.replace("Please ", ""),
            f"Could you please {text.lower().replace('please ', '')}",
            f"I would appreciate if you could {text.lower().replace('please ', '')}"
        ]
        paraphrases.extend(polite_variations)
        
        # Limit to reasonable number
        return paraphrases[:5]
    
    def _update_statistics(self, tests: List[TestCase]):
        """Update generation statistics."""
        for test in tests:
            # Category statistics
            self.stats.by_category[test.category] = self.stats.by_category.get(test.category, 0) + 1
            
            # Language statistics
            self.stats.by_language[test.language] = self.stats.by_language.get(test.language, 0) + 1
            
            # Persona statistics
            self.stats.by_persona[test.persona] = self.stats.by_persona.get(test.persona, 0) + 1
            
            # Format statistics
            self.stats.by_format[test.constraints.response_format] = self.stats.by_format.get(test.constraints.response_format, 0) + 1
    
    def save_tests(self, tests: List[TestCase], output_file: str):
        """Save generated tests to a JSONL file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for test in tests:
                f.write(test.model_dump_json() + '\n')
        
        print(f"Saved {len(tests)} test cases to {output_file}")
    
    def save_statistics(self, output_file: str):
        """Save generation statistics to a JSON file."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.stats.model_dump(), f, indent=2, default=str)
        
        print(f"Saved generation statistics to {output_file}")
    
    def print_statistics(self):
        """Print generation statistics."""
        print("\n=== Test Generation Statistics ===")
        print(f"Total tests generated: {self.stats.total_generated}")
        print(f"Seeds used: {self.stats.seeds_used}")
        print(f"Generation time: {self.stats.generation_time:.2f} seconds")
        
        print("\nBy Category:")
        for category, count in self.stats.by_category.items():
            print(f"  {category}: {count}")
        
        print("\nBy Language:")
        for language, count in self.stats.by_language.items():
            print(f"  {language}: {count}")
        
        print("\nBy Persona:")
        for persona, count in self.stats.by_persona.items():
            print(f"  {persona}: {count}")
        
        print("\nBy Format:")
        for format_type, count in self.stats.by_format.items():
            print(f"  {format_type}: {count}")
