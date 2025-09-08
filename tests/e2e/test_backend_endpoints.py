"""
Comprehensive Backend API Endpoint Tests

Tests all FastAPI endpoints from initialization to response,
validates request/response cycles, and checks error handling.
"""

import pytest
import requests
import time
import json
import threading
import subprocess
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
import psutil
import socket


class BackendAPITester:
    """Comprehensive backend API testing class."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.server_process = None
        self.test_results = {}
        
    def is_port_in_use(self, port: int) -> bool:
        """Check if a port is already in use."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('localhost', port)) == 0
    
    def start_backend_server(self, timeout: int = 30) -> bool:
        """Start the FastAPI backend server if not already running."""
        port = int(self.base_url.split(':')[-1])
        
        # Check if server is already running
        if self.is_port_in_use(port):
            print(f"Server already running on port {port}")
            return self.wait_for_server_ready(timeout)
        
        try:
            # Change to project root directory
            project_root = Path(__file__).parent.parent.parent
            os.chdir(project_root)
            
            # Start FastAPI server
            self.server_process = subprocess.Popen([
                sys.executable, "-m", "uvicorn", 
                "web_interface.fastapi_app.main:app",
                "--host", "0.0.0.0",
                "--port", str(port),
                "--reload"
            ], 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            cwd=project_root
            )
            
            print(f"Starting FastAPI server on port {port}...")
            return self.wait_for_server_ready(timeout)
            
        except Exception as e:
            print(f"Failed to start server: {e}")
            return False
    
    def wait_for_server_ready(self, timeout: int = 30) -> bool:
        """Wait for server to be ready to accept requests."""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"{self.base_url}/health", timeout=5)
                if response.status_code == 200:
                    print("Server is ready!")
                    return True
            except requests.exceptions.RequestException:
                pass
            
            time.sleep(1)
        
        print(f"Server not ready after {timeout} seconds")
        return False
    
    def stop_backend_server(self):
        """Stop the backend server process."""
        if self.server_process:
            self.server_process.terminate()
            self.server_process.wait(timeout=10)
            self.server_process = None
    
    def test_health_endpoint(self) -> Dict[str, Any]:
        """Test /health endpoint."""
        test_name = "health_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate response structure
            if result["success"] and result["data"]:
                expected_fields = ["status", "components", "text_limits", "timestamp"]
                missing_fields = [field for field in expected_fields if field not in result["data"]]
                if missing_fields:
                    result["success"] = False
                    result["error"] = f"Missing fields: {missing_fields}"
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_available_voices_endpoint(self) -> Dict[str, Any]:
        """Test /available-voices endpoint."""
        test_name = "available_voices_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/available-voices", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate response structure
            if result["success"] and result["data"]:
                expected_fields = ["voices", "total", "supported_languages", "supported_formats"]
                missing_fields = [field for field in expected_fields if field not in result["data"]]
                if missing_fields:
                    result["success"] = False
                    result["error"] = f"Missing fields: {missing_fields}"
                else:
                    # Validate voices array structure
                    voices = result["data"].get("voices", [])
                    if voices:
                        voice_fields = ["id", "name", "description", "gender", "age_group", "language"]
                        for voice in voices:
                            missing_voice_fields = [field for field in voice_fields if field not in voice]
                            if missing_voice_fields:
                                result["success"] = False
                                result["error"] = f"Voice missing fields: {missing_voice_fields}"
                                break
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_performance_metrics_endpoint(self) -> Dict[str, Any]:
        """Test /performance-metrics endpoint."""
        test_name = "performance_metrics_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/performance-metrics", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate response structure
            if result["success"] and result["data"]:
                expected_fields = ["memory_used", "memory_total", "cpu_percent", "cache_hit_rate", 
                                 "cache_items", "total_generations", "avg_processing_time", 
                                 "success_rate", "timestamp"]
                missing_fields = [field for field in expected_fields if field not in result["data"]]
                if missing_fields:
                    result["success"] = False
                    result["error"] = f"Missing fields: {missing_fields}"
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_generate_speech_endpoint(self) -> Dict[str, Any]:
        """Test /generate-speech endpoint."""
        test_name = "generate_speech_endpoint"
        start_time = time.time()
        
        try:
            # Test data
            test_payload = {
                "text": "Hello, this is a test.",
                "voice_description": "default",
                "output_format": "wav",
                "use_cache": True,
                "use_async": False,
                "use_load_balancer": False
            }
            
            response = self.session.post(
                f"{self.base_url}/generate-speech",
                json=test_payload,
                timeout=30
            )
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code in [200, 400, 500] else None,
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate response structure for successful requests
            if result["success"] and result["data"]:
                expected_fields = ["success", "text", "voice_description", "processing_time", 
                                 "audio_size", "audio_format"]
                missing_fields = [field for field in expected_fields if field not in result["data"]]
                if missing_fields:
                    result["success"] = False
                    result["error"] = f"Missing fields: {missing_fields}"
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_api_info_endpoint(self) -> Dict[str, Any]:
        """Test /api endpoint."""
        test_name = "api_info_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/api", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate response structure
            if result["success"] and result["data"]:
                expected_fields = ["message", "version", "status", "docs", "health", "endpoints"]
                missing_fields = [field for field in expected_fields if field not in result["data"]]
                if missing_fields:
                    result["success"] = False
                    result["error"] = f"Missing fields: {missing_fields}"
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_root_endpoint(self) -> Dict[str, Any]:
        """Test / root endpoint."""
        test_name = "root_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "content_type": response.headers.get("content-type", ""),
                "content_length": len(response.content),
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate HTML content
            if result["success"]:
                if "text/html" not in result["content_type"]:
                    result["success"] = False
                    result["error"] = f"Expected HTML content, got {result['content_type']}"
                elif result["content_length"] < 100:
                    result["success"] = False
                    result["error"] = f"Content too short: {result['content_length']} bytes"
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "content_type": None,
                "content_length": 0,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_ui_endpoint(self) -> Dict[str, Any]:
        """Test /ui endpoint for testing interface."""
        test_name = "ui_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/ui", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": duration,
                "content_type": response.headers.get("content-type", ""),
                "content_length": len(response.content),
                "error": None if response.status_code == 200 else response.text
            }
            
            # Validate HTML content
            if result["success"]:
                if "text/html" not in result["content_type"]:
                    result["success"] = False
                    result["error"] = f"Expected HTML content, got {result['content_type']}"
                elif result["content_length"] < 100:
                    result["success"] = False
                    result["error"] = f"Content too short: {result['content_length']} bytes"
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "content_type": None,
                "content_length": 0,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling with invalid requests."""
        test_name = "error_handling"
        start_time = time.time()
        
        try:
            # Test invalid TTS request
            invalid_payload = {
                "text": "",  # Empty text should fail validation
                "voice_description": "invalid",
                "output_format": "invalid_format"
            }
            
            response = self.session.post(
                f"{self.base_url}/generate-speech",
                json=invalid_payload,
                timeout=10
            )
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code in [400, 422],  # Expect validation error
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code in [400, 422] else None,
                "error": None if response.status_code in [400, 422] else "Expected validation error"
            }
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def test_nonexistent_endpoint(self) -> Dict[str, Any]:
        """Test 404 handling for non-existent endpoints."""
        test_name = "nonexistent_endpoint"
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/nonexistent-endpoint", timeout=10)
            duration = time.time() - start_time
            
            result = {
                "test_name": test_name,
                "success": response.status_code == 404,
                "status_code": response.status_code,
                "response_time": duration,
                "data": response.json() if response.status_code == 404 else None,
                "error": None if response.status_code == 404 else "Expected 404 error"
            }
            
        except Exception as e:
            duration = time.time() - start_time
            result = {
                "test_name": test_name,
                "success": False,
                "status_code": None,
                "response_time": duration,
                "data": None,
                "error": str(e)
            }
        
        self.test_results[test_name] = result
        return result
    
    def run_all_endpoint_tests(self) -> Dict[str, Any]:
        """Run all endpoint tests and return comprehensive results."""
        print("Starting comprehensive backend endpoint tests...")
        
        # Start server if not running
        if not self.start_backend_server():
            return {
                "server_startup": False,
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "error": "Failed to start backend server"
            }
        
        # Run all tests
        test_methods = [
            self.test_health_endpoint,
            self.test_available_voices_endpoint,
            self.test_performance_metrics_endpoint,
            self.test_generate_speech_endpoint,
            self.test_api_info_endpoint,
            self.test_root_endpoint,
            self.test_ui_endpoint,
            self.test_error_handling,
            self.test_nonexistent_endpoint
        ]
        
        total_tests = len(test_methods)
        passed_tests = 0
        failed_tests = 0
        
        for test_method in test_methods:
            try:
                result = test_method()
                if result["success"]:
                    passed_tests += 1
                    print(f"✅ {result['test_name']}: PASSED ({result['response_time']:.2f}s)")
                else:
                    failed_tests += 1
                    print(f"❌ {result['test_name']}: FAILED - {result['error']}")
            except Exception as e:
                failed_tests += 1
                print(f"❌ {test_method.__name__}: EXCEPTION - {str(e)}")
        
        # Calculate overall results
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
        
        summary = {
            "server_startup": True,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": success_rate,
            "test_results": self.test_results,
            "timestamp": time.time()
        }
        
        print(f"\n📊 Backend API Test Summary:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {passed_tests}")
        print(f"   Failed: {failed_tests}")
        print(f"   Success Rate: {success_rate:.1f}%")
        
        return summary
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_backend_server()
        self.session.close()


def run_backend_endpoint_tests():
    """Main function to run backend endpoint tests."""
    tester = BackendAPITester()
    
    try:
        return tester.run_all_endpoint_tests()
    finally:
        tester.cleanup()


# Pytest test functions
@pytest.fixture(scope="module")
def api_tester():
    """Fixture to provide API tester instance."""
    tester = BackendAPITester()
    yield tester
    tester.cleanup()


def test_health_endpoint(api_tester):
    """Test /health endpoint."""
    result = api_tester.test_health_endpoint()
    assert result["success"], f"Health endpoint failed: {result.get('error', 'Unknown error')}"


def test_available_voices_endpoint(api_tester):
    """Test /available-voices endpoint.""" 
    result = api_tester.test_available_voices_endpoint()
    assert result["success"], f"Available voices endpoint failed: {result.get('error', 'Unknown error')}"


def test_performance_metrics_endpoint(api_tester):
    """Test /performance-metrics endpoint."""
    result = api_tester.test_performance_metrics_endpoint()
    assert result["success"], f"Performance metrics endpoint failed: {result.get('error', 'Unknown error')}"


def test_generate_speech_endpoint(api_tester):
    """Test /generate-speech endpoint."""
    result = api_tester.test_generate_speech_endpoint()
    assert result["success"], f"Generate speech endpoint failed: {result.get('error', 'Unknown error')}"


def test_api_info_endpoint(api_tester):
    """Test /api endpoint."""
    result = api_tester.test_api_info_endpoint()
    assert result["success"], f"API info endpoint failed: {result.get('error', 'Unknown error')}"


def test_root_endpoint(api_tester):
    """Test / root endpoint."""
    result = api_tester.test_root_endpoint()
    assert result["success"], f"Root endpoint failed: {result.get('error', 'Unknown error')}"


def test_ui_endpoint(api_tester):
    """Test /ui endpoint."""
    result = api_tester.test_ui_endpoint()
    assert result["success"], f"UI endpoint failed: {result.get('error', 'Unknown error')}"


def test_error_handling(api_tester):
    """Test error handling with invalid requests."""
    result = api_tester.test_error_handling()
    assert result["success"], f"Error handling test failed: {result.get('error', 'Unknown error')}"


def test_nonexistent_endpoint(api_tester):
    """Test 404 handling for non-existent endpoints."""
    result = api_tester.test_nonexistent_endpoint()
    assert result["success"], f"Nonexistent endpoint test failed: {result.get('error', 'Unknown error')}"


if __name__ == "__main__":
    results = run_backend_endpoint_tests()
    
    # Print detailed results
    print("\n" + "="*60)
    print("DETAILED TEST RESULTS")
    print("="*60)
    
    for test_name, result in results.get("test_results", {}).items():
        print(f"\n{test_name.upper()}:")
        print(f"  Status: {'✅ PASSED' if result['success'] else '❌ FAILED'}")
        print(f"  Response Time: {result['response_time']:.2f}s")
        print(f"  Status Code: {result.get('status_code', 'N/A')}")
        if result.get('error'):
            print(f"  Error: {result['error']}")
    
    # Exit with appropriate code
    sys.exit(0 if results.get("success_rate", 0) == 100 else 1)
