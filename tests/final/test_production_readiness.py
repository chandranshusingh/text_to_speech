"""
Production Readiness Tests - Comprehensive validation for production deployment.

This module contains comprehensive tests to validate the system's readiness
for production deployment including memory management, stress testing,
and performance benchmarks.
"""

import unittest
import time
import threading
import numpy as np
from typing import List, Dict, Any
import tempfile
import os
from pathlib import Path

# Import the main application components
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from tts_storytelling.main import TTSStorytellingApp
from tts_storytelling.core.tts_engine import AdvancedTTSEngine
from tts_storytelling.core.audio_processor import AudioProcessor


class TestProductionReadiness(unittest.TestCase):
    """Test production readiness of the TTS system."""

    def setUp(self):
        """Set up test fixtures."""
        self.app = TTSStorytellingApp()
        self.app.initialize_tts_engine()
        self.engine = AdvancedTTSEngine()
        self.processor = AudioProcessor()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test fixtures."""
        try:
            self.app.cleanup_resources()
            # Clean up temporary files
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except Exception:
            pass  # Ignore cleanup errors in tests

    def test_core_functionality(self):
        """Test all core functionality works correctly."""
        # Test basic speech generation
        result = self.app.generate_speech(
            text="Hello, world!",
            voice_description="female",
            output_path=os.path.join(self.temp_dir, "test_basic.wav")
        )
        self.assertTrue(result['success'])
        
        # Test voice customization
        result = self.app.generate_speech(
            text="Hello from young narrator",
            voice_description="young female narrator",
            output_path=os.path.join(self.temp_dir, "test_young.wav")
        )
        self.assertTrue(result['success'])
        
        # Test audio processing
        audio_data = np.random.rand(22050)  # 1 second at 22kHz
        result = self.processor.analyze_audio(audio_data)
        self.assertTrue(result['success'])

    def test_memory_leaks(self):
        """Test for memory leaks."""
        try:
            import psutil
            import os as test_os
            
            process = psutil.Process(test_os.getpid())
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Generate multiple speech samples
            for i in range(10):
                result = self.app.generate_speech(
                    text=f"Memory test {i}",
                    voice_description="female",
                    output_path=os.path.join(self.temp_dir, f"memory_test_{i}.wav")
                )
                self.assertTrue(result['success'])
            
            # Clean up resources
            self.app.cleanup_resources()
            
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = final_memory - initial_memory
            
            # Memory increase should be minimal (less than 100MB)
            self.assertLess(memory_increase, 100, 
                          f"Memory increased by {memory_increase:.2f}MB")
        except ImportError:
            self.skipTest("psutil not available for memory testing")

    def test_stress_testing(self):
        """Test system under stress."""
        results = []
        errors = []
        
        def stress_test():
            try:
                for i in range(5):
                    result = self.app.generate_speech(
                        text=f"Stress test {i}",
                        voice_description="female",
                        output_path=os.path.join(self.temp_dir, f"stress_{threading.current_thread().ident}_{i}.wav")
                    )
                    results.append(result)
                    time.sleep(0.1)  # Small delay
            except Exception as e:
                errors.append(e)
        
        # Start multiple threads
        threads = []
        for i in range(3):
            thread = threading.Thread(target=stress_test)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Check results
        self.assertEqual(len(errors), 0, f"Errors occurred: {errors}")
        self.assertEqual(len(results), 15)  # 3 threads * 5 requests each
        
        for result in results:
            self.assertTrue(result['success'])

    def test_large_input_handling(self):
        """Test handling of large inputs."""
        # Test with very long text
        long_text = "Test " * 1000
        result = self.app.generate_speech(
            text=long_text,
            voice_description="female",
            output_path=os.path.join(self.temp_dir, "large_text.wav")
        )
        self.assertTrue(result['success'])
        
        # Test with large audio data
        large_audio = np.random.rand(220500)  # 10 seconds at 22kHz
        result = self.processor.analyze_audio(large_audio)
        self.assertTrue(result['success'])

    def test_error_recovery_under_load(self):
        """Test error recovery under load."""
        def error_test():
            try:
                # Mix valid and invalid requests
                for i in range(10):
                    if i % 3 == 0:
                        # Invalid request - empty text
                        result = self.app.generate_speech(
                            text="",
                            voice_description="female",
                            output_path=os.path.join(self.temp_dir, f"invalid_{i}.wav")
                        )
                        self.assertFalse(result['success'])
                    else:
                        # Valid request
                        result = self.app.generate_speech(
                            text=f"Valid test {i}",
                            voice_description="female",
                            output_path=os.path.join(self.temp_dir, f"valid_{i}.wav")
                        )
                        self.assertTrue(result['success'])
            except Exception as e:
                self.fail(f"Error recovery failed: {e}")
        
        # Run error test in multiple threads
        threads = []
        for i in range(2):
            thread = threading.Thread(target=error_test)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()

    def test_performance_benchmarks(self):
        """Test performance benchmarks."""
        # Test response time
        start_time = time.time()
        result = self.app.generate_speech(
            text="Performance benchmark test",
            voice_description="female",
            output_path=os.path.join(self.temp_dir, "benchmark.wav")
        )
        end_time = time.time()
        
        self.assertTrue(result['success'])
        self.assertLess(end_time - start_time, 5.0, 
                       "TTS generation should complete within 5 seconds")
        
        # Test memory usage
        if hasattr(self.app, 'get_memory_usage'):
            memory_usage = self.app.get_memory_usage()
            if 'total_rss_mb' in memory_usage:
                self.assertLess(memory_usage['total_rss_mb'], 500, 
                               "Should use less than 500MB of memory")

    def test_concurrent_operations(self):
        """Test concurrent operations stability."""
        results = {}
        
        def concurrent_operation(operation_id):
            try:
                # Test different operations concurrently
                if operation_id % 3 == 0:
                    # TTS generation
                    result = self.app.generate_speech(
                        text=f"Concurrent test {operation_id}",
                        voice_description="female",
                        output_path=os.path.join(self.temp_dir, f"concurrent_{operation_id}.wav")
                    )
                elif operation_id % 3 == 1:
                    # Audio analysis
                    audio_data = np.random.rand(11025)  # 0.5 seconds
                    result = self.processor.analyze_audio(audio_data)
                else:
                    # Memory usage check
                    if hasattr(self.app, 'get_memory_usage'):
                        result = {'success': True, 'data': self.app.get_memory_usage()}
                    else:
                        result = {'success': True, 'data': {}}
                
                results[operation_id] = result
            except Exception as e:
                results[operation_id] = {'success': False, 'error': str(e)}
        
        # Start multiple concurrent operations
        threads = []
        for i in range(9):  # 3 of each type
            thread = threading.Thread(target=concurrent_operation, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Verify all operations succeeded
        for op_id, result in results.items():
            self.assertTrue(result['success'], 
                          f"Operation {op_id} failed: {result.get('error', 'Unknown error')}")

    def test_resource_cleanup(self):
        """Test resource cleanup effectiveness."""
        # Get initial resource state
        if hasattr(self.app, 'get_memory_usage'):
            initial_memory = self.app.get_memory_usage()
        else:
            initial_memory = {}
        
        # Perform operations that consume resources
        for i in range(5):
            result = self.app.generate_speech(
                text=f"Cleanup test {i}",
                voice_description="female",
                output_path=os.path.join(self.temp_dir, f"cleanup_{i}.wav")
            )
            self.assertTrue(result['success'])
            
            # Analyze some audio
            audio_data = np.random.rand(11025)
            analysis_result = self.processor.analyze_audio(audio_data)
            self.assertTrue(analysis_result['success'])
        
        # Clean up resources
        self.app.cleanup_resources()
        
        # Check that cleanup was effective
        if hasattr(self.app, 'get_memory_usage'):
            final_memory = self.app.get_memory_usage()
            
            # Check cache items if available
            if 'tts_cache_items' in final_memory:
                self.assertEqual(final_memory['tts_cache_items'], 0, 
                               "TTS cache should be cleared")
            if 'audio_cache_items' in final_memory:
                self.assertEqual(final_memory['audio_cache_items'], 0, 
                               "Audio cache should be cleared")

    def test_edge_case_handling(self):
        """Test handling of edge cases."""
        test_cases = [
            # Empty text
            {"text": "", "should_succeed": False},
            # Very short text
            {"text": "Hi", "should_succeed": True},
            # Text with special characters
            {"text": "Hello! @#$%^&*()", "should_succeed": True},
            # Mixed language text
            {"text": "Hello नमस्ते", "should_succeed": True},
            # Very long single word
            {"text": "A" * 1000, "should_succeed": True},
        ]
        
        for i, test_case in enumerate(test_cases):
            with self.subTest(case=i):
                result = self.app.generate_speech(
                    text=test_case["text"],
                    voice_description="female",
                    output_path=os.path.join(self.temp_dir, f"edge_case_{i}.wav")
                )
                
                if test_case["should_succeed"]:
                    self.assertTrue(result['success'], 
                                  f"Case {i} should succeed: {test_case['text'][:50]}")
                else:
                    self.assertFalse(result['success'], 
                                   f"Case {i} should fail: {test_case['text'][:50]}")

    def test_system_stability_over_time(self):
        """Test system stability over extended operation."""
        # Run continuous operations for a period
        start_time = time.time()
        operation_count = 0
        max_duration = 30  # 30 seconds
        
        while time.time() - start_time < max_duration:
            result = self.app.generate_speech(
                text=f"Stability test {operation_count}",
                voice_description="female",
                output_path=os.path.join(self.temp_dir, f"stability_{operation_count}.wav")
            )
            self.assertTrue(result['success'], 
                          f"Operation {operation_count} failed")
            operation_count += 1
            time.sleep(0.5)  # Brief pause between operations
        
        # Verify we completed a reasonable number of operations
        self.assertGreater(operation_count, 10, 
                          "Should complete multiple operations during stability test")


if __name__ == '__main__':
    unittest.main()