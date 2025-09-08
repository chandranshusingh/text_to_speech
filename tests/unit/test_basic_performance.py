"""
Simple Performance Tests

Basic performance checks for TTS application without over-engineering.
Tests that generation completes within reasonable time limits.
"""

import pytest
import time
import statistics

from src.tts_storytelling.main import TTSStorytellingApp


class TestBasicPerformance:
    """Simple performance tests focused on basic requirements."""
    
    @pytest.fixture
    def tts_app(self):
        """Provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_basic_generation_timing(self, tts_app):
        """Test that basic generation completes within reasonable time."""
        text = "This is a basic performance test."
        
        start_time = time.time()
        result = tts_app.generate_speech(text=text)
        end_time = time.time()
        
        duration = end_time - start_time
        
        # Should complete within 60 seconds (generous for any environment)
        assert duration < 60.0, f"Generation took too long: {duration:.2f}s"
        
        # Should return structured result
        assert isinstance(result, dict)
        assert "success" in result
        
        if result.get("success"):
            assert "processing_time" in result
            processing_time = result["processing_time"]
            assert isinstance(processing_time, (int, float))
            assert processing_time > 0
    
    def test_text_length_performance(self, tts_app):
        """Test performance with different text lengths using realistic text."""
        test_cases = [
            ("Short", "Hello world"),
            ("Medium", "This is a medium length text for performance testing."),
            ("Long", "This is a comprehensive performance test with natural language patterns. "
                     "The text includes multiple sentences with proper punctuation and spacing. "
                     "It tests how the TTS system handles longer passages while maintaining good "
                     "performance characteristics. Each sentence flows naturally into the next, "
                     "creating realistic speech synthesis conditions that users would actually "
                     "encounter in real-world applications.")  # ~500 characters of natural text
        ]
        
        times = []
        
        for name, text in test_cases:
            start_time = time.time()
            result = tts_app.generate_speech(text=text)
            end_time = time.time()
            
            duration = end_time - start_time
            times.append(duration)
            
            # Each should complete within reasonable time
            assert duration < 60.0, f"{name} text took too long: {duration:.2f}s"
            assert isinstance(result, dict)
            print(f"Performance - {name}: {duration:.2f}s")
        
        # Overall performance should be reasonable
        avg_time = statistics.mean(times)
        max_time = max(times)
        
        assert avg_time < 30.0, f"Average time too high: {avg_time:.2f}s"
        assert max_time < 60.0, f"Max time too high: {max_time:.2f}s"
    
    def test_repeated_generation_performance(self, tts_app):
        """Test performance of repeated generations."""
        text = "Repeated generation test"
        times = []
        
        # Test 5 repeated generations
        for i in range(5):
            start_time = time.time()
            result = tts_app.generate_speech(text=f"{text} {i}")
            end_time = time.time()
            
            duration = end_time - start_time
            times.append(duration)
            
            # Each should complete within reasonable time
            assert duration < 60.0, f"Generation {i} took too long: {duration:.2f}s"
            assert isinstance(result, dict)
        
        # Performance shouldn't degrade significantly over time
        avg_time = statistics.mean(times)
        first_time = times[0]
        last_time = times[-1]
        
        # Last generation shouldn't be more than 2x slower than first
        # (allows for some degradation but not major memory leaks)
        assert last_time < first_time * 2.0, (
            f"Performance degradation detected: "
            f"first={first_time:.2f}s, last={last_time:.2f}s"
        )
        
        print(f"Repeated performance - Avg: {avg_time:.2f}s, Range: {min(times):.2f}-{max(times):.2f}s")
    
    @pytest.mark.skip(reason="Only run for specific performance testing")
    def test_stress_basic(self, tts_app):
        """Basic stress test - only run when specifically requested."""
        # Simple stress test with 20 generations
        text = "Stress test generation"
        failures = 0
        
        for i in range(20):
            try:
                result = tts_app.generate_speech(text=f"{text} {i}")
                
                if not isinstance(result, dict) or not result.get("success", False):
                    failures += 1
                    
            except (RuntimeError, ValueError, OSError, TypeError) as e:
                failures += 1
                print(f"Stress test failure {i}: {e}")
        
        # Should have reasonable success rate even under stress
        success_rate = (20 - failures) / 20 * 100
        assert success_rate >= 50.0, f"Success rate too low under stress: {success_rate:.1f}%"
        
        print(f"Stress test - Success rate: {success_rate:.1f}%")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
