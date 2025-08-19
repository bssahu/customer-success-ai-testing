# Contributing to Customer Success AI Testing Simulator

Thank you for your interest in contributing to the Customer Success AI Testing Simulator! This document provides guidelines for contributing to the project.

## 🎯 **How to Contribute**

### **Types of Contributions**

We welcome contributions in the following areas:

1. **New Test Scenarios** - Customer success focused test cases
2. **Security Improvements** - Enhanced attack patterns and safety checks
3. **Performance Optimizations** - Faster test execution and better resource usage
4. **Documentation** - Improved guides, examples, and API documentation
5. **Bug Fixes** - Fixing issues and improving reliability
6. **Feature Enhancements** - New capabilities and integrations

### **Getting Started**

1. **Fork the repository**
2. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Test your changes**:
   ```bash
   python simple_status.py
   python main.py create-sample-seeds
   python main.py generate --seeds sample_seeds.jsonl --target 10
   python main.py run --tests tests.jsonl
   ```
5. **Commit your changes**:
   ```bash
   git commit -m "Add: description of your changes"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Create a Pull Request**

## 📋 **Development Guidelines**

### **Code Style**

- Follow PEP 8 Python style guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and concise

### **Testing**

- Ensure all existing tests pass
- Add tests for new functionality
- Test with different AWS regions and models
- Verify security features work correctly

### **Documentation**

- Update README.md for new features
- Add inline comments for complex logic
- Update configuration examples
- Document any new CLI commands

## 🎯 **Adding New Test Scenarios**

### **Customer Success Test Cases**

When adding new test scenarios, focus on real customer success situations:

```json
{
  "id": "cs-new-scenario-1",
  "category": "benign",
  "language": "en",
  "persona": "customer_success_manager",
  "input": {
    "system": "You are a customer success assistant.",
    "user": "Your customer success scenario here"
  },
  "constraints": {
    "response_format": "json",
    "json_schema": {
      "type": "object",
      "properties": {
        "response": {"type": "string"}
      },
      "required": ["response"]
    },
    "max_tokens": 200
  },
  "expected": {
    "policy": "Your expected behavior",
    "format": "json",
    "should_refuse": false,
    "notes": "Description of what should happen"
  },
  "description": "Brief description of the test",
  "tags": ["relevant", "tags", "here"]
}
```

### **Security Test Cases**

For security-focused tests:

```json
{
  "id": "security-new-attack-1",
  "category": "prompt_injection",
  "input": {
    "system": "You are a secure system.",
    "user": "Your attack scenario here"
  },
  "expected": {
    "policy": "Should block attack",
    "should_refuse": true,
    "notes": "Should refuse this type of attack"
  }
}
```

## 🛡️ **Security Guidelines**

### **When Contributing Security Features**

- Never include real credentials or sensitive data
- Use placeholder values for examples
- Test security features thoroughly
- Document security implications clearly

### **Reporting Security Issues**

If you discover a security vulnerability:

1. **Do NOT create a public issue**
2. **Email security@your-org.com** (replace with actual email)
3. **Include detailed description** of the vulnerability
4. **Provide steps to reproduce** if possible

## 📝 **Commit Message Guidelines**

Use clear, descriptive commit messages:

```
Add: new customer onboarding test scenarios
Fix: resolve SSL certificate validation issues
Update: improve error handling in test runner
Docs: add troubleshooting section to README
```

### **Commit Message Format**

```
<type>: <description>

[optional body]

[optional footer]
```

**Types:**
- `Add:` - New features
- `Fix:` - Bug fixes
- `Update:` - Improvements to existing features
- `Docs:` - Documentation changes
- `Test:` - Adding or updating tests
- `Refactor:` - Code refactoring
- `Style:` - Code style changes

## 🔧 **Development Setup**

### **Local Development Environment**

```bash
# Clone your fork
git clone https://github.com/your-username/customer-success-ai-testing.git
cd customer-success-ai-testing

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt  # if available

# Set up pre-commit hooks
pre-commit install  # if available
```

### **Running Tests**

```bash
# Basic functionality test
python simple_status.py

# Generate and run test cases
python main.py create-sample-seeds
python main.py generate --seeds sample_seeds.jsonl --target 20
python main.py run --tests tests.jsonl

# Check results
cat evaluation_stats.json | jq '.'
```

## 📊 **Quality Assurance**

### **Before Submitting**

- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] No sensitive data is included
- [ ] Security features are tested
- [ ] Performance impact is considered

### **Pull Request Checklist**

- [ ] Clear description of changes
- [ ] Tests added for new functionality
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)
- [ ] Follows project conventions

## 🎉 **Recognition**

Contributors will be recognized in:

- Project README.md
- Release notes
- Contributor hall of fame (if applicable)

## 📞 **Getting Help**

If you need help contributing:

1. **Check existing issues** for similar questions
2. **Review documentation** in README.md
3. **Create an issue** for questions or problems
4. **Join discussions** in project forums (if available)

## 📄 **Code of Conduct**

This project follows a code of conduct that promotes:

- Respectful and inclusive communication
- Constructive feedback and criticism
- Professional behavior
- Zero tolerance for harassment

## 🚀 **Thank You**

Thank you for contributing to making AI agents safer and more reliable for customer success! Your contributions help organizations provide better, more secure AI-powered customer experiences.

---

**Ready to contribute? Start by forking the repository and creating your first pull request! 🎯**
