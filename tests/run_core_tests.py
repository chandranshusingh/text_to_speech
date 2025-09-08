#!/usr/bin/env python3
"""
Optimized Core Test Runner for TTS Storytelling Application

This runner focuses ONLY on core functionality that actually exists and works:
- Basic TTS engine functionality (gTTS, pyttsx3, XTTS)
- Web API endpoints
- File management
- Voice customization (basic)
- Audio processing (basic)

Uses multithreading for faster execution and removes all bloated/non-existent feature tests.
"""

import argparse
import json
import sys
import time
import threading
import concurrent.futures
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import subprocess
import tempfile
import os

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Ensure the project root is importable
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

@dataclass
class TestResult:
    """Individual test result."""
    name: str
    status: str  # 'PASSED', 'FAILED', 'SKIPPED'
    duration: float
    error_message: Optional[str] = None

@dataclass
class TestSuiteResult:
    """Test suite execution result."""
    suite_name: str
    total_tests: int
    passed: int
    failed: int
    skipped: int
    duration: float
    results: List[TestResult]

class CoreTestRunner:
    """Optimized test runner for core TTS functionality."""
    
    def __init__(self):
        self.results: List[TestSuiteResult] = []
        self.start_time = time.time()
        
    def run_test_command(self, test_path: str, test_name: str) -> TestResult:
        """Run a single test and return result."""
        start_time = time.time()
        
        try:
            # Run pytest on specific test
            result = subprocess.run([
                sys.executable, "-m", "pytest", 
                test_path, 
                "-v", 
                "--tb=short",
                "--disable-warnings"
            ], 
            capture_output=True, 
            text=True, 
            timeout=30,  # 30 second timeout per test
            cwd=PROJECT_ROOT
            )
            
            duration = time.time() - start_time
            
            if result.returncode == 0:
                return TestResult(test_name, "PASSED", duration)
            else:
                error_msg = result.stdout + result.stderr
                return TestResult(test_name, "FAILED", duration, error_msg[:500])
                
        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            return TestResult(test_name, "FAILED", duration, "Test timed out after 30 seconds")
        except Exception as e:
            duration = time.time() - start_time
            return TestResult(test_name, "FAILED", duration, str(e))
    
    def run_core_tests_parallel(self, max_workers: int = 4) -> List[TestSuiteResult]:
        """Run core tests in parallel using ThreadPoolExecutor."""
        
        # Define ONLY the core tests that should exist
        core_tests = [
            ("tests/unit/test_us_001_basic_speech_generation.py", "Basic Speech Generation"),
            ("tests/unit/test_us_002_xtts_optimization.py", "XTTS Engine"),
            ("tests/integration/test_end_to_end_workflows.py", "End-to-End Workflows"),
            ("tests/e2e/test_backend_endpoints.py", "API Endpoints"),
        ]
        
        # Filter to only existing test files
        existing_tests = []
        for test_path, test_name in core_tests:
            full_path = PROJECT_ROOT / test_path
            if full_path.exists():
                existing_tests.append((str(full_path), test_name))
            else:
                print(f"⚠️ Test file not found: {test_path}")
        
        if not existing_tests:
            print("❌ No core test files found!")
            return []
        
        print(f"🚀 Running {len(existing_tests)} core tests with {max_workers} workers...")
        
        # Run tests in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tests
            future_to_test = {
                executor.submit(self.run_test_command, test_path, test_name): (test_path, test_name)
                for test_path, test_name in existing_tests
            }
            
            # Collect results
            test_results = []
            for future in concurrent.futures.as_completed(future_to_test):
                test_path, test_name = future_to_test[future]
                try:
                    result = future.result()
                    test_results.append(result)
                    
                    # Print progress
                    status_icon = "✅" if result.status == "PASSED" else "❌" if result.status == "FAILED" else "⏭️"
                    print(f"{status_icon} {result.name}: {result.status} ({result.duration:.2f}s)")
                    
                except Exception as e:
                    error_result = TestResult(test_name, "FAILED", 0.0, str(e))
                    test_results.append(error_result)
                    print(f"❌ {test_name}: FAILED - {str(e)}")
        
        # Create suite result
        total_tests = len(test_results)
        passed = sum(1 for r in test_results if r.status == "PASSED")
        failed = sum(1 for r in test_results if r.status == "FAILED")
        skipped = sum(1 for r in test_results if r.status == "SKIPPED")
        total_duration = sum(r.duration for r in test_results)
        
        suite_result = TestSuiteResult(
            suite_name="Core TTS Tests",
            total_tests=total_tests,
            passed=passed,
            failed=failed,
            skipped=skipped,
            duration=total_duration,
            results=test_results
        )
        
        return [suite_result]
    
    def run_api_health_check(self) -> TestResult:
        """Quick API health check test."""
        start_time = time.time()
        
        try:
            import requests
            response = requests.get("http://localhost:8000/health", timeout=5)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                return TestResult("API Health Check", "PASSED", duration)
            else:
                return TestResult("API Health Check", "FAILED", duration, f"Status: {response.status_code}")
                
        except Exception as e:
            duration = time.time() - start_time
            return TestResult("API Health Check", "FAILED", duration, str(e))
    
    def run_engine_availability_check(self) -> TestResult:
        """Check TTS engine availability."""
        start_time = time.time()
        
        try:
            # Test engine imports
            import gtts
            import pyttsx3
            import TTS
            
            duration = time.time() - start_time
            return TestResult("TTS Engines Availability", "PASSED", duration)
            
        except Exception as e:
            duration = time.time() - start_time
            return TestResult("TTS Engines Availability", "FAILED", duration, str(e))
    
    def run_quick_functional_tests(self) -> List[TestResult]:
        """Run quick functional tests for core features."""
        
        tests = []
        
        # Engine availability
        tests.append(self.run_engine_availability_check())
        
        # API health (if server is running)
        tests.append(self.run_api_health_check())
        
        return tests
    
    def print_summary(self, suite_results: List[TestSuiteResult], functional_results: List[TestResult]):
        """Print comprehensive test summary."""
        
        total_duration = time.time() - self.start_time
        
        print("\n" + "="*80)
        print("🎯 CORE TTS TEST SUMMARY")
        print("="*80)
        
        # Functional tests summary
        if functional_results:
            print("\n📋 Quick Functional Tests:")
            for result in functional_results:
                status_icon = "✅" if result.status == "PASSED" else "❌"
                print(f"  {status_icon} {result.name}: {result.status} ({result.duration:.2f}s)")
        
        # Suite results summary
        total_tests = 0
        total_passed = 0
        total_failed = 0
        total_skipped = 0
        
        for suite in suite_results:
            print(f"\n📦 {suite.suite_name}:")
            print(f"  Total: {suite.total_tests}, Passed: {suite.passed}, Failed: {suite.failed}, Skipped: {suite.skipped}")
            print(f"  Duration: {suite.duration:.2f}s")
            
            total_tests += suite.total_tests
            total_passed += suite.passed
            total_failed += suite.failed
            total_skipped += suite.skipped
            
            # Show failed tests
            failed_tests = [r for r in suite.results if r.status == "FAILED"]
            if failed_tests:
                print(f"  ❌ Failed Tests:")
                for test in failed_tests[:3]:  # Show first 3 failures
                    print(f"    - {test.name}: {test.error_message[:100] if test.error_message else 'Unknown error'}...")
        
        # Overall summary
        print(f"\n🎯 OVERALL RESULTS:")
        print(f"  Total Tests: {total_tests + len(functional_results)}")
        print(f"  Passed: {total_passed + sum(1 for r in functional_results if r.status == 'PASSED')}")
        print(f"  Failed: {total_failed + sum(1 for r in functional_results if r.status == 'FAILED')}")
        print(f"  Skipped: {total_skipped}")
        print(f"  Total Duration: {total_duration:.2f}s")
        
        # Success rate
        total_all = total_tests + len(functional_results)
        total_passed_all = total_passed + sum(1 for r in functional_results if r.status == 'PASSED')
        success_rate = (total_passed_all / total_all * 100) if total_all > 0 else 0
        
        print(f"  Success Rate: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("  🎉 EXCELLENT - Core functionality is working well!")
        elif success_rate >= 60:
            print("  ⚠️ GOOD - Most core features working, some issues to address")
        else:
            print("  ❌ NEEDS ATTENTION - Significant issues with core functionality")
    
    def save_results(self, suite_results: List[TestSuiteResult], functional_results: List[TestResult]):
        """Save test results to JSON file."""
        
        # Create outputs directory
        outputs_dir = PROJECT_ROOT / "tests" / "outputs"
        outputs_dir.mkdir(parents=True, exist_ok=True)
        
        # Prepare data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_data = {
            "timestamp": timestamp,
            "total_duration": time.time() - self.start_time,
            "functional_tests": [asdict(r) for r in functional_results],
            "test_suites": [asdict(s) for s in suite_results],
            "summary": {
                "total_tests": sum(s.total_tests for s in suite_results) + len(functional_results),
                "total_passed": sum(s.passed for s in suite_results) + sum(1 for r in functional_results if r.status == 'PASSED'),
                "total_failed": sum(s.failed for s in suite_results) + sum(1 for r in functional_results if r.status == 'FAILED'),
                "total_skipped": sum(s.skipped for s in suite_results),
            }
        }
        
        # Save to file
        report_file = outputs_dir / f"core_test_report_{timestamp}.json"
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n📄 Test report saved: {report_file}")

def main():
    """Main test runner function."""
    
    parser = argparse.ArgumentParser(description="Core TTS Test Runner")
    parser.add_argument("--workers", type=int, default=4, help="Number of parallel workers (default: 4)")
    parser.add_argument("--functional-only", action="store_true", help="Run only quick functional tests")
    parser.add_argument("--no-parallel", action="store_true", help="Disable parallel execution")
    
    args = parser.parse_args()
    
    print("🎙️ TTS Core Test Runner - Optimized & Multithreaded")
    print("="*60)
    
    runner = CoreTestRunner()
    
    # Run functional tests
    print("🔍 Running quick functional tests...")
    functional_results = runner.run_quick_functional_tests()
    
    if args.functional_only:
        suite_results = []
    else:
        # Run core test suites
        workers = 1 if args.no_parallel else args.workers
        suite_results = runner.run_core_tests_parallel(max_workers=workers)
    
    # Print summary
    runner.print_summary(suite_results, functional_results)
    
    # Save results
    runner.save_results(suite_results, functional_results)
    
    # Exit with appropriate code
    total_failed = sum(s.failed for s in suite_results) + sum(1 for r in functional_results if r.status == 'FAILED')
    return 0 if total_failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
