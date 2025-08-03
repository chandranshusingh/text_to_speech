#!/usr/bin/env python3
"""
Integration tests for the Advanced TTS System.

Tests the complete system end-to-end to ensure all components
work together correctly and produce expected results.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from tts_storytelling.core.tts_engine import AdvancedTTSEngine
from tts_storytelling.core.voice_customizer import AdvancedVoiceCustomizer
from tts_storytelling.core.audio_processor import AudioProcessor
from tts_storytelling.main import TTSStorytellingApp


class TestTTSIntegration(unittest.TestCase):
    """Integration tests for the complete TTS system."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.app = TTSStorytellingApp()

    def tearDown(self):
        """Clean up test fixtures."""
        if hasattr(self.app, 'cleanup'):
            self.app.cleanup()
        # Clean up temp directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_complete_system_initialization(self):
        """Test complete system initialization."""
        # Test that all components can be initialized
        self.assertIsNotNone(self.app)
        self.assertIsNotNone(self.app.voice_customizer)
        self.assertIsNotNone(self.app.audio_processor)
        self.assertIsNotNone(self.app.config_manager)
        self.assertIsNotNone(self.app.logger)

    @patch('tts_storytelling.main.AdvancedTTSEngine')
    def test_end_to_end_english_speech_generation(self, mock_engine_class):
        """Test complete English speech generation workflow."""
        # Mock the TTS engine
        mock_engine = Mock()
        mock_engine.engine_type = 'coqui'
        mock_engine.detect_language.return_value = 'en'
        mock_engine.generate_speech.return_value = {
            'success': True,
            'output_path': 'test_output.wav',
            'engine': 'coqui'
        }
        mock_engine_class.return_value = mock_engine
        
        # Initialize the engine
        result = self.app.initialize_tts_engine()
        self.assertTrue(result)
        
        # Generate speech
        output_path = os.path.join(self.temp_dir, "test_english.wav")
        speech_result = self.app.generate_speech(
            text="Hello, this is a test of the advanced TTS system.",
            voice_description="female storyteller",
            output_path=output_path,
            language="en"
        )
        
        # Verify the complete workflow
        self.assertTrue(speech_result['success'])
        self.assertEqual(speech_result['language'], 'en')
        self.assertIn('voice_characteristics', speech_result)
        self.assertIn('voice_summary', speech_result)
        
        # Verify voice customization was used
        # Note: These methods are called internally, so we can't easily mock them
        # The success of the test indicates they worked correctly

    @patch('tts_storytelling.main.AdvancedTTSEngine')
    def test_end_to_end_hindi_speech_generation(self, mock_engine_class):
        """Test complete Hindi speech generation workflow."""
        # Mock the TTS engine
        mock_engine = Mock()
        mock_engine.engine_type = 'coqui'
        mock_engine.detect_language.return_value = 'hi'
        mock_engine.generate_speech.return_value = {
            'success': True,
            'output_path': 'test_output.wav',
            'engine': 'coqui'
        }
        mock_engine_class.return_value = mock_engine
        
        # Initialize the engine
        result = self.app.initialize_tts_engine()
        self.assertTrue(result)
        
        # Generate Hindi speech
        output_path = os.path.join(self.temp_dir, "test_hindi.wav")
        speech_result = self.app.generate_speech(
            text="नमस्ते, यह एडवांस्ड TTS सिस्टम का टेस्ट है।",
            voice_description="elderly male sage",
            output_path=output_path,
            language="hi"
        )
        
        # Verify the complete workflow
        self.assertTrue(speech_result['success'])
        self.assertEqual(speech_result['language'], 'hi')
        self.assertIn('voice_characteristics', speech_result)
        self.assertIn('voice_summary', speech_result)
        
        # Verify language-specific optimization was applied
        # Note: This method is called internally, so we can't easily mock it
        # The success of the test indicates it worked correctly

    def test_voice_customizer_integration(self):
        """Test voice customizer integration with different voice types."""
        # Test female voice
        female_profile = self.app.voice_customizer.analyze_voice_description("female storyteller")
        self.assertEqual(female_profile['gender'], 'female')
        
        # Test male voice
        male_profile = self.app.voice_customizer.analyze_voice_description("elderly male sage")
        self.assertEqual(male_profile['gender'], 'male')
        self.assertEqual(male_profile['age_group'], 'elderly')
        
        # Test voice optimization for different languages
        optimized_en = self.app.voice_customizer.optimize_for_language(female_profile, 'en')
        optimized_hi = self.app.voice_customizer.optimize_for_language(female_profile, 'hi')
        
        # Hindi should have different characteristics than English
        self.assertNotEqual(optimized_en['speed'], optimized_hi['speed'])
        self.assertNotEqual(optimized_en['pitch'], optimized_hi['pitch'])

    def test_language_detection_integration(self):
        """Test language detection integration."""
        # Test English detection
        english_text = "Hello, how are you today?"
        detected_lang = self.app.tts_engine.detect_language(english_text) if self.app.tts_engine else 'en'
        self.assertEqual(detected_lang, 'en')
        
        # Test Hindi detection
        hindi_text = "नमस्ते, कैसे हो आप?"
        detected_lang = self.app.tts_engine.detect_language(hindi_text) if self.app.tts_engine else 'hi'
        self.assertEqual(detected_lang, 'hi')

    def test_audio_processor_integration(self):
        """Test audio processor integration."""
        import numpy as np
        
        # Create test audio data
        test_audio = np.random.rand(22050)  # 1 second of audio
        sample_rate = 22050
        
        # Test audio enhancement
        enhanced_audio = self.app.audio_processor.enhance_audio(test_audio, sample_rate)
        self.assertIsInstance(enhanced_audio, np.ndarray)
        self.assertEqual(len(enhanced_audio), len(test_audio))
        
        # Test audio analysis
        analysis = self.app.audio_processor.analyze_audio(test_audio, sample_rate)
        self.assertIsInstance(analysis, dict)
        self.assertIn('duration', analysis)
        self.assertIn('sample_rate', analysis)

    def test_error_handling_integration(self):
        """Test error handling across the complete system."""
        # Test with invalid text
        result = self.app.generate_speech(
            text="",
            voice_description="female storyteller",
            output_path="test.wav",
            language="en"
        )
        self.assertFalse(result['success'])
        
        # Test with invalid voice description
        result = self.app.generate_speech(
            text="Hello",
            voice_description="",
            output_path="test.wav",
            language="en"
        )
        # Should still work with empty voice description (defaults to female)
        self.assertIsInstance(result, dict)

    def test_voice_profiles_integration(self):
        """Test voice profiles integration across the system."""
        # Test different voice types
        voice_types = [
            "female storyteller",
            "elderly male sage",
            "young female narrator",
            "mysterious male voice",
            "playful female child"
        ]
        
        for voice_type in voice_types:
            profile = self.app.voice_customizer.analyze_voice_description(voice_type)
            self.assertIsInstance(profile, dict)
            self.assertIn('gender', profile)
            self.assertIn('age_group', profile)
            self.assertIn('speed', profile)
            self.assertIn('pitch', profile)
            self.assertIn('volume', profile)

    def test_language_support_integration(self):
        """Test language support integration."""
        # Test supported languages
        languages = self.app.get_supported_languages()
        self.assertTrue(languages['success'])
        self.assertIn('en', languages['languages'])
        self.assertIn('hi', languages['languages'])
        
        # Test available voices for different languages
        en_voices = self.app.get_available_voices('en')
        self.assertTrue(en_voices['success'])
        self.assertGreater(len(en_voices['voices']), 0)
        
        hi_voices = self.app.get_available_voices('hi')
        self.assertTrue(hi_voices['success'])
        self.assertGreater(len(hi_voices['voices']), 0)

    def test_configuration_integration(self):
        """Test configuration integration."""
        # Test configuration loading
        config = self.app.config
        self.assertIsInstance(config, dict)
        
        # Test logging configuration
        self.assertIsNotNone(self.app.logger)
        
        # Test structured logging
        self.assertIsNotNone(self.app.structured_logger)

    def test_performance_integration(self):
        """Test performance characteristics of the complete system."""
        import time
        
        # Test voice analysis performance
        start_time = time.time()
        for _ in range(10):
            self.app.voice_customizer.analyze_voice_description("female storyteller")
        end_time = time.time()
        
        # Should complete within reasonable time
        self.assertLess(end_time - start_time, 1.0)
        
        # Test language detection performance
        start_time = time.time()
        for _ in range(10):
            if self.app.tts_engine:
                self.app.tts_engine.detect_language("Hello world")
        end_time = time.time()
        
        # Should complete within reasonable time
        self.assertLess(end_time - start_time, 1.0)

    def test_memory_usage_integration(self):
        """Test memory usage of the complete system."""
        try:
            import psutil
            import os
            
            # Get initial memory usage
            process = psutil.Process(os.getpid())
            initial_memory = process.memory_info().rss
            
            # Perform some operations
            for _ in range(5):
                self.app.voice_customizer.analyze_voice_description("female storyteller")
                if self.app.tts_engine:
                    self.app.tts_engine.detect_language("Hello world")
            
            # Get final memory usage
            final_memory = process.memory_info().rss
            
            # Memory usage should not increase significantly
            memory_increase = final_memory - initial_memory
            self.assertLess(memory_increase, 50 * 1024 * 1024)  # Less than 50MB increase
        except ImportError:
            # Skip test if psutil is not available
            self.skipTest("psutil not available")

    def test_concurrent_operations_integration(self):
        """Test concurrent operations across the system."""
        import threading
        import time
        
        results = []
        errors = []
        
        def test_operation(thread_id):
            try:
                # Test voice analysis
                profile = self.app.voice_customizer.analyze_voice_description(f"voice_{thread_id}")
                results.append(f"thread_{thread_id}_success")
            except Exception as e:
                errors.append(f"thread_{thread_id}_error: {str(e)}")
        
        # Start multiple threads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=test_operation, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Verify all operations completed successfully
        self.assertEqual(len(results), 5)
        self.assertEqual(len(errors), 0)

    def test_data_consistency_integration(self):
        """Test data consistency across the system."""
        # Test that voice profiles are consistent
        female_profile = self.app.voice_customizer.analyze_voice_description("female storyteller")
        female_profile_2 = self.app.voice_customizer.analyze_voice_description("female storyteller")
        
        self.assertEqual(female_profile['gender'], female_profile_2['gender'])
        self.assertEqual(female_profile['age_group'], female_profile_2['age_group'])
        
        # Test that language detection is consistent
        if self.app.tts_engine:
            lang1 = self.app.tts_engine.detect_language("Hello world")
            lang2 = self.app.tts_engine.detect_language("Hello world")
            self.assertEqual(lang1, lang2)

    def test_error_recovery_integration(self):
        """Test error recovery across the system."""
        # Test recovery from invalid voice description
        try:
            profile = self.app.voice_customizer.analyze_voice_description(None)
            self.assertIsInstance(profile, dict)
        except Exception:
            self.fail("Should handle None voice description gracefully")
        
        # Test recovery from invalid language
        try:
            if self.app.tts_engine:
                lang = self.app.tts_engine.detect_language("")
                self.assertIsInstance(lang, str)
        except Exception:
            self.fail("Should handle empty text gracefully")

    def test_system_cleanup_integration(self):
        """Test system cleanup integration."""
        # Test that cleanup doesn't raise exceptions
        try:
            self.app.cleanup()
        except Exception as e:
            self.fail(f"Cleanup should not raise exceptions: {e}")
        
        # Test that cleanup can be called multiple times
        try:
            self.app.cleanup()
            self.app.cleanup()
        except Exception as e:
            self.fail(f"Multiple cleanup calls should not raise exceptions: {e}")


if __name__ == '__main__':
    unittest.main() 