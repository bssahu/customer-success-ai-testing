#!/usr/bin/env python3
"""
Simple Status Checker - No rich module required
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.bedrock_client import BedrockClient
from src.config import config_manager

def main():
    """Simple status check without rich."""
    print("🔍 AI Agent Testing Simulator - Simple Status")
    print("=" * 50)
    
    try:
        # Check configuration
        print("\n📋 Configuration:")
        aws_config = config_manager.get_aws_config()
        print(f"   AWS Region: {aws_config.region}")
        print(f"   Model ID: {aws_config.model_id}")
        print(f"   Max Tokens: {aws_config.max_tokens}")
        print(f"   Temperature: {aws_config.temperature}")
        
        # Check AWS credentials
        print("\n🔑 AWS Credentials:")
        import os
        aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        
        if aws_access_key and aws_secret_key:
            print(f"   ✅ Environment credentials detected")
            print(f"   Access Key ID: {aws_access_key[:8]}...")
        else:
            print(f"   ⚠️  No environment credentials - will use AWS credential chain")
        
        # Test Bedrock connection
        print("\n🚀 AWS Bedrock Connection:")
        try:
            bedrock_client = BedrockClient()
            
            if bedrock_client.validate_credentials():
                print("   ✅ AWS credentials valid")
                
                # Get model info
                model_info = bedrock_client.get_model_info()
                print(f"   Model: {model_info['model_id']}")
                print(f"   Guardrails: {'Enabled' if model_info['guardrails_enabled'] else 'Disabled'}")
                
                # Test connection
                if bedrock_client.test_connection():
                    print("   ✅ Bedrock connection successful")
                else:
                    print("   ❌ Bedrock connection failed")
            else:
                print("   ❌ AWS credentials invalid")
                
        except Exception as e:
            print(f"   ❌ Bedrock connection error: {e}")
        
        # Check output directories
        print("\n📁 Output Directories:")
        output_config = config_manager.get("output", {})
        for dir_name, dir_path in output_config.items():
            if isinstance(dir_path, str) and dir_path.endswith('_dir'):
                path = Path(dir_path)
                if path.exists():
                    print(f"   {dir_name}: ✅ {path}")
                else:
                    print(f"   {dir_name}: ⚠️  {path} (will be created)")
        
        print("\n" + "=" * 50)
        print("✅ Status check completed!")
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
