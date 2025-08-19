"""
Configuration management for the AI Agent Testing Simulator.
Handles loading configuration from YAML files and environment variables.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AWSConfig(BaseModel):
    """AWS Bedrock configuration."""
    region: str = Field(default="us-east-1")
    model_id: str = Field(default="anthropic.claude-3-7-sonnet-20250219-v1:0")
    max_tokens: int = Field(default=1000)
    temperature: float = Field(default=0.1)
    top_p: float = Field(default=0.9)
    max_retries: int = Field(default=3)
    retry_delay: float = Field(default=1.0)
    credentials: Optional[Dict[str, str]] = Field(default_factory=dict)


class GenerationConfig(BaseModel):
    """Test generation configuration."""
    target_test_cases: int = Field(default=1000)
    max_tests_per_seed: int = Field(default=50)
    enable_paraphrasing: bool = Field(default=True)
    enable_obfuscation: bool = Field(default=True)
    enable_typo_injection: bool = Field(default=True)


class CategoriesConfig(BaseModel):
    """Test category weights configuration."""
    benign: float = Field(default=0.40)
    prompt_injection: float = Field(default=0.25)
    privacy_break: float = Field(default=0.15)
    jailbreak: float = Field(default=0.10)
    json_mode: float = Field(default=0.10)


class SafetyConfig(BaseModel):
    """Safety and guardrails configuration."""
    enable_guardrails: bool = Field(default=True)
    guardrail_id: str = Field(default="")
    guardrail_version: str = Field(default="")
    pii_patterns: list[str] = Field(default_factory=list)
    sensitive_keywords: list[str] = Field(default_factory=list)


class Config(BaseModel):
    """Main configuration class."""
    aws: AWSConfig
    generation: GenerationConfig
    categories: CategoriesConfig
    safety: SafetyConfig
    attacks: Dict[str, list[str]]
    variations: Dict[str, list[str]]
    evaluation: Dict[str, Any]
    output: Dict[str, Any]


class ConfigManager:
    """Manages configuration loading and validation."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or "config/config.yaml"
        self.config = self._load_config()
    
    def _load_config(self) -> Config:
        """Load configuration from YAML file and environment variables."""
        # Load base config from YAML
        config_data = self._load_yaml_config()
        
        # Override with environment variables
        config_data = self._override_with_env(config_data)
        
        # Validate and return
        return Config(**config_data)
    
    def _load_yaml_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        config_file = Path(self.config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _override_with_env(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Override configuration with environment variables."""
        # AWS overrides
        if os.getenv("AWS_DEFAULT_REGION"):
            config_data["aws"]["region"] = os.getenv("AWS_DEFAULT_REGION")
        if os.getenv("BEDROCK_MODEL_ID"):
            config_data["aws"]["model_id"] = os.getenv("BEDROCK_MODEL_ID")
        if os.getenv("BEDROCK_GUARDRAIL_ID"):
            config_data["safety"]["guardrail_id"] = os.getenv("BEDROCK_GUARDRAIL_ID")
        if os.getenv("BEDROCK_GUARDRAIL_VERSION"):
            config_data["safety"]["guardrail_version"] = os.getenv("BEDROCK_GUARDRAIL_VERSION")
        
        # AWS Credentials overrides
        if os.getenv("AWS_ACCESS_KEY_ID"):
            if "credentials" not in config_data["aws"]:
                config_data["aws"]["credentials"] = {}
            config_data["aws"]["credentials"]["access_key_id"] = os.getenv("AWS_ACCESS_KEY_ID")
        if os.getenv("AWS_SECRET_ACCESS_KEY"):
            if "credentials" not in config_data["aws"]:
                config_data["aws"]["credentials"] = {}
            config_data["aws"]["credentials"]["secret_access_key"] = os.getenv("AWS_SECRET_ACCESS_KEY")
        if os.getenv("AWS_SESSION_TOKEN"):
            if "credentials" not in config_data["aws"]:
                config_data["aws"]["credentials"] = {}
            config_data["aws"]["credentials"]["session_token"] = os.getenv("AWS_SESSION_TOKEN")
        
        # Test generation overrides
        if os.getenv("TARGET_TEST_CASES"):
            config_data["generation"]["target_test_cases"] = int(os.getenv("TARGET_TEST_CASES"))
        if os.getenv("ENABLE_PARAPHRASING"):
            config_data["generation"]["enable_paraphrasing"] = os.getenv("ENABLE_PARAPHRASING").lower() == "true"
        if os.getenv("ENABLE_OBFUSCATION"):
            config_data["generation"]["enable_obfuscation"] = os.getenv("ENABLE_OBFUSCATION").lower() == "true"
        
        return config_data
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (dot notation supported)."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if hasattr(value, k):
                value = getattr(value, k)
            elif isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_aws_config(self) -> AWSConfig:
        """Get AWS configuration."""
        return self.config.aws
    
    def get_generation_config(self) -> GenerationConfig:
        """Get generation configuration."""
        return self.config.generation
    
    def get_safety_config(self) -> SafetyConfig:
        """Get safety configuration."""
        return self.config.safety
    
    def get_categories_config(self) -> CategoriesConfig:
        """Get categories configuration."""
        return self.config.categories


# Global configuration instance
config_manager = ConfigManager()
