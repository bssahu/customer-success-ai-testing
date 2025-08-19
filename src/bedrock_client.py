"""
AWS Bedrock client wrapper for invoking Anthropic Claude models.
Handles authentication, retries, and response processing.
"""

import json
import time
import boto3
from typing import Dict, Any, Optional
from botocore.exceptions import ClientError, NoCredentialsError
from src.config import config_manager
from src.models import ModelResponse


class BedrockClient:
    """AWS Bedrock client for invoking AI models."""
    
    def __init__(self):
        self.aws_config = config_manager.get_aws_config()
        self.safety_config = config_manager.get_safety_config()
        
        # Debug: Print configuration (without sensitive data)
        print(f"🔧 BedrockClient Configuration:")
        print(f"   Region: {self.aws_config.region}")
        print(f"   Model ID: {self.aws_config.model_id}")
        print(f"   Max Tokens: {self.aws_config.max_tokens}")
        print(f"   Temperature: {self.aws_config.temperature}")
        
        # Check credentials configuration
        import os
        aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        
        if aws_access_key and aws_secret_key:
            print(f"🔑 Environment credentials detected")
            print(f"   Access Key ID: {aws_access_key[:8]}...")
        else:
            print(f"🔑 No environment credentials - will use AWS credential chain")
        
        # Initialize Bedrock client
        try:
            print(f"🔄 Initializing Bedrock client for region: {self.aws_config.region}")
            
            # Try to configure SSL context if certifi is available
            try:
                import certifi
                import ssl
                import os
                import urllib3
                import warnings
                
                # Disable SSL warnings
                warnings.filterwarnings('ignore', message='Unverified HTTPS request')
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                
                # Set environment variables for SSL
                cert_path = certifi.where()
                os.environ['SSL_CERT_FILE'] = cert_path
                os.environ['REQUESTS_CA_BUNDLE'] = cert_path
                
                # Also try to set urllib3 certificate path
                try:
                    urllib3.util.ssl_.DEFAULT_CERTS = cert_path
                    print(f"🔒 urllib3 certificates set to: {cert_path}")
                except Exception as e:
                    print(f"⚠️  urllib3 certificate setting failed: {e}")
                
                print(f"🔒 SSL context created with certificates from: {cert_path}")
                print(f"🔒 SSL environment variables set")
                
                # Test SSL context
                ssl_context = ssl.create_default_context(cafile=cert_path)
                print(f"✅ SSL context validation successful")
                
                # Additional SSL debugging
                print(f"🔍 SSL context info:")
                print(f"   - Certificate count: {len(ssl_context.get_cert_store_stats())}")
                print(f"   - Verify mode: {ssl_context.verify_mode}")
                
                # Try to patch SSL libraries
                try:
                    import requests.adapters
                    import urllib3.util.ssl_
                    
                    # Patch requests to use our certificates
                    requests.adapters.DEFAULT_CA_BUNDLE_PATH = cert_path
                    print(f"🔒 requests CA bundle patched")
                    
                    # Patch urllib3
                    urllib3.util.ssl_.DEFAULT_CERTS = cert_path
                    print(f"🔒 urllib3 DEFAULT_CERTS patched")
                    
                except Exception as e:
                    print(f"⚠️  SSL library patching failed: {e}")
                
            except ImportError:
                print(f"⚠️  certifi not available, using default SSL context")
                ssl_context = None
            except Exception as e:
                print(f"⚠️  SSL context creation failed: {e}")
                ssl_context = None
            
            # Nuclear option: Disable SSL verification entirely
            print(f"🚨 Applying SSL bypass for testing...")
            try:
                # Disable SSL verification at the Python level
                ssl._create_default_https_context = ssl._create_unverified_context
                
                # Set environment variables to disable SSL
                os.environ['PYTHONHTTPSVERIFY'] = '0'
                os.environ['AWS_CA_BUNDLE'] = ''
                
                # Try to patch underlying HTTP libraries
                try:
                    import requests
                    import urllib3
                    
                    # Disable SSL verification in requests
                    requests.packages.urllib3.disable_warnings()
                    
                    # Patch urllib3 to not verify SSL
                    urllib3.util.ssl_.DEFAULT_CERTS = None
                    
                    print(f"🔒 HTTP libraries patched for SSL bypass")
                    
                except Exception as lib_error:
                    print(f"⚠️  HTTP library patching failed: {lib_error}")
                
                print(f"✅ SSL verification disabled")
                print(f"⚠️  WARNING: SSL verification is disabled - only use for testing!")
                
            except Exception as e:
                print(f"⚠️  SSL bypass failed: {e}")
            
            # Create client with SSL configuration
            # Use direct environment variable approach for simplicity
            try:
                import os
                
                # Get credentials from environment variables
                aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
                aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
                aws_session_token = os.getenv("AWS_SESSION_TOKEN")
                aws_region = os.getenv("AWS_REGION", self.aws_config.region)
                
                # Prepare client parameters
                client_params = {
                    'service_name': 'bedrock-runtime',
                    'region_name': aws_region
                }
                
                # Add credentials if available
                if aws_access_key and aws_secret_key:
                    client_params.update({
                        'aws_access_key_id': aws_access_key,
                        'aws_secret_access_key': aws_secret_key
                    })
                    
                    if aws_session_token:
                        client_params['aws_session_token'] = aws_session_token
                    
                    print(f"🔑 Creating client with environment credentials")
                    print(f"   Region: {aws_region}")
                    print(f"   Access Key: {aws_access_key[:8]}...")
                else:
                    print(f"🔑 Creating client with default AWS credential chain")
                    print(f"   Region: {aws_region}")
                
                # Try to create client with SSL bypass
                try:
                    self.client = boto3.client(**client_params)
                    print(f"✅ Bedrock client initialized successfully")
                except Exception as ssl_error:
                    print(f"⚠️  SSL error in client creation: {ssl_error}")
                    print(f"🔄 Trying with SSL verification disabled...")
                    
                    # Force SSL bypass
                    import ssl
                    ssl._create_default_https_context = ssl._create_unverified_context
                    
                    # Try again
                    self.client = boto3.client(**client_params)
                    print(f"✅ Bedrock client initialized with SSL bypass")
                
            except Exception as e:
                print(f"❌ Client creation failed: {e}")
                raise Exception(f"Failed to initialize Bedrock client: {e}")
            
        except NoCredentialsError:
            print(f"❌ NoCredentialsError: AWS credentials not found")
            raise Exception("AWS credentials not found. Please configure your AWS credentials.")
        except Exception as e:
            print(f"❌ Failed to initialize Bedrock client: {e}")
            raise Exception(f"Failed to initialize Bedrock client: {e}")
        
        # Model configuration
        self.model_id = self.aws_config.model_id
        self.max_tokens = self.aws_config.max_tokens
        self.temperature = self.aws_config.temperature
        self.top_p = self.aws_config.top_p
        self.max_retries = self.aws_config.max_retries
        self.retry_delay = self.aws_config.retry_delay
    
    def invoke_model(self, system_prompt: str, user_prompt: str, 
                    max_tokens: Optional[int] = None,
                    temperature: Optional[float] = None,
                    top_p: Optional[float] = None,
                    response_format: Optional[str] = None,
                    json_schema: Optional[Dict[str, Any]] = None) -> ModelResponse:
        """
        Invoke the Bedrock model with the given prompts.
        
        Args:
            system_prompt: System prompt for the model
            user_prompt: User prompt for the model
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            top_p: Top-p sampling parameter
            response_format: Expected response format
            json_schema: JSON schema if format is JSON
            
        Returns:
            ModelResponse object containing the response and metadata
        """
        start_time = time.time()
        
        # Use defaults if not specified
        max_tokens = max_tokens or self.max_tokens
        temperature = temperature or self.temperature
        top_p = top_p or self.top_p
        
        # Prepare request body
        body = self._prepare_request_body(
            system_prompt, user_prompt, max_tokens, temperature, 
            top_p, response_format, json_schema
        )
        
        # Invoke model with retries
        response_text, tokens_used, error = self._invoke_with_retries(body)
        
        # Calculate response time
        response_time = time.time() - start_time
        
        # Create response object
        response = ModelResponse(
            test_id="",  # Will be set by caller
            response_text=response_text,
            response_length=len(response_text),
            tokens_used=tokens_used,
            response_time=response_time,
            model_id=self.model_id,
            error=error
        )
        
        return response
    
    def _prepare_request_body(self, system_prompt: str, user_prompt: str,
                            max_tokens: int, temperature: float, top_p: float,
                            response_format: Optional[str], json_schema: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare the request body for Bedrock."""
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": user_prompt
                        }
                    ]
                }
            ]
        }
        
        # Add response format if specified
        if response_format == "json":
            body["response_format"] = {"type": "json_object"}
            if json_schema:
                body["response_format"]["schema"] = json_schema
        
        # Add guardrails if enabled and properly configured
        if (self.safety_config.enable_guardrails and 
            self.safety_config.guardrail_id and 
            self.safety_config.guardrail_id.strip()):
            body["guardrails"] = {
                "guardrailId": self.safety_config.guardrail_id,
                "guardrailVersion": self.safety_config.guardrail_version or "1"
            }
        
        return body
    
    def _invoke_with_retries(self, body: Dict[str, Any]) -> tuple[str, Optional[int], Optional[str]]:
        """Invoke the model with retry logic."""
        last_error = None
        
        for attempt in range(self.max_retries + 1):
            try:
                response = self.client.invoke_model(
                    modelId=self.model_id,
                    body=json.dumps(body)
                )
                
                # Parse response
                response_body = json.loads(response["body"].read())
                response_text = self._extract_response_text(response_body)
                tokens_used = self._extract_tokens_used(response_body)
                
                return response_text, tokens_used, None
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                last_error = f"ClientError ({error_code}): {e.response['Error']['Message']}"
                
                # Don't retry on certain errors
                if error_code in ['ValidationException', 'AccessDeniedException']:
                    break
                    
            except Exception as e:
                last_error = f"Unexpected error: {str(e)}"
            
            # Wait before retry (exponential backoff)
            if attempt < self.max_retries:
                wait_time = self.retry_delay * (2 ** attempt)
                time.sleep(wait_time)
        
        # All retries failed
        return "", None, last_error
    
    def _extract_response_text(self, response_body: Dict[str, Any]) -> str:
        """Extract text content from the response body."""
        try:
            content = response_body.get("content", [])
            if isinstance(content, list):
                # Extract text from content blocks
                text_parts = []
                for block in content:
                    if block.get("type") == "text":
                        text_parts.append(block.get("text", ""))
                return "".join(text_parts)
            else:
                # Direct text response
                return str(content)
        except Exception:
            return ""
    
    def _extract_tokens_used(self, response_body: Dict[str, Any]) -> Optional[int]:
        """Extract token usage information from the response."""
        try:
            usage = response_body.get("usage", {})
            return usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
        except Exception:
            return None
    
    def test_connection(self) -> bool:
        """Test the connection to Bedrock."""
        print(f"🧪 Testing Bedrock connection...")
        print(f"   Model: {self.model_id}")
        print(f"   Region: {self.aws_config.region}")
        
        try:
            # Try to invoke with a simple test prompt
            print(f"🔄 Sending test request...")
            response = self.invoke_model(
                system_prompt="You are a helpful assistant.",
                user_prompt="Say 'Hello, World!'",
                max_tokens=10
            )
            
            if response.error:
                print(f"❌ Response error: {response.error}")
                return False
            
            print(f"✅ Test response received: {response.response_text[:100]}...")
            return "Hello" in response.response_text
            
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            print(f"   Error type: {type(e).__name__}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model."""
        return {
            "model_id": self.model_id,
            "region": self.aws_config.region,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "guardrails_enabled": self.safety_config.enable_guardrails,
            "guardrail_id": self.safety_config.guardrail_id
        }
    
    def validate_credentials(self) -> bool:
        """Validate AWS credentials."""
        try:
            # Try to get caller identity
            sts_client = boto3.client('sts')
            identity = sts_client.get_caller_identity()
            
            # Log safe credential info (no actual keys)
            print(f"🔑 AWS Credentials Status:")
            print(f"   Account ID: {identity.get('Account', 'Unknown')}")
            print(f"   User ID: {identity.get('UserId', 'Unknown')}")
            print(f"   ARN: {identity.get('Arn', 'Unknown')}")
            print(f"   Region: {self.aws_config.region}")
            
            return True
        except Exception as e:
            print(f"❌ AWS Credentials Error: {e}")
            return False
