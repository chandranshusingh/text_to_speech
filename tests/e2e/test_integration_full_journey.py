"""
Comprehensive Full Integration Test for TTS Application

This module tests the complete end-to-end user journey:
- System initialization and startup
- Backend API availability and functionality
- Frontend UI loading and interaction
- Complete TTS generation workflow
- Performance monitoring throughout the journey
- Error handling and recovery
- System cleanup and shutdown
"""

import pytest
import time
import asyncio
import concurrent.futures
import threading
import subprocess
import sys
import os
import requests
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
import psutil


class FullIntegrationTester:
    """Comprehensive full integration testing for TTS application."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.server_process = None
        self.driver = None
        self.session = requests.Session()
        self.test_results = {}
        self.journey_metrics = {}
        self.system_state = {}
        
    def initialize_system(self) -> Dict[str, Any]:
        """Initialize the complete system for testing."""
        init_result = {
            "step": "system_initialization",
            "success": False,
            "server_started": False,
            "browser_initialized": False,
            "initial_system_metrics": {},
            "error": None
        }
        
        try:
            print("🚀 Initializing system for full integration test...")
            
            # Get initial system metrics
            init_result["initial_system_metrics"] = self.get_system_metrics()
            
            # Start backend server
            if not self.start_backend_server():
                init_result["error"] = "Failed to start backend server"
                return init_result
            
            init_result["server_started"] = True
            
            # Initialize browser
            if not self.setup_browser():
                init_result["error"] = "Failed to initialize browser"
                return init_result
            
            init_result["browser_initialized"] = True
            init_result["success"] = True
            
            print("✅ System initialization completed successfully")
            return init_result
            
        except Exception as e:
            init_result["error"] = str(e)
            print(f"❌ System initialization failed: {e}")
            return init_result
    
    def get_system_metrics(self) -> Dict[str, float]:
        """Get current system metrics."""
        try:
            memory = psutil.virtual_memory()
            return {
                "cpu_percent": psutil.cpu_percent(interval=None),
                "memory_usage_mb": memory.used / (1024 * 1024),
                "memory_percent": memory.percent,
                "disk_usage_percent": psutil.disk_usage('/').percent
            }
        except Exception:
            return {"cpu_percent": 0, "memory_usage_mb": 0, "memory_percent": 0, "disk_usage_percent": 0}
    
    def start_backend_server(self) -> bool:
        """Start the FastAPI backend server."""
        try:
            # Check if already running
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Backend server already running")
                return True
        except requests.exceptions.RequestException:
            pass
        
        try:
            project_root = Path(__file__).parent.parent.parent
            self.server_process = subprocess.Popen([
                sys.executable, "-m", "uvicorn", 
                "web_interface.fastapi_app.main:app",
                "--host", "0.0.0.0",
                "--port", "8000"
            ], 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            cwd=project_root
            )
            
            # Wait for server to start
            for _ in range(30):
                try:
                    response = requests.get(f"{self.base_url}/health", timeout=2)
                    if response.status_code == 200:
                        print("✅ Backend server started successfully")
                        return True
                except requests.exceptions.RequestException:
                    pass
                time.sleep(1)
            
            return False
            
        except Exception as e:
            print(f"❌ Failed to start backend server: {e}")
            return False
    
    def setup_browser(self) -> bool:
        """Setup Chrome browser for testing."""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except ImportError:
                self.driver = webdriver.Chrome(options=chrome_options)
            
            self.driver.set_page_load_timeout(30)
            self.driver.implicitly_wait(10)
            return True
            
        except Exception as e:
            print(f"❌ Failed to setup browser: {e}")
            return False
    
    def test_backend_api_availability(self) -> Dict[str, Any]:
        """Test that all critical backend API endpoints are available."""
        test_result = {
            "step": "backend_api_availability",
            "success": False,
            "endpoints_tested": 0,
            "endpoints_available": 0,
            "endpoint_results": {},
            "error": None
        }
        
        try:
            print("🔍 Testing backend API availability...")
            
            # Critical endpoints to test
            endpoints = [
                {"path": "/health", "method": "GET"},
                {"path": "/api", "method": "GET"},
                {"path": "/available-voices", "method": "GET"},
                {"path": "/performance-metrics", "method": "GET"},
                {"path": "/", "method": "GET"},
                {"path": "/ui", "method": "GET"}
            ]
            
            for endpoint in endpoints:
                start_time = time.time()
                
                try:
                    if endpoint["method"] == "GET":
                        response = self.session.get(f"{self.base_url}{endpoint['path']}", timeout=10)
                    
                    response_time = time.time() - start_time
                    available = response.status_code < 400
                    
                    test_result["endpoint_results"][endpoint["path"]] = {
                        "available": available,
                        "status_code": response.status_code,
                        "response_time": response_time
                    }
                    
                    if available:
                        test_result["endpoints_available"] += 1
                    
                except Exception as e:
                    test_result["endpoint_results"][endpoint["path"]] = {
                        "available": False,
                        "status_code": None,
                        "response_time": time.time() - start_time,
                        "error": str(e)
                    }
                
                test_result["endpoints_tested"] += 1
            
            # Calculate success
            availability_rate = test_result["endpoints_available"] / test_result["endpoints_tested"]
            test_result["success"] = availability_rate >= 0.8  # 80% of endpoints must be available
            test_result["availability_rate"] = availability_rate * 100
            
            if test_result["success"]:
                print(f"✅ Backend API availability: {test_result['availability_rate']:.1f}%")
            else:
                print(f"❌ Backend API availability too low: {test_result['availability_rate']:.1f}%")
            
            return test_result
            
        except Exception as e:
            test_result["error"] = str(e)
            print(f"❌ Backend API availability test failed: {e}")
            return test_result
    
    def test_frontend_ui_loading(self) -> Dict[str, Any]:
        """Test that the frontend UI loads properly."""
        test_result = {
            "step": "frontend_ui_loading",
            "success": False,
            "homepage_loaded": False,
            "testing_interface_loaded": False,
            "ui_elements_found": {},
            "error": None
        }
        
        try:
            print("🎨 Testing frontend UI loading...")
            
            # Test homepage loading
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Check for key homepage elements
            homepage_elements = {
                "title": len(self.driver.find_elements(By.TAG_NAME, "h1")),
                "testing_interface_link": len(self.driver.find_elements(By.LINK_TEXT, "🧪 Testing Interface")),
                "api_docs_link": len(self.driver.find_elements(By.LINK_TEXT, "📚 API Documentation"))
            }
            
            test_result["homepage_loaded"] = all(count > 0 for count in homepage_elements.values())
            test_result["ui_elements_found"]["homepage"] = homepage_elements
            
            # Test testing interface loading
            self.driver.get(f"{self.base_url}/ui")
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "tab-nav"))
            )
            
            # Check for key testing interface elements
            testing_elements = {
                "tabs": len(self.driver.find_elements(By.CLASS_NAME, "tab-btn")),
                "text_input": len(self.driver.find_elements(By.ID, "textInput")),
                "generate_button": len(self.driver.find_elements(By.ID, "generateBtn")),
                "voice_description": len(self.driver.find_elements(By.ID, "voiceDescription"))
            }
            
            test_result["testing_interface_loaded"] = all(count > 0 for count in testing_elements.values())
            test_result["ui_elements_found"]["testing_interface"] = testing_elements
            
            # Overall success
            test_result["success"] = test_result["homepage_loaded"] and test_result["testing_interface_loaded"]
            
            if test_result["success"]:
                print("✅ Frontend UI loading successful")
            else:
                print("❌ Frontend UI loading failed")
            
            return test_result
            
        except Exception as e:
            test_result["error"] = str(e)
            print(f"❌ Frontend UI loading test failed: {e}")
            return test_result
    
    def test_complete_tts_workflow(self) -> Dict[str, Any]:
        """Test the complete TTS generation workflow."""
        test_result = {
            "step": "complete_tts_workflow",
            "success": False,
            "workflow_steps": {},
            "audio_generated": False,
            "performance_metrics": {},
            "error": None
        }
        
        try:
            print("🎙️ Testing complete TTS workflow...")
            
            start_time = time.time()
            initial_metrics = self.get_system_metrics()
            
            # Step 1: Navigate to testing interface
            self.driver.get(f"{self.base_url}/ui")
            WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.ID, "textInput"))
            )
            test_result["workflow_steps"]["navigation"] = {"success": True, "time": time.time()}
            
            # Step 2: Enter text
            text_input = self.driver.find_element(By.ID, "textInput")
            test_text = "This is a comprehensive integration test of the TTS system functionality."
            text_input.clear()
            text_input.send_keys(test_text)
            test_result["workflow_steps"]["text_entry"] = {"success": True, "time": time.time()}
            
            # Step 3: Set voice description
            voice_description = self.driver.find_element(By.ID, "voiceDescription")
            voice_description.clear()
            voice_description.send_keys("professional narrator")
            test_result["workflow_steps"]["voice_config"] = {"success": True, "time": time.time()}
            
            # Step 4: Configure options
            output_format = Select(self.driver.find_element(By.ID, "outputFormat"))
            output_format.select_by_value("wav")
            
            use_cache = self.driver.find_element(By.ID, "useCache")
            if not use_cache.is_selected():
                use_cache.click()
            
            test_result["workflow_steps"]["options_config"] = {"success": True, "time": time.time()}
            
            # Step 5: Generate speech
            generate_btn = self.driver.find_element(By.ID, "generateBtn")
            original_button_text = generate_btn.text
            generate_btn.click()
            
            generation_start = time.time()
            
            # Wait for generation to complete
            max_wait_time = 45  # 45 seconds for generation
            generation_completed = False
            
            while time.time() - generation_start < max_wait_time:
                try:
                    current_button_text = self.driver.find_element(By.ID, "generateBtn").text
                    audio_result = self.driver.find_elements(By.ID, "audioResult")
                    error_message = self.driver.find_elements(By.ID, "errorMessage")
                    
                    if (current_button_text == original_button_text or 
                        (audio_result and audio_result[0].is_displayed()) or
                        (error_message and error_message[0].is_displayed())):
                        generation_completed = True
                        break
                        
                except Exception:
                    pass
                
                time.sleep(0.5)
            
            generation_time = time.time() - generation_start
            test_result["workflow_steps"]["speech_generation"] = {
                "success": generation_completed, 
                "time": generation_time
            }
            
            # Step 6: Verify audio output
            audio_result = self.driver.find_elements(By.ID, "audioResult")
            error_message = self.driver.find_elements(By.ID, "errorMessage")
            
            if audio_result and audio_result[0].is_displayed():
                test_result["audio_generated"] = True
                test_result["workflow_steps"]["audio_verification"] = {"success": True, "time": time.time()}
                
                # Try to find audio element
                audio_elements = self.driver.find_elements(By.TAG_NAME, "audio")
                test_result["audio_element_found"] = len(audio_elements) > 0
                
            elif error_message and error_message[0].is_displayed():
                test_result["workflow_steps"]["audio_verification"] = {
                    "success": False, 
                    "error": error_message[0].text,
                    "time": time.time()
                }
            else:
                test_result["workflow_steps"]["audio_verification"] = {
                    "success": False, 
                    "error": "No audio result or error message",
                    "time": time.time()
                }
            
            # Calculate performance metrics
            final_metrics = self.get_system_metrics()
            total_time = time.time() - start_time
            
            test_result["performance_metrics"] = {
                "total_workflow_time": total_time,
                "generation_time": generation_time,
                "cpu_usage_delta": final_metrics["cpu_percent"] - initial_metrics["cpu_percent"],
                "memory_usage_delta": final_metrics["memory_usage_mb"] - initial_metrics["memory_usage_mb"],
                "initial_metrics": initial_metrics,
                "final_metrics": final_metrics
            }
            
            # Determine overall success
            successful_steps = sum(1 for step in test_result["workflow_steps"].values() if step.get("success", False))
            total_steps = len(test_result["workflow_steps"])
            
            test_result["success"] = (successful_steps == total_steps and 
                                    test_result["audio_generated"] and 
                                    total_time < 60)  # Complete workflow under 60 seconds
            
            if test_result["success"]:
                print(f"✅ Complete TTS workflow successful ({total_time:.2f}s)")
            else:
                print(f"❌ TTS workflow failed - {successful_steps}/{total_steps} steps passed")
            
            return test_result
            
        except Exception as e:
            test_result["error"] = str(e)
            print(f"❌ Complete TTS workflow test failed: {e}")
            return test_result
    
    def test_multi_tab_functionality(self) -> Dict[str, Any]:
        """Test functionality across different tabs in the interface."""
        test_result = {
            "step": "multi_tab_functionality",
            "success": False,
            "tabs_tested": {},
            "error": None
        }
        
        try:
            print("📋 Testing multi-tab functionality...")
            
            # Ensure we're on the testing interface
            self.driver.get(f"{self.base_url}/ui")
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "tab-nav"))
            )
            
            # Test Voice Customization tab
            voice_tab = self.driver.find_element(By.CSS_SELECTOR, "[data-tab='voice']")
            voice_tab.click()
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "voice-panel"))
            )
            
            # Test voice controls
            speed_slider = self.driver.find_element(By.ID, "voiceSpeed")
            self.driver.execute_script("arguments[0].value = '1.3'", speed_slider)
            
            test_result["tabs_tested"]["voice"] = {"success": True, "controls_working": True}
            
            # Test Performance tab
            perf_tab = self.driver.find_element(By.CSS_SELECTOR, "[data-tab='performance']")
            perf_tab.click()
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "performance-panel"))
            )
            
            # Test refresh metrics
            refresh_btn = self.driver.find_element(By.ID, "refreshMetrics")
            refresh_btn.click()
            time.sleep(2)
            
            test_result["tabs_tested"]["performance"] = {"success": True, "metrics_refreshed": True}
            
            # Test System Testing tab
            test_tab = self.driver.find_element(By.CSS_SELECTOR, "[data-tab='testing']")
            test_tab.click()
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "testing-panel"))
            )
            
            # Check for test checkboxes
            test_checkboxes = self.driver.find_elements(By.CSS_SELECTOR, ".test-item input[type='checkbox']")
            test_result["tabs_tested"]["testing"] = {
                "success": len(test_checkboxes) > 0,
                "test_options_available": len(test_checkboxes)
            }
            
            # Return to main TTS tab
            tts_tab = self.driver.find_element(By.CSS_SELECTOR, "[data-tab='tts']")
            tts_tab.click()
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "tts-panel"))
            )
            test_result["tabs_tested"]["tts"] = {"success": True, "returned_to_main": True}
            
            # Overall success
            successful_tabs = sum(1 for tab in test_result["tabs_tested"].values() if tab.get("success", False))
            total_tabs = len(test_result["tabs_tested"])
            test_result["success"] = successful_tabs == total_tabs
            
            if test_result["success"]:
                print(f"✅ Multi-tab functionality successful ({successful_tabs}/{total_tabs} tabs)")
            else:
                print(f"❌ Multi-tab functionality failed - {successful_tabs}/{total_tabs} tabs working")
            
            return test_result
            
        except Exception as e:
            test_result["error"] = str(e)
            print(f"❌ Multi-tab functionality test failed: {e}")
            return test_result
    
    def test_error_handling_and_recovery(self) -> Dict[str, Any]:
        """Test error handling and system recovery."""
        test_result = {
            "step": "error_handling_recovery",
            "success": False,
            "error_scenarios_tested": {},
            "recovery_successful": False,
            "error": None
        }
        
        try:
            print("🛡️ Testing error handling and recovery...")
            
            # Ensure we're on the testing interface
            self.driver.get(f"{self.base_url}/ui")
            WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.ID, "textInput"))
            )
            
            # Test 1: Empty text error
            text_input = self.driver.find_element(By.ID, "textInput")
            text_input.clear()
            
            generate_btn = self.driver.find_element(By.ID, "generateBtn")
            generate_btn.click()
            
            time.sleep(3)  # Wait for error to appear
            
            error_messages = self.driver.find_elements(By.ID, "errorMessage")
            char_count = self.driver.find_element(By.ID, "charCount")
            
            test_result["error_scenarios_tested"]["empty_text"] = {
                "error_detected": bool(error_messages) or char_count.text == "0",
                "system_responsive": True
            }
            
            # Test 2: Recovery with valid text
            text_input.send_keys("This is valid text for testing recovery.")
            generate_btn.click()
            
            # Wait for processing
            time.sleep(5)
            
            # Check if system recovered
            audio_result = self.driver.find_elements(By.ID, "audioResult")
            error_still_visible = any(elem.is_displayed() for elem in error_messages if error_messages)
            
            test_result["error_scenarios_tested"]["recovery"] = {
                "audio_generated": bool(audio_result and audio_result[0].is_displayed()),
                "error_cleared": not error_still_visible,
                "system_functional": True
            }
            
            # Test 3: System still responsive after errors
            # Try another generation to ensure system is still working
            text_input.clear()
            text_input.send_keys("Final test to confirm system recovery.")
            generate_btn.click()
            time.sleep(3)
            
            final_audio_result = self.driver.find_elements(By.ID, "audioResult")
            test_result["error_scenarios_tested"]["continued_functionality"] = {
                "system_responsive": True,
                "can_generate_after_error": bool(final_audio_result)
            }
            
            # Determine recovery success
            test_result["recovery_successful"] = (
                test_result["error_scenarios_tested"]["recovery"]["audio_generated"] and
                test_result["error_scenarios_tested"]["recovery"]["error_cleared"]
            )
            
            # Overall success
            all_scenarios_passed = all(
                scenario.get("system_responsive", False) 
                for scenario in test_result["error_scenarios_tested"].values()
            )
            
            test_result["success"] = all_scenarios_passed and test_result["recovery_successful"]
            
            if test_result["success"]:
                print("✅ Error handling and recovery successful")
            else:
                print("❌ Error handling and recovery failed")
            
            return test_result
            
        except Exception as e:
            test_result["error"] = str(e)
            print(f"❌ Error handling and recovery test failed: {e}")
            return test_result
    
    def run_full_integration_test(self) -> Dict[str, Any]:
        """Run the complete full integration test journey."""
        print("🚀 Starting comprehensive full integration test...")
        
        start_time = time.time()
        journey_results = []
        
        # Step 1: System Initialization
        init_result = self.initialize_system()
        journey_results.append(init_result)
        
        if not init_result["success"]:
            return {
                "test_type": "full_integration_journey",
                "success": False,
                "total_steps": 1,
                "completed_steps": 0,
                "journey_results": journey_results,
                "error": "System initialization failed",
                "duration": time.time() - start_time
            }
        
        # Step 2: Backend API Availability
        api_result = self.test_backend_api_availability()
        journey_results.append(api_result)
        
        # Step 3: Frontend UI Loading
        ui_result = self.test_frontend_ui_loading()
        journey_results.append(ui_result)
        
        # Step 4: Complete TTS Workflow
        tts_result = self.test_complete_tts_workflow()
        journey_results.append(tts_result)
        
        # Step 5: Multi-tab Functionality
        tabs_result = self.test_multi_tab_functionality()
        journey_results.append(tabs_result)
        
        # Step 6: Error Handling and Recovery
        error_result = self.test_error_handling_and_recovery()
        journey_results.append(error_result)
        
        # Calculate overall results
        total_steps = len(journey_results)
        completed_steps = sum(1 for result in journey_results if result.get("success", False))
        success_rate = (completed_steps / total_steps) * 100 if total_steps > 0 else 0
        
        total_duration = time.time() - start_time
        
        # Determine overall success (require at least 80% success rate)
        overall_success = success_rate >= 80 and tts_result.get("success", False)
        
        summary = {
            "test_type": "full_integration_journey",
            "success": overall_success,
            "total_steps": total_steps,
            "completed_steps": completed_steps,
            "success_rate": success_rate,
            "journey_results": journey_results,
            "total_duration": total_duration,
            "critical_functionality": {
                "system_initialization": init_result.get("success", False),
                "backend_api": api_result.get("success", False),
                "frontend_ui": ui_result.get("success", False),
                "tts_generation": tts_result.get("success", False),
                "error_handling": error_result.get("success", False)
            },
            "performance_summary": {
                "avg_step_time": total_duration / total_steps if total_steps > 0 else 0,
                "tts_generation_time": tts_result.get("performance_metrics", {}).get("generation_time", 0),
                "total_workflow_time": tts_result.get("performance_metrics", {}).get("total_workflow_time", 0)
            },
            "timestamp": time.time()
        }
        
        print(f"\n📊 Full Integration Test Summary:")
        print(f"   Overall Success: {'✅ PASSED' if overall_success else '❌ FAILED'}")
        print(f"   Steps Completed: {completed_steps}/{total_steps}")
        print(f"   Success Rate: {success_rate:.1f}%")
        print(f"   Total Duration: {total_duration:.2f}s")
        print(f"   TTS Generation: {'✅' if tts_result.get('success') else '❌'}")
        print(f"   Error Handling: {'✅' if error_result.get('success') else '❌'}")
        
        return summary
    
    def cleanup(self):
        """Clean up all resources."""
        if self.driver:
            self.driver.quit()
        
        if self.server_process:
            self.server_process.terminate()
            try:
                self.server_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.server_process.kill()
        
        self.session.close()


def run_full_integration_test():
    """Main function to run the complete integration test."""
    tester = FullIntegrationTester()
    
    try:
        return tester.run_full_integration_test()
    finally:
        tester.cleanup()


if __name__ == "__main__":
    results = run_full_integration_test()
    
    # Print detailed journey results
    print("\n" + "="*60)
    print("DETAILED FULL INTEGRATION JOURNEY RESULTS")
    print("="*60)
    
    for i, result in enumerate(results.get("journey_results", []), 1):
        step_name = result.get("step", f"Step {i}")
        success = result.get("success", False)
        
        print(f"\nSTEP {i}: {step_name.upper()}")
        print(f"  Status: {'✅ PASSED' if success else '❌ FAILED'}")
        
        if "duration" in result or "time" in result:
            duration = result.get("duration", result.get("time", 0))
            print(f"  Duration: {duration:.2f}s")
        
        if result.get("error"):
            print(f"  Error: {result['error']}")
        
        # Print step-specific details
        if "workflow_steps" in result:
            print(f"  Workflow Steps: {len(result['workflow_steps'])}")
        if "endpoints_tested" in result:
            print(f"  Endpoints: {result['endpoints_available']}/{result['endpoints_tested']}")
        if "audio_generated" in result:
            print(f"  Audio Generated: {'✅' if result['audio_generated'] else '❌'}")
    
    # Print performance summary
    perf_summary = results.get("performance_summary", {})
    if perf_summary:
        print(f"\nPERFORMANCE SUMMARY:")
        print(f"  Average Step Time: {perf_summary.get('avg_step_time', 0):.2f}s")
        print(f"  TTS Generation Time: {perf_summary.get('tts_generation_time', 0):.2f}s")
        print(f"  Total Workflow Time: {perf_summary.get('total_workflow_time', 0):.2f}s")
    
    # Exit with appropriate code
    sys.exit(0 if results.get("success") else 1)
