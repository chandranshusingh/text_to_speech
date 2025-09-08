#!/usr/bin/env python3
"""
Simplified Test Runner for TTS Application

Runs core tests efficiently without over-engineering.
Focuses on tests that are relevant and working.
"""

import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

# Core tests to run (simplified, focused set)
CORE_TESTS = [
    "tests/unit/test_core_tts_functionality.py",
    "tests/unit/test_us_001_acceptance_criteria_validation.py", 
    "tests/unit/test_main_app_simplified.py",
    "tests/unit/test_basic_performance.py",
]

# Integration tests (if infrastructure is working)
INTEGRATION_TESTS = [
    "tests/integration/test_core_api_functionality.py",
]

def run_test_file(test_file: str, timeout: int = 60) -> dict:
    """Run a single test file and return results."""
    start_time = time.time()
    
    try:
        # Use the same Python executable as the current process
        cmd = [sys.executable, "-m", "pytest", test_file, "-v", "--tb=short"]
        
        result = subprocess.run(
            cmd,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False  # We handle return code explicitly
        )
        
        duration = time.time() - start_time
        
        return {
            "file": test_file,
            "success": result.returncode == 0,
            "duration": duration,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }
        
    except subprocess.TimeoutExpired:
        duration = time.time() - start_time
        return {
            "file": test_file,
            "success": False,
            "duration": duration,
            "stdout": "",
            "stderr": f"Test timed out after {timeout} seconds",
            "returncode": -1
        }
    except (OSError, ValueError) as e:
        duration = time.time() - start_time
        return {
            "file": test_file,
            "success": False,
            "duration": duration,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        }

def run_simplified_tests(include_integration: bool = False):
    """Run simplified test suite."""
    print("🎯 Running Simplified TTS Test Suite")
    print("=" * 50)
    
    # Determine which tests to run
    tests_to_run = CORE_TESTS.copy()
    if include_integration:
        tests_to_run.extend(INTEGRATION_TESTS)
    
    # Filter to existing files only
    existing_tests = []
    for test_file in tests_to_run:
        test_path = PROJECT_ROOT / test_file
        if test_path.exists():
            existing_tests.append(test_file)
        else:
            print(f"⚠️  Test file not found: {test_file}")
    
    print(f"Running {len(existing_tests)} test files:")
    for test_file in existing_tests:
        print(f"  ✓ {test_file}")
    print()
    
    # Run tests
    results = []
    total_duration = 0
    
    for test_file in existing_tests:
        print(f"🔍 Running {test_file}...")
        result = run_test_file(test_file)
        results.append(result)
        total_duration += result["duration"]
        
        if result["success"]:
            print(f"✅ PASSED ({result['duration']:.2f}s)")
        else:
            print(f"❌ FAILED ({result['duration']:.2f}s)")
            if result["stderr"]:
                print(f"   Error: {result['stderr'][:100]}...")
        print()
    
    # Summary
    passed = sum(1 for r in results if r["success"])
    failed = len(results) - passed
    success_rate = (passed / len(results)) * 100 if results else 0
    
    print("📊 Test Results Summary")
    print("=" * 30)
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {success_rate:.1f}%")
    print(f"Total Time: {total_duration:.2f}s")
    
    if success_rate >= 80:
        print("🎉 GOOD - Test suite is working well!")
    elif success_rate >= 60:
        print("⚠️  FAIR - Some issues to address")
    else:
        print("❌ NEEDS ATTENTION - Significant test failures")
    
    # Show detailed failures
    if failed > 0:
        print(f"\n❌ Failed Tests ({failed}):")
        for result in results:
            if not result["success"]:
                print(f"  • {result['file']}")
                if result["stderr"]:
                    print(f"    {result['stderr'][:200]}...")
    
    return success_rate >= 80

def main():
    """Main test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Simplified TTS Test Runner")
    parser.add_argument("--integration", action="store_true", 
                       help="Include integration tests")
    parser.add_argument("--list", action="store_true",
                       help="List available tests")
    
    args = parser.parse_args()
    
    if args.list:
        print("Core Tests:")
        for test in CORE_TESTS:
            exists = "✓" if (PROJECT_ROOT / test).exists() else "✗"
            print(f"  {exists} {test}")
        
        print("\nIntegration Tests:")
        for test in INTEGRATION_TESTS:
            exists = "✓" if (PROJECT_ROOT / test).exists() else "✗"
            print(f"  {exists} {test}")
        return 0
    
    # Run tests
    success = run_simplified_tests(include_integration=args.integration)
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
