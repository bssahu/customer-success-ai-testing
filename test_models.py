#!/usr/bin/env python3
"""
Test Different Model IDs to Find One That Works
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.bedrock_client import BedrockClient
import os

def test_model(model_id):
    """Test a specific model ID."""
    print(f"\n🧪 Testing model: {model_id}")
    
    # Set the model ID in environment
    os.environ['BEDROCK_MODEL_ID'] = model_id
    
    try:
        bedrock_client = BedrockClient()
        
        # Override the model ID
        bedrock_client.aws_config.model_id = model_id
        
        if bedrock_client.test_connection():
            print(f"✅ SUCCESS: {model_id} works!")
            return True
        else:
            print(f"❌ FAILED: {model_id}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {model_id} - {e}")
        return False

def main():
    """Test multiple model IDs."""
    print("🔍 Testing Different Bedrock Models")
    print("=" * 50)
    
    # List of models to test
    models = [
        "anthropic.claude-3-haiku-20240307-v1:0",
        "anthropic.claude-3-sonnet-20240229-v1:0", 
        "anthropic.claude-v2:1",
        "anthropic.claude-instant-v1",
        "amazon.titan-text-express-v1",
        "meta.llama2-13b-chat-v1"
    ]
    
    working_models = []
    
    for model in models:
        if test_model(model):
            working_models.append(model)
    
    print("\n" + "=" * 50)
    print("📊 RESULTS:")
    
    if working_models:
        print(f"✅ Working models ({len(working_models)}):")
        for model in working_models:
            print(f"   - {model}")
        
        print(f"\n🎯 Recommended: {working_models[0]}")
        print(f"\nTo use this model, update your config.yaml:")
        print(f"aws:")
        print(f"  model_id: \"{working_models[0]}\"")
    else:
        print("❌ No working models found!")
        print("\nPossible issues:")
        print("1. AWS credentials not configured")
        print("2. Bedrock service not enabled in your region")
        print("3. No models available in your account")
        print("4. Network connectivity issues")

if __name__ == "__main__":
    main()
