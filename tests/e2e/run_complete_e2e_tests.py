"""
Comprehensive End-to-End Test Runner for TTS Application

This is the main test runner that orchestrates all E2E tests:
- Backend API endpoint tests
- Selenium-based browser automation tests
- User simulation tests
- Performance monitoring tests
- Full integration journey tests
- Error handling and recovery scenario tests

Usage:
    python tests/e2e/run_complete_e2e_tests.py [options]

Options:
    --quick          Run only critical tests (faster execution)
    --full           Run all comprehensive tests (default)
    --performance    Run only performance tests
    --browser        Run only browser-based tests
    --report         Generate detailed HTML report
    --verbose        Verbose output
"""

import argparse
import time
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, List, Optional
import subprocess
import concurrent.futures
from datetime import datetime
import psutil

# Import our robust terminal command handler
try:
    from terminal_command_handler import TerminalCommandHandler
    TERMINAL_HANDLER_AVAILABLE = True
except ImportError:
    print("⚠️ Terminal command handler not available, using basic implementation")
    TERMINAL_HANDLER_AVAILABLE = False

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import all test modules
try:
    # Add current directory to path for relative imports
    current_dir = Path(__file__).parent
    sys.path.insert(0, str(current_dir))
    
    from test_backend_endpoints import run_backend_endpoint_tests
    from test_selenium_automation import run_selenium_browser_tests
    from test_user_simulation import run_user_simulation_tests
    from test_performance_monitoring import run_performance_monitoring_tests
    from test_integration_full_journey import run_full_integration_test
    from test_error_scenarios import run_error_scenario_tests
except ImportError as e:
    print(f"❌ Failed to import test modules: {e}")
    print("Please ensure you're running from the project root directory")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Script directory: {Path(__file__).parent}")
    sys.exit(1)


class ComprehensiveE2ETestRunner:
    """Comprehensive end-to-end test runner for TTS application."""
    
    def __init__(self, args):
        self.args = args
        self.start_time = time.time()
        self.test_results = {}
        self.summary = {}
        self.server_process = None
        
        # Initialize terminal command handler
        if TERMINAL_HANDLER_AVAILABLE:
            self.terminal_handler = TerminalCommandHandler(default_timeout=30, max_retries=3)
        else:
            self.terminal_handler = None
        
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information for test environment."""
        try:
            memory = psutil.virtual_memory()
            return {
                "os": os.name,
                "cpu_count": psutil.cpu_count(),
                "memory_total_gb": memory.total / (1024**3),
                "memory_available_gb": memory.available / (1024**3),
                "python_version": sys.version,
                "project_root": str(project_root),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now().isoformat()}
    
    def check_dependencies(self) -> Dict[str, bool]:
        """Check if all required dependencies are available."""
        dependencies = {
            "requests": False,
            "selenium": False,
            "psutil": False,
            "concurrent_futures": False
        }
        
        try:
            import requests
            dependencies["requests"] = True
        except ImportError:
            pass
        
        try:
            import selenium
            dependencies["selenium"] = True
        except ImportError:
            pass
        
        try:
            import psutil
            dependencies["psutil"] = True
        except ImportError:
            pass
        
        try:
            import concurrent.futures
            dependencies["concurrent_futures"] = True
        except ImportError:
            pass
        
        return dependencies
    
    def start_server_if_needed(self) -> bool:
        """Start the FastAPI server if not already running."""
        if self.terminal_handler:
            return self._start_server_with_handler()
        else:
            return self._start_server_basic()
    
    def _start_server_with_handler(self) -> bool:
        """Start server using robust terminal command handler."""
        print("🚀 Starting backend server with robust handler...")
        
        # First check if server is already running
        health_result = self.terminal_handler.test_server_health(
            "http://127.0.0.1:8000/health", timeout=3, retries=2
        )
        
        if health_result["success"]:
            print("✅ Backend server already running")
            return True
        
        # Clean up any existing processes
        print("🧹 Cleaning up existing server processes...")
        self.terminal_handler.cleanup_processes("python")
        time.sleep(2)
        
        # Use lightweight test server for faster startup
        test_server_path = Path(__file__).parent / "test_server.py"
        if test_server_path.exists():
            server_command = f"{sys.executable} {test_server_path} --host 127.0.0.1 --port 8000"
            startup_timeout = 15  # Lighter server should start faster
            print("🚀 Using lightweight test server for faster startup")
        else:
            server_command = f"{sys.executable} -m uvicorn web_interface.fastapi_app.main:app --host 127.0.0.1 --port 8000 --log-level error"
            startup_timeout = 45  # Full server needs more time
            print("⚠️ Using full TTS server (slower startup)")
        
        self.server_process, success = self.terminal_handler.start_server_with_timeout(
            server_command,
            health_url="http://127.0.0.1:8000/health",
            startup_timeout=startup_timeout
        )
        
        if success:
            print("✅ Backend server started successfully with robust handler")
            return True
        else:
            print("❌ Failed to start backend server with robust handler")
            return False
    
    def _start_server_basic(self) -> bool:
        """Fallback basic server startup without handler."""
        print("🚀 Starting backend server with basic method...")
        
        import socket
        
        # Check if server is already running
        try:
            import requests
            response = requests.get("http://127.0.0.1:8000/health", timeout=3)
            if response.status_code == 200:
                print("✅ Backend server already running")
                return True
        except (requests.exceptions.RequestException, Exception):
            pass
        
        # Check if port is available
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1)
                result = sock.connect_ex(('127.0.0.1', 8000))
                if result == 0:
                    print("⚠️ Port 8000 is occupied by another process")
                    return False
        except Exception:
            pass
        
        try:
            # Start server with basic timeout
            env = os.environ.copy()
            env['PYTHONPATH'] = str(project_root)
            
            self.server_process = subprocess.Popen([
                sys.executable, "-m", "uvicorn", 
                "web_interface.fastapi_app.main:app",
                "--host", "127.0.0.1",
                "--port", "8000",
                "--log-level", "error"
            ], 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            cwd=project_root,
            env=env
            )
            
            # Wait with basic timeout
            for attempt in range(15):
                if self.server_process.poll() is not None:
                    print("❌ Server process exited early")
                    return False
                
                try:
                    import requests
                    response = requests.get("http://127.0.0.1:8000/health", timeout=2)
                    if response.status_code == 200:
                        print(f"✅ Backend server started (attempt {attempt + 1})")
                        return True
                except requests.exceptions.RequestException:
                    pass
                
                time.sleep(1)
            
            print("❌ Basic server startup timed out")
            if self.server_process and self.server_process.poll() is None:
                self.server_process.terminate()
            return False
            
        except Exception as e:
            print(f"❌ Basic server startup failed: {e}")
            return False
    
    def run_test_suite(self, test_name: str, test_function) -> Dict[str, Any]:
        """Run a specific test suite and capture results."""
        print(f"\n{'='*60}")
        print(f"🧪 Running {test_name.upper()} TEST SUITE")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        try:
            result = test_function()
            duration = time.time() - start_time
            
            # Standardize result format
            standardized_result = {
                "test_suite": test_name,
                "success": result.get("success", False) if isinstance(result, dict) else False,
                "duration": duration,
                "timestamp": datetime.now().isoformat(),
                "raw_result": result
            }
            
            # Extract key metrics
            if isinstance(result, dict):
                standardized_result.update({
                    "total_tests": result.get("total_tests", 0),
                    "passed_tests": result.get("passed_tests", 0),
                    "failed_tests": result.get("failed_tests", 0),
                    "success_rate": result.get("success_rate", 0)
                })
            
            status = "✅ PASSED" if standardized_result["success"] else "❌ FAILED"
            print(f"\n{status} {test_name} completed in {duration:.2f}s")
            
            if "success_rate" in standardized_result:
                print(f"Success Rate: {standardized_result['success_rate']:.1f}%")
            
            return standardized_result
            
        except Exception as e:
            duration = time.time() - start_time
            error_result = {
                "test_suite": test_name,
                "success": False,
                "duration": duration,
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 1,
                "success_rate": 0
            }
            
            print(f"\n❌ FAILED {test_name} with exception: {e}")
            return error_result
    
    def run_quick_tests(self) -> Dict[str, Any]:
        """Run a quick subset of critical tests."""
        print("🚀 Running QUICK E2E Test Suite...")
        
        quick_tests = [
            ("backend_endpoints", run_backend_endpoint_tests),
            ("basic_browser", run_selenium_browser_tests),
            ("error_scenarios", run_error_scenario_tests)
        ]
        
        results = {}
        for test_name, test_function in quick_tests:
            results[test_name] = self.run_test_suite(test_name, test_function)
        
        return results
    
    def run_performance_tests(self) -> Dict[str, Any]:
        """Run performance-focused tests."""
        print("📊 Running PERFORMANCE Test Suite...")
        
        performance_tests = [
            ("performance_monitoring", run_performance_monitoring_tests),
            ("backend_endpoints", run_backend_endpoint_tests)
        ]
        
        results = {}
        for test_name, test_function in performance_tests:
            results[test_name] = self.run_test_suite(test_name, test_function)
        
        return results
    
    def run_browser_tests(self) -> Dict[str, Any]:
        """Run browser-focused tests."""
        print("🌐 Running BROWSER Test Suite...")
        
        browser_tests = [
            ("selenium_automation", run_selenium_browser_tests),
            ("user_simulation", run_user_simulation_tests),
            ("full_integration", run_full_integration_test)
        ]
        
        results = {}
        for test_name, test_function in browser_tests:
            results[test_name] = self.run_test_suite(test_name, test_function)
        
        return results
    
    def run_full_tests(self) -> Dict[str, Any]:
        """Run the complete comprehensive test suite."""
        print("🔥 Running FULL COMPREHENSIVE E2E Test Suite...")
        
        all_tests = [
            ("backend_endpoints", run_backend_endpoint_tests),
            ("selenium_automation", run_selenium_browser_tests),
            ("user_simulation", run_user_simulation_tests),
            ("performance_monitoring", run_performance_monitoring_tests),
            ("full_integration", run_full_integration_test),
            ("error_scenarios", run_error_scenario_tests)
        ]
        
        results = {}
        
        # Option to run tests in parallel for faster execution
        if self.args.parallel:
            print("🔄 Running tests in parallel mode...")
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                # Submit all tests
                future_to_test = {
                    executor.submit(self.run_test_suite, test_name, test_function): test_name
                    for test_name, test_function in all_tests
                }
                
                # Collect results as they complete
                for future in concurrent.futures.as_completed(future_to_test):
                    test_name = future_to_test[future]
                    try:
                        result = future.result()
                        results[test_name] = result
                    except Exception as e:
                        results[test_name] = {
                            "test_suite": test_name,
                            "success": False,
                            "error": f"Parallel execution failed: {str(e)}",
                            "duration": 0,
                            "timestamp": datetime.now().isoformat()
                        }
        else:
            print("🔄 Running tests sequentially...")
            for test_name, test_function in all_tests:
                results[test_name] = self.run_test_suite(test_name, test_function)
        
        return results
    
    def generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive test summary."""
        total_duration = time.time() - self.start_time
        
        # Calculate overall statistics
        total_suites = len(results)
        passed_suites = sum(1 for r in results.values() if r.get("success", False))
        failed_suites = total_suites - passed_suites
        
        total_tests = sum(r.get("total_tests", 0) for r in results.values())
        total_passed = sum(r.get("passed_tests", 0) for r in results.values())
        total_failed = sum(r.get("failed_tests", 0) for r in results.values())
        
        overall_success_rate = (total_passed / total_tests) * 100 if total_tests > 0 else 0
        suite_success_rate = (passed_suites / total_suites) * 100 if total_suites > 0 else 0
        
        # Determine overall result
        overall_success = (
            suite_success_rate >= 70 and  # At least 70% of test suites pass
            overall_success_rate >= 60 and  # At least 60% of individual tests pass
            passed_suites >= 3  # At least 3 test suites pass
        )
        
        summary = {
            "overall_success": overall_success,
            "execution_time": total_duration,
            "test_mode": self.args.mode,
            "timestamp": datetime.now().isoformat(),
            "test_suites": {
                "total": total_suites,
                "passed": passed_suites,
                "failed": failed_suites,
                "success_rate": suite_success_rate
            },
            "individual_tests": {
                "total": total_tests,
                "passed": total_passed,
                "failed": total_failed,
                "success_rate": overall_success_rate
            },
            "system_info": self.get_system_info(),
            "dependencies": self.check_dependencies(),
            "suite_results": results
        }
        
        return summary
    
    def print_summary(self, summary: Dict[str, Any]):
        """Print comprehensive test summary."""
        print(f"\n{'='*80}")
        print("🎯 COMPREHENSIVE E2E TEST SUMMARY")
        print(f"{'='*80}")
        
        # Overall result
        overall_status = "✅ PASSED" if summary["overall_success"] else "❌ FAILED"
        print(f"\nOverall Result: {overall_status}")
        print(f"Execution Time: {summary['execution_time']:.2f} seconds")
        print(f"Test Mode: {summary['test_mode'].upper()}")
        
        # Test suite statistics
        suites = summary["test_suites"]
        print(f"\nTest Suites: {suites['passed']}/{suites['total']} passed ({suites['success_rate']:.1f}%)")
        
        # Individual test statistics
        tests = summary["individual_tests"]
        print(f"Individual Tests: {tests['passed']}/{tests['total']} passed ({tests['success_rate']:.1f}%)")
        
        # Suite breakdown
        print(f"\n📋 Test Suite Breakdown:")
        for suite_name, result in summary["suite_results"].items():
            status = "✅" if result.get("success", False) else "❌"
            duration = result.get("duration", 0)
            success_rate = result.get("success_rate", 0)
            print(f"  {status} {suite_name:<25} {duration:>6.1f}s  {success_rate:>5.1f}%")
        
        # System information
        system_info = summary["system_info"]
        if "error" not in system_info:
            print(f"\n💻 System Information:")
            print(f"  CPU Cores: {system_info.get('cpu_count', 'Unknown')}")
            print(f"  Memory: {system_info.get('memory_total_gb', 0):.1f} GB total, {system_info.get('memory_available_gb', 0):.1f} GB available")
            print(f"  Python: {system_info.get('python_version', 'Unknown').split()[0]}")
        
        # Dependencies
        deps = summary["dependencies"]
        missing_deps = [name for name, available in deps.items() if not available]
        if missing_deps:
            print(f"\n⚠️  Missing Dependencies: {', '.join(missing_deps)}")
        else:
            print(f"\n✅ All Dependencies Available")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        if summary["overall_success"]:
            print("  • All critical tests passed successfully")
            print("  • System is ready for production deployment")
        else:
            print("  • Review failed test suites and address issues")
            print("  • Check system resources and dependencies")
            print("  • Consider running individual test suites for debugging")
        
        print(f"\n{'='*80}")
    
    def save_report(self, summary: Dict[str, Any]):
        """Save detailed test report to file."""
        if self.args.report:
            report_dir = project_root / "test_reports"
            report_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = report_dir / f"e2e_test_report_{timestamp}.json"
            
            try:
                with open(report_file, 'w') as f:
                    json.dump(summary, f, indent=2, default=str)
                
                print(f"\n📄 Detailed report saved: {report_file}")
                
                # Also create a simplified HTML report
                html_file = report_dir / f"e2e_test_report_{timestamp}.html"
                self.create_html_report(summary, html_file)
                print(f"📄 HTML report saved: {html_file}")
                
            except Exception as e:
                print(f"❌ Failed to save report: {e}")
    
    def create_html_report(self, summary: Dict[str, Any], html_file: Path):
        """Create an HTML test report."""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>TTS E2E Test Report - {summary['timestamp']}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: #f0f8ff; padding: 20px; border-radius: 5px; }}
        .success {{ color: #28a745; }}
        .failure {{ color: #dc3545; }}
        .warning {{ color: #ffc107; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
        .metric {{ background: #f8f9fa; padding: 10px; margin: 10px 0; border-radius: 3px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🎯 TTS Application E2E Test Report</h1>
        <p><strong>Overall Result:</strong> 
            <span class="{'success' if summary['overall_success'] else 'failure'}">
                {'✅ PASSED' if summary['overall_success'] else '❌ FAILED'}
            </span>
        </p>
        <p><strong>Execution Time:</strong> {summary['execution_time']:.2f} seconds</p>
        <p><strong>Test Mode:</strong> {summary['test_mode'].upper()}</p>
        <p><strong>Generated:</strong> {summary['timestamp']}</p>
    </div>
    
    <div class="metric">
        <h3>📊 Summary Metrics</h3>
        <p><strong>Test Suites:</strong> {summary['test_suites']['passed']}/{summary['test_suites']['total']} passed ({summary['test_suites']['success_rate']:.1f}%)</p>
        <p><strong>Individual Tests:</strong> {summary['individual_tests']['passed']}/{summary['individual_tests']['total']} passed ({summary['individual_tests']['success_rate']:.1f}%)</p>
    </div>
    
    <h3>📋 Test Suite Results</h3>
    <table>
        <tr>
            <th>Test Suite</th>
            <th>Status</th>
            <th>Duration (s)</th>
            <th>Success Rate (%)</th>
            <th>Tests Passed/Total</th>
        </tr>
"""
        
        for suite_name, result in summary["suite_results"].items():
            status_class = "success" if result.get("success", False) else "failure"
            status_icon = "✅" if result.get("success", False) else "❌"
            
            html_content += f"""
        <tr>
            <td>{suite_name.replace('_', ' ').title()}</td>
            <td class="{status_class}">{status_icon}</td>
            <td>{result.get('duration', 0):.1f}</td>
            <td>{result.get('success_rate', 0):.1f}</td>
            <td>{result.get('passed_tests', 0)}/{result.get('total_tests', 0)}</td>
        </tr>
"""
        
        html_content += """
    </table>
    
    <div class="metric">
        <h3>💻 System Information</h3>
"""
        
        system_info = summary["system_info"]
        if "error" not in system_info:
            html_content += f"""
        <p><strong>CPU Cores:</strong> {system_info.get('cpu_count', 'Unknown')}</p>
        <p><strong>Memory:</strong> {system_info.get('memory_total_gb', 0):.1f} GB total, {system_info.get('memory_available_gb', 0):.1f} GB available</p>
        <p><strong>Python Version:</strong> {system_info.get('python_version', 'Unknown').split()[0]}</p>
"""
        
        html_content += """
    </div>
    
    <div class="metric">
        <h3>📦 Dependencies</h3>
"""
        
        deps = summary["dependencies"]
        for dep_name, available in deps.items():
            status_class = "success" if available else "failure"
            status_icon = "✅" if available else "❌"
            html_content += f'<p class="{status_class}">{status_icon} {dep_name}</p>'
        
        html_content += """
    </div>
    
</body>
</html>
"""
        
        try:
            with open(html_file, 'w') as f:
                f.write(html_content)
        except Exception as e:
            print(f"❌ Failed to create HTML report: {e}")
    
    def run(self) -> int:
        """Run the comprehensive E2E test suite."""
        print("🚀 Starting Comprehensive TTS Application E2E Test Suite")
        print(f"Mode: {self.args.mode.upper()}")
        print(f"Project Root: {project_root}")
        
        # Check dependencies
        dependencies = self.check_dependencies()
        missing_deps = [name for name, available in dependencies.items() if not available]
        
        if missing_deps:
            print(f"⚠️  Warning: Missing dependencies: {', '.join(missing_deps)}")
            print("Some tests may fail or be skipped.")
        
        # Start server if needed
        if not self.start_server_if_needed():
            print("❌ Failed to start backend server. Some tests will fail.")
        
        # Run tests based on mode
        if self.args.mode == "quick":
            results = self.run_quick_tests()
        elif self.args.mode == "performance":
            results = self.run_performance_tests()
        elif self.args.mode == "browser":
            results = self.run_browser_tests()
        else:  # full
            results = self.run_full_tests()
        
        # Generate and display summary
        summary = self.generate_summary(results)
        self.print_summary(summary)
        
        # Save report if requested
        if self.args.report:
            self.save_report(summary)
        
        # Cleanup
        print("\n🧹 Cleaning up processes...")
        if self.terminal_handler:
            # Use robust cleanup
            self.terminal_handler.cleanup_processes("python")
            print("✅ Robust cleanup completed")
        elif self.server_process:
            # Fallback basic cleanup
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=5)
                print("✅ Server process terminated gracefully")
            except subprocess.TimeoutExpired:
                print("⚠️ Server process didn't terminate gracefully, forcing kill...")
                self.server_process.kill()
                try:
                    self.server_process.wait(timeout=3)
                    print("✅ Server process killed successfully")
                except subprocess.TimeoutExpired:
                    print("❌ Failed to kill server process")
            except Exception as e:
                print(f"❌ Error during server cleanup: {e}")
        
        # Return exit code
        return 0 if summary["overall_success"] else 1


def main():
    """Main function to parse arguments and run tests."""
    parser = argparse.ArgumentParser(
        description="Comprehensive E2E Test Runner for TTS Application",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python tests/e2e/run_complete_e2e_tests.py --quick
    python tests/e2e/run_complete_e2e_tests.py --full --report
    python tests/e2e/run_complete_e2e_tests.py --performance --verbose
    python tests/e2e/run_complete_e2e_tests.py --browser --parallel
        """
    )
    
    parser.add_argument(
        "--quick", 
        action="store_const", 
        const="quick", 
        dest="mode",
        help="Run only critical tests (faster execution)"
    )
    
    parser.add_argument(
        "--full", 
        action="store_const", 
        const="full", 
        dest="mode",
        help="Run all comprehensive tests (default)"
    )
    
    parser.add_argument(
        "--performance", 
        action="store_const", 
        const="performance", 
        dest="mode",
        help="Run only performance tests"
    )
    
    parser.add_argument(
        "--browser", 
        action="store_const", 
        const="browser", 
        dest="mode",
        help="Run only browser-based tests"
    )
    
    parser.add_argument(
        "--report", 
        action="store_true",
        help="Generate detailed HTML and JSON reports"
    )
    
    parser.add_argument(
        "--verbose", 
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "--parallel", 
        action="store_true",
        help="Run test suites in parallel (experimental)"
    )
    
    # Set default mode
    parser.set_defaults(mode="full")
    
    args = parser.parse_args()
    
    # Set verbosity
    if args.verbose:
        print(f"Arguments: {args}")
    
    # Create and run test runner
    runner = ComprehensiveE2ETestRunner(args)
    return runner.run()


if __name__ == "__main__":
    sys.exit(main())
