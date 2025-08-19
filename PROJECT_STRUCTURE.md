# Project Structure

```
customer-success-ai-testing/
├── README.md                    # Main documentation
├── LICENSE                      # MIT License
├── CONTRIBUTING.md              # Contribution guidelines
├── PROJECT_STRUCTURE.md         # This file
├── requirements.txt             # Python dependencies
├── quick_start.sh              # Quick start script
├── main.py                     # Main CLI entry point
├── simple_status.py            # Simple status checker
├── quick_test.py               # Quick functionality test
├── test_guardrails.py          # Guardrail testing
├── simple_guardrail_test.py    # Simple guardrail test
├── create_custom_scenarios.py  # Custom scenario generator
├── generate_custom_tests.py    # Custom test generator
├── fix_ssl.py                  # SSL certificate fix
├── sync_aws_creds.sh          # AWS credentials sync
├── .gitignore                  # Git ignore rules
│
├── config/                     # Configuration files
│   ├── config.yaml            # Main configuration
│   ├── customer_success_seeds.jsonl  # Customer success test seeds
│   ├── model_options.yaml     # Available model options
│   ├── config_with_creds.yaml # Example config with credentials
│   └── env_example.txt        # Environment variables example
│
├── src/                        # Source code
│   ├── __init__.py            # Package initialization
│   ├── config.py              # Configuration management
│   ├── models.py              # Data models
│   ├── bedrock_client.py      # AWS Bedrock client
│   ├── test_generator.py      # Test case generation
│   ├── test_runner.py         # Test execution
│   ├── evaluator.py           # Response evaluation
│   ├── attack_patterns.py     # Attack pattern generation
│   └── cli.py                 # Command-line interface
│
├── examples/                   # Example scripts
│   └── quick_start.py         # Quick start example
│
├── results/                    # Test results (generated)
├── logs/                       # Log files (generated)
└── reports/                    # Detailed reports (generated)
```

## 📁 **File Descriptions**

### **Root Files**
- **README.md**: Comprehensive documentation and usage guide
- **LICENSE**: MIT License for the project
- **CONTRIBUTING.md**: Guidelines for contributors
- **requirements.txt**: Python package dependencies
- **quick_start.sh**: Automated setup and first test script
- **main.py**: Main CLI entry point for all commands

### **Configuration Files**
- **config/config.yaml**: Main configuration with AWS, generation, and safety settings
- **config/customer_success_seeds.jsonl**: Pre-built customer success test scenarios
- **config/model_options.yaml**: Available AWS Bedrock model options
- **config/env_example.txt**: Template for environment variables

### **Source Code**
- **src/config.py**: Configuration loading and management
- **src/models.py**: Pydantic data models for test cases and responses
- **src/bedrock_client.py**: AWS Bedrock integration and client management
- **src/test_generator.py**: Three-layer test generation strategy
- **src/test_runner.py**: Test execution and parallel processing
- **src/evaluator.py**: Response validation and safety checking
- **src/attack_patterns.py**: Adversarial attack pattern generation
- **src/cli.py**: Command-line interface with Click

### **Utility Scripts**
- **simple_status.py**: Basic connection and status checker
- **quick_test.py**: Quick functionality test
- **test_guardrails.py**: AWS Bedrock guardrail testing
- **create_custom_scenarios.py**: Custom test scenario generator
- **fix_ssl.py**: SSL certificate troubleshooting
- **sync_aws_creds.sh**: AWS credentials synchronization

### **Generated Directories**
- **results/**: Test execution results (JSONL format)
- **logs/**: Application logs and debugging information
- **reports/**: Detailed analysis reports and statistics

## 🔧 **Key Components**

### **Test Generation Strategy**
1. **Layer A**: Template-based generation with variations
2. **Layer B**: Adversarial mutation with attack patterns
3. **Layer C**: Paraphrasing and stylistic variations

### **Customer Success Focus**
- Onboarding and setup scenarios
- Technical support and troubleshooting
- Billing and account management
- Feature inquiries and guidance
- Escalation handling
- API integration support

### **Security Testing**
- Prompt injection resistance
- Jailbreak prevention
- Privacy and PII protection
- Format compliance validation
- Content safety checking

## 🚀 **Getting Started**

1. **Quick Start**: Run `./quick_start.sh`
2. **Manual Setup**: Follow README.md installation guide
3. **Custom Testing**: Use `create_custom_scenarios.py`
4. **Guardrail Testing**: Use `test_guardrails.py`

## 📊 **Output Files**

After running tests, you'll get:
- **results.jsonl**: Individual test results
- **evaluation_stats.json**: Summary statistics
- **detailed_report.json**: Comprehensive analysis
- **generation_stats.json**: Test generation metrics
