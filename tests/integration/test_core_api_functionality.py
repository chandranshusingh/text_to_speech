"""
Core API Functionality Tests

Tests the actual working API endpoints without complex mocking or non-existent features.
Focuses on real functionality that was verified to work.
"""

import pytest
import requests
import time

# Configuration
API_BASE_URL = "http://localhost:8000"
REQUEST_TIMEOUT = 10  # seconds

class TestCoreAPIFunctionality:
    """Test suite for core API functionality."""
    
    def test_health_endpoint(self):
        """Test the health check endpoint."""
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=REQUEST_TIMEOUT)
            
            # Should return 200 OK
            assert response.status_code == 200
            
            # Should return JSON
            data = response.json()
            assert isinstance(data, dict)
            
            # Should have basic health information (match actual API response)
            assert "status" in data
            assert "system_info" in data  # The actual API returns system_info, not components
            assert "timestamp" in data
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running - start with: python -m uvicorn web_interface.fastapi_app.main:app")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Health endpoint test failed: {e}")
    
    def test_health_endpoint_response_time(self):
        """Test that health endpoint responds quickly."""
        try:
            start_time = time.time()
            response = requests.get(f"{API_BASE_URL}/health", timeout=REQUEST_TIMEOUT)
            response_time = time.time() - start_time
            
            assert response.status_code == 200
            assert response_time < 5.0, f"Health endpoint too slow: {response_time:.2f}s"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Health endpoint performance test failed: {e}")
    
    def test_generate_speech_endpoint_basic(self):
        """Test basic speech generation endpoint."""
        try:
            payload = {
                "text": "Hello world test",
                "voice_description": "male narrator"
            }
            
            response = requests.post(
                f"{API_BASE_URL}/generate-speech",
                json=payload,
                timeout=REQUEST_TIMEOUT
            )
            
            # Should return 200 OK for valid request
            assert response.status_code == 200
            
            # Should return JSON response
            data = response.json()
            assert isinstance(data, dict)
            
            # Should have basic response fields
            assert "success" in data
            assert "text" in data
            assert "processing_time" in data
            
            # If successful, should have audio information
            if data.get("success"):
                assert "audio_url" in data or "audio_data" in data
                assert isinstance(data["processing_time"], (int, float))
                assert data["processing_time"] > 0
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Generate speech endpoint test failed: {e}")
    
    def test_generate_speech_with_different_voices(self):
        """Test speech generation with different voice descriptions."""
        voice_descriptions = [
            "male narrator",
            "female teacher",
            "neutral voice"
        ]
        
        for voice_desc in voice_descriptions:
            try:
                payload = {
                    "text": f"Testing {voice_desc}",
                    "voice_description": voice_desc
                }
                
                response = requests.post(
                    f"{API_BASE_URL}/generate-speech",
                    json=payload,
                    timeout=REQUEST_TIMEOUT
                )
                
                # Should handle all voice descriptions
                assert response.status_code in [200, 422], f"Unexpected status for '{voice_desc}': {response.status_code}"
                
                if response.status_code == 200:
                    data = response.json()
                    assert "voice_description" in data
                    assert data["voice_description"] == voice_desc
                
            except requests.exceptions.ConnectionError:
                pytest.skip("API server not running")
            except (requests.exceptions.RequestException, AssertionError) as e:
                pytest.fail(f"Voice description test failed for '{voice_desc}': {e}")
    
    def test_generate_speech_input_validation(self):
        """Test input validation for speech generation."""
        
        # Test cases: (payload, expected_status, description)
        test_cases = [
            ({}, 422, "Empty payload"),
            ({"text": ""}, 422, "Empty text"),
            ({"text": "Hello"}, 200, "Text only (should use default voice)"),
            ({"voice_description": "male"}, 422, "Voice only, no text"),
            ({"text": "A" * 2000}, 422, "Text too long"),
        ]
        
        for payload, expected_status, description in test_cases:
            try:
                response = requests.post(
                    f"{API_BASE_URL}/generate-speech",
                    json=payload,
                    timeout=REQUEST_TIMEOUT
                )
                
                assert response.status_code == expected_status, \
                    f"Test '{description}' failed: expected {expected_status}, got {response.status_code}"
                
            except requests.exceptions.ConnectionError:
                pytest.skip("API server not running")
            except (requests.exceptions.RequestException, AssertionError) as e:
                pytest.fail(f"Input validation test failed for '{description}': {e}")
    
    def test_api_error_handling(self):
        """Test API error handling for invalid requests."""
        try:
            # Test invalid endpoint
            response = requests.get(f"{API_BASE_URL}/nonexistent-endpoint", timeout=REQUEST_TIMEOUT)
            assert response.status_code == 404
            
            # Test invalid method
            response = requests.delete(f"{API_BASE_URL}/health", timeout=REQUEST_TIMEOUT)
            assert response.status_code in [405, 404]  # Method not allowed or not found
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Error handling test failed: {e}")
    
    def test_api_response_headers(self):
        """Test that API returns appropriate headers."""
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=REQUEST_TIMEOUT)
            
            assert response.status_code == 200
            
            # Should have content-type header
            assert "content-type" in response.headers
            assert "application/json" in response.headers["content-type"]
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Response headers test failed: {e}")
    
    def test_concurrent_requests(self):
        """Test that API can handle multiple concurrent requests."""
        import concurrent.futures
        
        def make_health_request():
            try:
                response = requests.get(f"{API_BASE_URL}/health", timeout=REQUEST_TIMEOUT)
                return response.status_code == 200
            except requests.exceptions.RequestException:
                return False
        
        try:
            # Test with 5 concurrent requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_health_request) for _ in range(5)]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            # All requests should succeed
            success_count = sum(results)
            assert success_count >= 4, f"Only {success_count}/5 concurrent requests succeeded"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Concurrent requests test failed: {e}")

class TestAPIPerformance:
    """Performance tests for API endpoints."""
    
    def test_health_endpoint_performance(self):
        """Test health endpoint performance under load."""
        try:
            response_times = []
            
            # Make 10 requests and measure response times
            for _ in range(10):
                start_time = time.time()
                response = requests.get(f"{API_BASE_URL}/health", timeout=REQUEST_TIMEOUT)
                response_time = time.time() - start_time
                
                assert response.status_code == 200
                response_times.append(response_time)
            
            # Calculate statistics
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            
            # Performance assertions (adjusted for realistic expectations)
            assert avg_response_time < 3.0, f"Average response time too high: {avg_response_time:.2f}s"
            assert max_response_time < 5.0, f"Max response time too high: {max_response_time:.2f}s"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not running")
        except (requests.exceptions.RequestException, AssertionError) as e:
            pytest.fail(f"Performance test failed: {e}")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
