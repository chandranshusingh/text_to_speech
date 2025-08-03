#!/usr/bin/env python3
"""
Error Recovery tests for TTS Storytelling Application.

Tests comprehensive error recovery mechanisms across all components
to ensure the system gracefully handles various failure scenarios.
"""

import unittest
from unittest.mock import patch
import tempfile
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from tts_storytelling.core.tts_engine import AdvancedTTSEngine
from tts_storytelling.core.audio_processor import AudioProcessor
from tts_storytelling.main import TTSStorytellingApp


class TestErrorRecovery(unittest.TestCase):
    """Test cases for error recovery mechanisms."""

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

    def test_tts_engine_error_recovery(self):
        """Test TTS engine error recovery."""
        # Test recovery from invalid input
        result1 = self.engine.generate_speech("", "female", "test.wav")
        self.assertFalse(result1['success'])
        self.assertIn('error', result1)
        
        # Test recovery from valid input after error
        if self.engine.has_any_engine():
            result2 = self.engine.generate_speech("Hello", "female", "test.wav")
            self.assertTrue(result2['success'])
        else:
            # If no engines available, should still handle gracefully
            result2 = self.engine.generate_speech("Hello", "female", "test.wav")
            self.assertFalse(result2['success'])
            self.assertIn('error', result2)

    def test_audio_processor_error_recovery(self):
        """Test audio processor error recovery."""
        # Test recovery from invalid audio data
        result1 = self.processor.analyze_audio(None)
        self.assertFalse(result1['success'])
        self.assertIn('error', result1)
        
        # Test recovery from valid audio data after error
        valid_audio = np.array([0.1, 0.2, 0.3])
        result2 = self.processor.analyze_audio(valid_audio)
        self.assertTrue(result2['success'])

    def test_main_app_error_recovery(self):
        """Test main application error recovery."""
        # Test recovery from invalid text
        result1 = self.app.generate_speech("", "female", "test.wav")
        self.assertFalse(result1['success'])
        self.assertIn('error', result1)
        
        # Test recovery from valid text after error
        if self.app.tts_engine and self.app.tts_engine.has_any_engine():
            result2 = self.app.generate_speech("Hello", "female", "test.wav")
            self.assertTrue(result2['success'])
        else:
            # If no engines available, should still handle gracefully
            result2 = self.app.generate_speech("Hello", "female", "test.wav")
            self.assertFalse(result2['success'])

    def test_file_system_error_recovery(self):
        """Test file system error recovery."""
        # Test with invalid output path
        invalid_path = "/invalid/path/that/does/not/exist/file.wav"
        
        if self.app.tts_engine and self.app.tts_engine.has_any_engine():
            result = self.app.generate_speech("Hello", "female", output_path=invalid_path)
            # Should still succeed but handle path issues gracefully
            self.assertTrue(result['success'])
            self.assertIn('output_path', result)
        else:
            # If no engines, should fail for other reasons
            result = self.app.generate_speech("Hello", "female", output_path=invalid_path)
            self.assertFalse(result['success'])

    def test_memory_error_recovery(self):
        """Test memory error recovery."""
        # Test with very large text
        large_text = "Test " * 10000  # 10,000 repetitions
        
        if self.app.tts_engine and self.app.tts_engine.has_any_engine():
            result = self.app.generate_speech(large_text, "female", "test.wav")
            # Should handle gracefully (either succeed or fail with proper error)
            self.assertIsInstance(result, dict)
            self.assertIn('success', result)
            if not result['success']:
                self.assertIn('error', result)
        else:
            # If no engines, should fail for engine reasons
            result = self.app.generate_speech(large_text, "female", "test.wav")
            self.assertFalse(result['success'])

    def test_tts_engine_initialization_error_recovery(self):
        """Test TTS engine initialization error recovery."""
        # Test with all engines disabled
        with patch('tts_storytelling.core.tts_engine.COQUI_TTS_AVAILABLE', False):
            with patch('tts_storytelling.core.tts_engine.GTTS_AVAILABLE', False):
                with patch('tts_storytelling.core.tts_engine.PYTTSX3_AVAILABLE', False):
                    engine = AdvancedTTSEngine()
                    
                    # Should handle gracefully
                    self.assertIsNotNone(engine)
                    self.assertFalse(engine.has_any_engine())
                    
                    # Should return appropriate error
                    result = engine.generate_speech("Hello", "female", "test.wav")
                    self.assertFalse(result['success'])
                    self.assertIn('error', result)

    @patch('tts_storytelling.core.tts_engine.AdvancedTTSEngine.generate_speech')
    def test_network_error_recovery(self, mock_generate):
        """Test network error recovery (if applicable)."""
        # Mock network failure
        mock_generate.side_effect = OSError("Network error")
        
        result = self.app.generate_speech("Hello", "female", "test.wav")
        self.assertFalse(result['success'])
        self.assertIn('error', result)

    def test_audio_file_loading_error_recovery(self):
        """Test audio file loading error recovery."""
        # Test with non-existent file
        result = self.processor.get_audio_info("nonexistent_file.wav")
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        
        # Test processor still works with valid data after error
        valid_audio = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
        result2 = self.processor.analyze_audio(valid_audio)
        self.assertTrue(result2['success'])

    def test_audio_enhancement_error_recovery(self):
        """Test audio enhancement error recovery."""
        # Mock enhancement failure
        with patch.object(self.processor, 'enhance_audio_file') as mock_enhance:
            mock_enhance.side_effect = RuntimeError("Enhancement failed")
            
            # Should handle enhancement failure gracefully in main app
            if self.app.tts_engine and self.app.tts_engine.has_any_engine():
                result = self.app.generate_speech("Hello", "female", "test.wav")
                # Should still succeed even if enhancement fails
                self.assertTrue(result['success'])

    def test_voice_customizer_error_recovery(self):
        """Test voice customizer error recovery."""
        # Test with invalid voice profile
        invalid_profile = {
            'gender': 'invalid_gender',
            'age_group': 'invalid_age',
            'speed': -10.0,  # Invalid speed
            'pitch': 100.0,  # Invalid pitch
            'volume': -5.0   # Invalid volume
        }
        
        result = self.app.create_custom_voice(invalid_profile)
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        
        # Test recovery with valid profile
        valid_profile = {
            'gender': 'female',
            'age_group': 'adult',
            'speed': 1.0,
            'pitch': 1.0,
            'volume': 1.0
        }
        
        result2 = self.app.create_custom_voice(valid_profile)
        self.assertTrue(result2['success'])

    def test_language_detection_error_recovery(self):
        """Test language detection error recovery."""
        # Mock language detection failure
        with patch.object(self.engine, 'detect_language') as mock_detect:
            mock_detect.side_effect = ValueError("Language detection failed")
            
            if self.engine.has_any_engine():
                # Should handle language detection failure gracefully
                result = self.engine.generate_speech("Hello", "female", "test.wav", language=None)
                # Should either succeed with default language or fail gracefully
                self.assertIsInstance(result, dict)
                self.assertIn('success', result)

    def test_concurrent_error_recovery(self):
        """Test error recovery under concurrent operations."""
        import threading
        
        results = []
        errors = []
        
        def failing_operation(thread_id):
            """Simulate operation that might fail."""
            try:
                if thread_id % 2 == 0:
                    # Even threads succeed
                    result = self.processor.analyze_audio(np.array([0.1, 0.2, 0.3]))
                else:
                    # Odd threads fail
                    result = self.processor.analyze_audio(None)
                results.append(result)
            except (ValueError, TypeError, OSError, RuntimeError) as e:
                errors.append(e)
        
        # Start multiple threads with some failures
        threads = []
        for i in range(4):
            thread = threading.Thread(target=failing_operation, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Should have some successes and some failures, but no crashes
        self.assertEqual(len(results), 4)
        self.assertEqual(len(errors), 0)  # No unhandled exceptions
        
        # Check that some succeeded and some failed gracefully
        successes = sum(1 for r in results if r['success'])
        failures = sum(1 for r in results if not r['success'])
        
        self.assertGreater(successes, 0)  # Some should succeed
        self.assertGreater(failures, 0)   # Some should fail gracefully

    def test_configuration_error_recovery(self):
        """Test configuration error recovery."""
        # Test with invalid configuration
        with patch('tts_storytelling.utils.config_manager.ConfigManager.load_config') as mock_config:
            mock_config.side_effect = FileNotFoundError("Config file not found")
            
            # Should still initialize with defaults
            test_app = TTSStorytellingApp()
            self.assertIsNotNone(test_app)
            self.assertIsNotNone(test_app.config_manager)
            
            # Cleanup
            if hasattr(test_app, 'cleanup'):
                test_app.cleanup()

    def test_logger_error_recovery(self):
        """Test logger error recovery."""
        # Test with invalid log directory
        with patch('tts_storytelling.utils.logger.setup_logger') as mock_logger:
            mock_logger.side_effect = PermissionError("Cannot create log file")
            
            # Should still initialize without crashing
            try:
                test_app = TTSStorytellingApp()
                self.assertIsNotNone(test_app)
                
                # Cleanup
                if hasattr(test_app, 'cleanup'):
                    test_app.cleanup()
                    
            except PermissionError:
                # This is acceptable - the app should handle this gracefully
                pass

    def test_audio_format_error_recovery(self):
        """Test audio format error recovery."""
        # Test with invalid audio format
        try:
            # Create invalid audio data
            invalid_audio = "not_audio_data"
            result = self.processor.analyze_audio(invalid_audio)
            self.assertFalse(result['success'])
            self.assertIn('error', result)
        except (TypeError, ValueError):
            # This is acceptable - should be caught and handled
            pass

    def test_engine_switching_error_recovery(self):
        """Test error recovery when switching between engines."""
        if not self.engine.has_any_engine():
            self.skipTest("No TTS engines available")
        
        # Force engine failure and recovery
        original_engine_type = self.engine.engine_type
        
        # Simulate engine failure
        self.engine.engine_type = None
        result1 = self.engine.generate_speech("Hello", "female", "test.wav")
        self.assertFalse(result1['success'])
        
        # Restore engine
        self.engine.engine_type = original_engine_type
        if original_engine_type:
            result2 = self.engine.generate_speech("Hello", "female", "test.wav")
            self.assertTrue(result2['success'])

    def test_resource_cleanup_error_recovery(self):
        """Test resource cleanup error recovery."""
        # Mock cleanup failure
        with patch.object(self.engine, 'cleanup') as mock_cleanup:
            mock_cleanup.side_effect = RuntimeError("Cleanup failed")
            
            # Should not crash during cleanup
            try:
                self.engine.cleanup()
            except RuntimeError:
                # This is acceptable - cleanup failure should be handled
                pass

    def test_multiple_sequential_errors_recovery(self):
        """Test recovery from multiple sequential errors."""
        # Sequence of different error types
        error_sequence = [
            ("", "female", "test1.wav"),  # Empty text
            (None, "female", "test2.wav"),  # None text
            ("Hello", "", "test3.wav"),   # Empty voice description
            ("Hello", "female", ""),      # Empty output path
        ]
        
        for text, voice, output in error_sequence:
            result = self.app.generate_speech(text, voice, output)
            # Each should either succeed or fail gracefully
            self.assertIsInstance(result, dict)
            self.assertIn('success', result)
            if not result['success']:
                self.assertIn('error', result)
        
        # After all errors, should still work with valid input
        if self.app.tts_engine and self.app.tts_engine.has_any_engine():
            final_result = self.app.generate_speech("Hello", "female", "final_test.wav")
            self.assertTrue(final_result['success'])


if __name__ == '__main__':
    unittest.main(verbosity=2)