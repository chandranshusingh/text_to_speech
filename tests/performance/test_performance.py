#!/usr/bin/env python3
"""
Performance tests for TTS Storytelling Application.

Tests performance characteristics including response times, memory usage,
and concurrent request handling to ensure the system meets performance requirements.
"""

import unittest
import time
import threading
from pathlib import Path
import sys
import numpy as np
import tempfile
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from tts_storytelling.core.tts_engine import AdvancedTTSEngine
from tts_storytelling.core.audio_processor import AudioProcessor
from tts_storytelling.main import TTSStorytellingApp

# Try to import psutil for memory monitoring
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class TestPerformance(unittest.TestCase):
    """Performance test cases for TTS Storytelling Application."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.engine = AdvancedTTSEngine()
        self.processor = AudioProcessor()
        self.app = TTSStorytellingApp()

    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up temp directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
        # Cleanup engines
        if hasattr(self.engine, 'cleanup'):
            self.engine.cleanup()
        if hasattr(self.app, 'cleanup'):
            self.app.cleanup()

    def test_speech_generation_performance(self):
        """Test speech generation performance."""
        if not self.engine.has_any_engine():
            self.skipTest("No TTS engines available")
        
        test_text = "Performance test text for measuring speech generation speed"
        output_path = os.path.join(self.temp_dir, "performance_test.wav")
        
        start_time = time.time()
        result = self.engine.generate_speech(test_text, "female", output_path)
        end_time = time.time()
        
        # Should succeed
        self.assertTrue(result['success'])
        
        # Should complete within 5 seconds (Sprint requirement)
        execution_time = end_time - start_time
        self.assertLess(execution_time, 5.0, 
                       f"Speech generation took {execution_time:.2f}s, should be < 5.0s")

    @unittest.skipIf(not PSUTIL_AVAILABLE, "psutil not available")
    def test_memory_usage(self):
        """Test memory usage during speech generation."""
        if not self.engine.has_any_engine():
            self.skipTest("No TTS engines available")
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        test_text = "Memory usage test text for monitoring resource consumption"
        output_path = os.path.join(self.temp_dir, "memory_test.wav")
        
        result = self.engine.generate_speech(test_text, "female", output_path)
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Should succeed
        self.assertTrue(result['success'])
        
        # Should use less than 500MB (Sprint requirement)
        self.assertLess(memory_increase, 500, 
                       f"Memory increase: {memory_increase:.2f}MB, should be < 500MB")

    def test_audio_processing_performance(self):
        """Test audio processing performance."""
        # Create test audio data (1 second at 22kHz)
        audio_data = np.random.rand(22050).astype(np.float32)
        
        start_time = time.time()
        result = self.processor.analyze_audio(audio_data)
        end_time = time.time()
        
        # Should succeed
        self.assertTrue(result['success'])
        
        # Should complete within 2 seconds (Sprint requirement)
        execution_time = end_time - start_time
        self.assertLess(execution_time, 2.0, 
                       f"Audio processing took {execution_time:.2f}s, should be < 2.0s")

    def test_concurrent_requests(self):
        """Test handling of concurrent requests."""
        if not self.app.tts_engine or not self.app.tts_engine.has_any_engine():
            self.skipTest("No TTS engines available")
        
        results = []
        errors = []
        
        def generate_speech_thread(thread_id):
            """Generate speech in a separate thread."""
            try:
                output_path = os.path.join(self.temp_dir, f"concurrent_test_{thread_id}.wav")
                result = self.app.generate_speech(
                    f"Concurrent test {thread_id}", 
                    "female", 
                    output_path
                )
                results.append(result)
            except (ValueError, TypeError, OSError, RuntimeError) as e:
                errors.append(e)
        
        # Start multiple threads
        threads = []
        num_threads = 3  # Reduced from 5 to avoid overwhelming the system
        for i in range(num_threads):
            thread = threading.Thread(target=generate_speech_thread, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete with timeout
        for thread in threads:
            thread.join(timeout=30)  # 30 second timeout per thread
        
        # Check results
        self.assertEqual(len(errors), 0, f"Concurrent requests had errors: {errors}")
        self.assertEqual(len(results), num_threads, 
                        f"Expected {num_threads} results, got {len(results)}")
        
        # All requests should succeed
        for i, result in enumerate(results):
            self.assertTrue(result['success'], 
                           f"Concurrent request {i} failed: {result.get('error', 'Unknown error')}")

    def test_large_text_performance(self):
        """Test performance with large text input."""
        if not self.engine.has_any_engine():
            self.skipTest("No TTS engines available")
        
        # Create large text (about 1000 words)
        large_text = "Performance testing with large text input. " * 200
        output_path = os.path.join(self.temp_dir, "large_text_test.wav")
        
        start_time = time.time()
        result = self.engine.generate_speech(large_text, "female", output_path)
        end_time = time.time()
        
        # Should succeed
        self.assertTrue(result['success'])
        
        # Should complete within reasonable time (10 seconds for large text)
        execution_time = end_time - start_time
        self.assertLess(execution_time, 10.0, 
                       f"Large text processing took {execution_time:.2f}s, should be < 10.0s")

    def test_audio_enhancement_performance(self):
        """Test audio enhancement performance."""
        # Create test audio file first
        test_audio = np.random.rand(44100).astype(np.float32)  # 2 seconds at 22kHz
        test_file = os.path.join(self.temp_dir, "test_audio.wav")
        
        # Save test audio (simplified - just create a file)
        try:
            import soundfile as sf
            sf.write(test_file, test_audio, 22050)
        except ImportError:
            # Create a dummy file if soundfile is not available
            with open(test_file, 'wb') as f:
                f.write(b'dummy_audio_data')
        
        start_time = time.time()
        # Test the enhancement (will handle missing file gracefully)
        self.processor.enhance_audio_file(test_file)  # Result not used for performance test
        end_time = time.time()
        
        # Should complete within 3 seconds
        execution_time = end_time - start_time
        self.assertLess(execution_time, 3.0, 
                       f"Audio enhancement took {execution_time:.2f}s, should be < 3.0s")

    def test_language_detection_performance(self):
        """Test language detection performance."""
        test_texts = [
            "Hello world, this is a test.",
            "नमस्ते दुनिया, यह एक परीक्षा है।",
            "Hello नमस्ते mixed language test",
            "Performance testing with multiple languages",
            "বাংলা ভাষার পরীক্ষা",
            "தமிழ் மொழி சோதனை"
        ]
        
        start_time = time.time()
        
        for text in test_texts:
            detected_lang = self.engine.detect_language(text)
            self.assertIsNotNone(detected_lang)
            self.assertIn(detected_lang, ['en', 'hi', 'bn', 'ta', 'te', 'mr', 'gu', 'kn', 'ml', 'pa', 'ur'])
        
        end_time = time.time()
        
        # Language detection should be very fast
        execution_time = end_time - start_time
        self.assertLess(execution_time, 1.0, 
                       f"Language detection took {execution_time:.2f}s, should be < 1.0s")

    def test_voice_customization_performance(self):
        """Test voice customization performance."""
        voice_descriptions = [
            "female storyteller",
            "elderly male sage",
            "young female narrator",
            "mysterious male voice",
            "cheerful female speaker",
            "professional male announcer"
        ]
        
        start_time = time.time()
        
        for description in voice_descriptions:
            voice_chars = self.engine._analyze_voice_description(description)  # pylint: disable=protected-access
            self.assertIsInstance(voice_chars, dict)
            self.assertIn('gender', voice_chars)
            self.assertIn('age_group', voice_chars)
        
        end_time = time.time()
        
        # Voice analysis should be very fast
        execution_time = end_time - start_time
        self.assertLess(execution_time, 0.5, 
                       f"Voice customization took {execution_time:.2f}s, should be < 0.5s")

    def test_mixed_language_detection_performance(self):
        """Test performance of mixed language detection methods."""
        mixed_texts = [
            "Hello नमस्ते",
            "Good morning सुप्रभात",
            "Thank you धन्यवाद",
            "Welcome स्वागतम्",
            "Goodbye अलविदा"
        ]
        
        start_time = time.time()
        
        for text in mixed_texts:
            is_mixed = self.engine._is_mixed_language(text)  # pylint: disable=protected-access
            if is_mixed:
                primary_lang = self.engine._determine_primary_language(text)  # pylint: disable=protected-access
                self.assertIn(primary_lang, ['en', 'hi'])
        
        end_time = time.time()
        
        # Mixed language detection should be fast
        execution_time = end_time - start_time
        self.assertLess(execution_time, 0.1, 
                       f"Mixed language detection took {execution_time:.2f}s, should be < 0.1s")

    def test_system_initialization_performance(self):
        """Test system initialization performance."""
        start_time = time.time()
        
        # Create new instances to test initialization time
        test_app = TTSStorytellingApp()
        
        end_time = time.time()
        
        # System initialization should be fast
        execution_time = end_time - start_time
        self.assertLess(execution_time, 3.0, 
                       f"System initialization took {execution_time:.2f}s, should be < 3.0s")
        
        # Cleanup
        if hasattr(test_app, 'cleanup'):
            test_app.cleanup()

    def test_engine_availability_check_performance(self):
        """Test TTS engine availability checking performance."""
        start_time = time.time()
        
        # Test availability checking multiple times
        for _ in range(10):
            availability = self.engine.check_tts_availability()
            self.assertIsInstance(availability, dict)
            self.assertIn('coqui_tts', availability)
            self.assertIn('gtts', availability)
            self.assertIn('pyttsx3', availability)
        
        end_time = time.time()
        
        # Availability checking should be very fast
        execution_time = end_time - start_time
        self.assertLess(execution_time, 0.5, 
                       f"Engine availability checking took {execution_time:.2f}s, should be < 0.5s")


if __name__ == '__main__':
    # Run performance tests with verbose output
    unittest.main(verbosity=2)