#!/usr/bin/env python3
"""
Test runner script for AbluSO backend
"""
import sys
import os
import subprocess

# Add the project root to the Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

if __name__ == "__main__":
    # Set environment variables
    os.environ["PYTHONPATH"] = project_root
    
    # Run pytest
    test_args = ["python", "-m", "pytest"] + sys.argv[1:]
    
    # If no arguments provided, run all tests with verbose output
    if len(sys.argv) == 1:
        test_args.extend(["-v", "tests/"])
    
    print(f"Running: {' '.join(test_args)}")
    result = subprocess.run(test_args, cwd=project_root)
    sys.exit(result.returncode)