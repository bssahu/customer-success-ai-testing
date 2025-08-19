#!/usr/bin/env python3
"""
AI Agent Testing Simulator - Main Entry Point

A comprehensive testing framework for AI agents that generates thousands of test cases
covering various attack vectors including prompt injection, jailbreak, privacy break,
and format compliance testing.

Usage:
    python main.py [command] [options]

Commands:
    generate    - Generate test cases from seed prompts
    run         - Execute test cases against AI model
    full-pipeline - Run complete pipeline (generate + execute)
    report      - Generate summary reports
    status      - Check system status
    create-seeds - Create sample seed test cases
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.cli import cli

if __name__ == "__main__":
    cli()
