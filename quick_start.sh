#!/bin/bash

# Customer Success AI Testing Simulator - Quick Start Script
# This script sets up and runs your first test

set -e  # Exit on any error

echo "🚀 Customer Success AI Testing Simulator - Quick Start"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python is installed
print_status "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python $PYTHON_VERSION found"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_status "Virtual environment already exists"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
print_status "Installing dependencies..."
pip install -r requirements.txt
print_success "Dependencies installed"

# Check AWS credentials
print_status "Checking AWS credentials..."
if [ -z "$AWS_ACCESS_KEY_ID" ] || [ -z "$AWS_SECRET_ACCESS_KEY" ]; then
    print_warning "AWS credentials not found in environment variables"
    print_status "Please set your AWS credentials:"
    echo "export AWS_ACCESS_KEY_ID='your-access-key'"
    echo "export AWS_SECRET_ACCESS_KEY='your-secret-key'"
    echo "export AWS_REGION='us-east-1'"
    echo ""
    print_status "Or run: aws configure"
    echo ""
    read -p "Press Enter to continue after setting credentials..."
else
    print_success "AWS credentials found in environment"
fi

# Test connection
print_status "Testing AWS Bedrock connection..."
if python simple_status.py; then
    print_success "AWS Bedrock connection successful"
else
    print_error "AWS Bedrock connection failed. Please check your credentials and configuration."
    exit 1
fi

# Create sample seeds
print_status "Creating sample test seeds..."
python main.py create-sample-seeds
print_success "Sample seeds created"

# Generate test cases
print_status "Generating 20 test cases..."
python main.py generate --seeds sample_seeds.jsonl --target 20
print_success "Test cases generated"

# Run tests
print_status "Running tests..."
python main.py run --tests tests.jsonl
print_success "Tests completed"

# Show results
print_status "Test Results Summary:"
echo ""
if command -v jq &> /dev/null; then
    cat evaluation_stats.json | jq '.'
else
    cat evaluation_stats.json
fi

echo ""
print_success "🎉 Quick start completed successfully!"
echo ""
echo "Next steps:"
echo "1. Review the results above"
echo "2. Check detailed_report.json for comprehensive analysis"
echo "3. Run more tests: python main.py generate --seeds sample_seeds.jsonl --target 100"
echo "4. Customize test scenarios in config/customer_success_seeds.jsonl"
echo ""
echo "For more information, see README.md"
