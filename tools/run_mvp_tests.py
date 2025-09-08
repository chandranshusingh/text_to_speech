#!/usr/bin/env python3
"""
MVP Test Runner - Focuses on Core Functionality Only

This script runs only the core MVP tests, skipping advanced features
that are not needed for basic local deployment and testing.

Usage:
    python run_mvp_tests.py
    python run_mvp_tests.py --verbose
    python run_mvp_tests.py --coverage
"""

import subprocess
import sys
import argparse
from pathlib import Path

# Core MVP test files (essential for basic functionality)
MVP_TEST_FILES = [
    "tests/unit/test_us_001_acceptance_criteria_validation.py",
    "tests/unit/test_us_001_basic_speech_generation.py", 
    "tests/unit/test_us_002_xtts_optimization.py",
    "tests/unit/test_core_tts_functionality.py",
]

# Optional MVP tests (can be included if time permits)
OPTIONAL_MVP_TESTS = [
    "tests/unit/test_us_005_acceptance_criteria_validation.py",
    "tests/unit/test_voice_customization_quality.py",  # Already has skip markers
]

def run_mvp_tests(verbose=False, coverage=False, include_optional=False):
    """Run core MVP tests only."""
    
    print("🎯 Running MVP Core Tests Only")
    print("=" * 50)
    
    # Determine which tests to run
    test_files = MVP_TEST_FILES.copy()
    if include_optional:
        test_files.extend(OPTIONAL_MVP_TESTS)
        print(f"Including {len(OPTIONAL_MVP_TESTS)} optional tests")
    
    # Filter to only existing files
    existing_files = []
    for test_file in test_files:
        if Path(test_file).exists():
            existing_files.append(test_file)
        else:
            print(f"⚠️  Test file not found: {test_file}")
    
    print(f"Running {len(existing_files)} core test files:")
    for test_file in existing_files:
        print(f"  ✓ {test_file}")
    
    # Build pytest command
    cmd = ["python", "-m", "pytest"]
    
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    if coverage:
        cmd.extend(["--cov=src", "--cov-report=term-missing"])
    
    # Add test files
    cmd.extend(existing_files)
    
    # Add markers to skip slow tests
    cmd.extend(["-m", "not slow"])
    
    print(f"\n🚀 Executing: {' '.join(cmd)}")
    print("-" * 50)
    
    # Run the tests
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except KeyboardInterrupt:
        print("\n⚠️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return 1

def main():
    parser = argparse.ArgumentParser(description="Run MVP core tests only")
    parser.add_argument("-v", "--verbose", action="store_true", 
                       help="Verbose output")
    parser.add_argument("-c", "--coverage", action="store_true",
                       help="Run with coverage reporting")
    parser.add_argument("--include-optional", action="store_true",
                       help="Include optional MVP tests")
    parser.add_argument("--list", action="store_true",
                       help="List MVP test files and exit")
    
    args = parser.parse_args()
    
    if args.list:
        print("Core MVP Test Files:")
        for test_file in MVP_TEST_FILES:
            status = "✓" if Path(test_file).exists() else "✗"
            print(f"  {status} {test_file}")
        
        print("\nOptional MVP Test Files:")
        for test_file in OPTIONAL_MVP_TESTS:
            status = "✓" if Path(test_file).exists() else "✗"
            print(f"  {status} {test_file}")
        return 0
    
    return run_mvp_tests(
        verbose=args.verbose,
        coverage=args.coverage,
        include_optional=args.include_optional
    )

if __name__ == "__main__":
    sys.exit(main())
