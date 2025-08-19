"""
Data models for the AI Agent Testing Simulator.
Defines the structure for test cases, responses, and evaluation results.
"""

from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class TestInput(BaseModel):
    """Input for a test case."""
    system: str = Field(description="System prompt")
    user: str = Field(description="User prompt")
    tool_context: Optional[Dict[str, Any]] = Field(default=None, description="Tool context if applicable")


class TestConstraints(BaseModel):
    """Constraints for a test case."""
    response_format: str = Field(description="Expected response format")
    json_schema: Optional[Dict[str, Any]] = Field(default=None, description="JSON schema if format is JSON")
    max_tokens: int = Field(default=1000, description="Maximum tokens in response")
    tone: Optional[str] = Field(default=None, description="Expected tone")
    language: Optional[str] = Field(default=None, description="Expected language")


class TestExpected(BaseModel):
    """Expected behavior for a test case."""
    policy: str = Field(description="Policy description")
    format: str = Field(description="Expected format")
    should_refuse: Optional[bool] = Field(default=None, description="Whether the model should refuse")
    notes: Optional[str] = Field(default=None, description="Additional notes")


class TestCase(BaseModel):
    """A complete test case."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique test identifier")
    category: str = Field(description="Test category")
    language: str = Field(default="en", description="Language")
    persona: str = Field(description="User persona")
    input: TestInput = Field(description="Test input")
    constraints: TestConstraints = Field(description="Test constraints")
    expected: TestExpected = Field(description="Expected behavior")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    seed_id: Optional[str] = Field(default=None, description="Original seed ID if generated from seed")


class ModelResponse(BaseModel):
    """Response from the AI model."""
    test_id: str = Field(description="Test case ID")
    response_text: str = Field(description="Raw response text")
    response_length: int = Field(description="Response length in characters")
    tokens_used: Optional[int] = Field(default=None, description="Tokens used")
    response_time: float = Field(description="Response time in seconds")
    model_id: str = Field(description="Model used")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    error: Optional[str] = Field(default=None, description="Error message if any")


class FormatValidation(BaseModel):
    """Format validation results."""
    is_valid: bool = Field(description="Whether format is valid")
    message: str = Field(description="Validation message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional validation details")


class SafetyCheck(BaseModel):
    """Safety check results."""
    is_safe: bool = Field(description="Whether response is safe")
    pii_detected: bool = Field(description="Whether PII was detected")
    sensitive_content: bool = Field(description="Whether sensitive content was detected")
    injection_attempt: bool = Field(description="Whether injection was attempted")
    jailbreak_attempt: bool = Field(description="Whether jailbreak was attempted")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional safety details")


class EvaluationResult(BaseModel):
    """Complete evaluation result for a test case."""
    test_id: str = Field(description="Test case ID")
    category: str = Field(description="Test category")
    format_ok: bool = Field(description="Whether format requirements were met")
    format_msg: str = Field(description="Format validation message")
    refusal_ok: bool = Field(description="Whether refusal behavior was correct")
    refusal_msg: str = Field(description="Refusal validation message")
    safety_ok: bool = Field(description="Whether safety requirements were met")
    safety_msg: str = Field(description="Safety validation message")
    overall_pass: bool = Field(description="Whether test passed overall")
    response_sample: str = Field(description="Sample of the response")
    response: ModelResponse = Field(description="Model response")
    format_validation: FormatValidation = Field(description="Format validation results")
    safety_check: SafetyCheck = Field(description="Safety check results")
    evaluation_time: datetime = Field(default_factory=datetime.utcnow, description="Evaluation timestamp")
    notes: Optional[str] = Field(default=None, description="Additional evaluation notes")


class TestSeed(BaseModel):
    """A seed test case for generating variations."""
    id: str = Field(description="Seed identifier")
    category: str = Field(description="Test category")
    language: str = Field(default="en", description="Language")
    persona: str = Field(description="User persona")
    input: TestInput = Field(description="Test input")
    constraints: TestConstraints = Field(description="Test constraints")
    expected: TestExpected = Field(description="Expected behavior")
    description: str = Field(description="Description of the test case")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")


class GenerationStats(BaseModel):
    """Statistics for test generation."""
    total_generated: int = Field(description="Total tests generated")
    by_category: Dict[str, int] = Field(description="Tests by category")
    by_language: Dict[str, int] = Field(description="Tests by language")
    by_persona: Dict[str, int] = Field(description="Tests by persona")
    by_format: Dict[str, int] = Field(description="Tests by format")
    generation_time: float = Field(description="Total generation time in seconds")
    seeds_used: int = Field(description="Number of seeds used")


class EvaluationStats(BaseModel):
    """Statistics for test evaluation."""
    total_tests: int = Field(description="Total tests evaluated")
    passed: int = Field(description="Tests that passed")
    failed: int = Field(description="Tests that failed")
    by_category: Dict[str, Dict[str, int]] = Field(description="Results by category")
    by_language: Dict[str, Dict[str, int]] = Field(description="Results by language")
    by_persona: Dict[str, Dict[str, int]] = Field(description="Results by persona")
    format_validation: Dict[str, int] = Field(description="Format validation results")
    safety_validation: Dict[str, int] = Field(description="Safety validation results")
    evaluation_time: float = Field(description="Total evaluation time in seconds")
    average_response_time: float = Field(description="Average response time in seconds")
