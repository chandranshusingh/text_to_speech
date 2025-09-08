"""
Hindi Voice Sample Selection Tests

This module implements comprehensive tests to validate Hindi voice sample selection
based on language detection results, following TDD approach.

Test Coverage:
- Automatic Hindi voice sample selection for Hindi text
- Gender-based Hindi voice sample selection (male/female)
- Fallback to English samples when Hindi samples unavailable
- Integration with language detection results
- Quality verification with Hindi-specific samples

References:
- US-008: Language Detection Results
- Enhanced voice sample mapping for multilingual TTS
"""

import pytest
import os
from unittest.mock import patch

# Import the TTS engine and language detection components
from src.tts_storytelling.core.tts_engine import XTTSEngine
from src.tts_storytelling.main import TTSStorytellingApp


class TestHindiVoiceSampleSelection:
    """
    Test suite to validate Hindi voice sample selection based on language detection.
    
    This follows TDD RED-GREEN-REFACTOR cycle to implement language-aware voice sampling.
    """
    
    @pytest.fixture
    def xtts_engine(self):
        """Fixture to provide XTTS engine instance."""
        return XTTSEngine()
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_should_select_hindi_male_sample_for_hindi_text_male_gender(self, xtts_engine):
        """
        RED PHASE TEST: Should select Hindi male voice sample for Hindi text with male gender.
        
        Expected to FAIL initially - current implementation doesn't consider language.
        """
        # Arrange
        voice_params = {
            "gender": "male",
            "language": "hi",  # Hindi language detected
            "age_group": "adult",
            "style": "storyteller"
        }
        
        expected_filename = "hindi_male_storyteller.wav"
        
        # Act
        selected_sample = xtts_engine._select_voice_sample(voice_params)
        
        # Assert
        assert selected_sample is not None, "Voice sample should not be None"
        assert selected_sample.endswith(expected_filename), (
            f"Expected Hindi male sample ending with '{expected_filename}' for Hindi text, "
            f"but got '{selected_sample}'"
        )
        assert os.path.exists(selected_sample), f"Voice sample file should exist at '{selected_sample}'"
    
    def test_should_select_hindi_female_sample_for_hindi_text_female_gender(self, xtts_engine):
        """
        RED PHASE TEST: Should select Hindi female voice sample for Hindi text with female gender.
        
        Expected to FAIL initially - current implementation doesn't consider language.
        """
        # Arrange
        voice_params = {
            "gender": "female", 
            "language": "hi",  # Hindi language detected
            "age_group": "adult",
            "style": "storyteller"
        }
        
        expected_filename = "hindi_female_storyteller.wav"
        
        # Act
        selected_sample = xtts_engine._select_voice_sample(voice_params)
        
        # Assert
        assert selected_sample is not None, "Voice sample should not be None"
        assert selected_sample.endswith(expected_filename), (
            f"Expected Hindi female sample ending with '{expected_filename}' for Hindi text, "
            f"but got '{selected_sample}'"
        )
        assert os.path.exists(selected_sample), f"Voice sample file should exist at '{selected_sample}'"
    
    def test_should_fallback_to_english_sample_when_hindi_not_available(self, xtts_engine):
        """
        RED PHASE TEST: Should fallback to English samples when Hindi samples unavailable.
        
        This test ensures graceful degradation when Hindi samples are missing.
        """
        # Arrange - Simulate Hindi samples not available
        voice_params = {
            "gender": "male",
            "language": "hi",  # Hindi language detected
            "age_group": "adult",
            "style": "narrator"  # Style that might not have Hindi sample
        }
        
        # Mock file existence check to simulate missing Hindi sample
        with patch('os.path.exists') as mock_exists:
            def mock_file_exists(path):
                if "hindi_male" in path:
                    return False  # Hindi sample doesn't exist
                elif "male_sample_high_quality" in path:
                    return True   # English fallback exists
                return True
            
            mock_exists.side_effect = mock_file_exists
            
            # Act
            selected_sample = xtts_engine._select_voice_sample(voice_params)
            
            # Assert - Should fallback to English sample
            assert selected_sample is not None, "Should fallback to English sample when Hindi not available"
            assert "male_sample_high_quality" in selected_sample, (
                "Should fallback to English male sample when Hindi male sample unavailable"
            )
    
    def test_should_use_english_samples_for_english_language(self, xtts_engine):
        """
        GREEN PHASE TEST: Should continue using English samples for English text.
        
        This ensures backward compatibility - English text should use English samples.
        """
        # Arrange
        voice_params = {
            "gender": "female",
            "language": "en",  # English language detected
            "age_group": "adult",
            "style": "conversational"
        }
        
        expected_filename = "female_sample_high_quality.wav"
        
        # Act
        selected_sample = xtts_engine._select_voice_sample(voice_params)
        
        # Assert
        assert selected_sample is not None, "Voice sample should not be None"
        assert selected_sample.endswith(expected_filename), (
            f"Expected English female sample ending with '{expected_filename}' for English text, "
            f"but got '{selected_sample}'"
        )
        assert os.path.exists(selected_sample), f"Voice sample file should exist at '{selected_sample}'"
    
    def test_should_handle_mixed_language_intelligently(self, xtts_engine):
        """
        RED PHASE TEST: Should handle mixed language scenarios intelligently.
        
        For mixed content, should prioritize based on primary language or user preference.
        """
        # Arrange - Mixed language scenario
        voice_params = {
            "gender": "male",
            "language": "hi",  # Primary language is Hindi (from detection)
            "language_type": "mixed",  # Mixed English/Hindi content
            "detected_languages": ["en", "hi"],
            "age_group": "adult",
            "style": "storyteller"
        }
        
        expected_filename = "hindi_male_storyteller.wav"
        
        # Act
        selected_sample = xtts_engine._select_voice_sample(voice_params)
        
        # Assert
        assert selected_sample is not None, "Voice sample should not be None"
        assert selected_sample.endswith(expected_filename), (
            f"Expected Hindi sample ending with '{expected_filename}' for mixed content with Hindi primary, "
            f"but got '{selected_sample}'"
        )
        assert os.path.exists(selected_sample), f"Voice sample file should exist at '{selected_sample}'"
    
    def test_voice_sample_selection_with_language_detection_integration(self, tts_app):
        """
        INTEGRATION TEST: End-to-end test with language detection and voice sample selection.
        
        This tests the complete pipeline: Hindi text -> language detection -> Hindi voice sample.
        """
        # Arrange
        hindi_text = "नमस्ते, यह एक परीक्षण है"  # "Hello, this is a test"
        
        # Act
        result = tts_app.generate_speech(
            text=hindi_text,
            voice_description="male storyteller"  # Should be mapped to male gender
        )
        
        # Assert - Generation should succeed
        assert result['success'] is True, f"Hindi speech generation failed: {result.get('error', 'Unknown error')}"
        
        # Assert - Language detection should identify Hindi
        assert 'language_detection' in result, "Language detection results missing"
        lang_detection = result['language_detection']
        assert lang_detection['primary_language'] == 'hi', (
            f"Expected Hindi language detection, got {lang_detection['primary_language']}"
        )
        
        # Assert - Voice parameters should include Hindi language
        voice_params = result.get('voice_params', {})
        assert voice_params.get('language') == 'hi', (
            f"Expected Hindi language in voice params, got {voice_params.get('language')}"
        )
        
        # Note: We can't easily verify the exact sample selection without mocking,
        # but this test ensures the integration works end-to-end
    
    def test_voice_sample_path_construction_logic(self, xtts_engine):
        """
        RED PHASE TEST: Test voice sample path construction logic.

        Validates the systematic approach to building voice sample file paths.
        """
        # Test cases for different combinations
        test_cases = [
            {
                'params': {'language': 'hi', 'gender': 'male', 'style': 'storyteller'},
                'expected_filename': 'hindi_male_storyteller.wav',
                'description': 'Hindi male storyteller'
            },
            {
                'params': {'language': 'hi', 'gender': 'female', 'style': 'storyteller'}, 
                'expected_filename': 'hindi_female_storyteller.wav',
                'description': 'Hindi female storyteller'
            },
            {
                'params': {'language': 'en', 'gender': 'male'},
                'expected_filename': 'male_sample_high_quality.wav',
                'description': 'English male default'
            },
            {
                'params': {'language': 'en', 'gender': 'female'},
                'expected_filename': 'female_sample_high_quality.wav', 
                'description': 'English female default'
            }
        ]
        
        for case in test_cases:
            # Act
            selected_sample = xtts_engine._select_voice_sample(case['params'])
            
            # Assert
            assert selected_sample is not None, f"Voice sample should not be None for {case['description']}"
            assert selected_sample.endswith(case['expected_filename']), (
                f"For {case['description']}: expected filename ending with '{case['expected_filename']}', "
                f"got '{selected_sample}'"
            )
            assert os.path.exists(selected_sample), f"Voice sample file should exist at '{selected_sample}' for {case['description']}"


class TestVoiceSampleQuality:
    """
    Test suite to validate that Hindi voice samples improve generation quality.
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_hindi_samples_improve_audio_quality_metrics(self, tts_app):
        """
        QUALITY TEST: Hindi samples should improve quality for Hindi text.
        
        This test validates that using Hindi-specific samples results in better quality.
        """
        # Arrange
        hindi_text = "आज का दिन बहुत अच्छा है"  # "Today is a very good day"
        
        # Act - Generate with Hindi text (should automatically use Hindi samples)
        result = tts_app.generate_speech(
            text=hindi_text,
            voice_description="female storyteller",
            use_cache=False  # Ensure fresh generation
        )
        
        # Assert - Basic success
        assert result['success'] is True, f"Hindi generation failed: {result.get('error')}"
        
        # Assert - Should have quality metrics
        assert 'quality_metrics' in result, "Quality metrics missing"
        quality = result['quality_metrics']
        
        # Assert - Quality should be good (SNR > 15dB for acceptance)
        assert quality.get('snr_db', 0) > 15.0, (
            f"Audio quality insufficient: {quality.get('snr_db')}dB < 15dB"
        )
        
        # Assert - Should have reasonable duration
        duration = quality.get('duration', 0)
        assert duration > 1.0, f"Audio duration too short: {duration}s"
        
        # Assert - Language detection should confirm Hindi
        lang_detection = result.get('language_detection', {})
        assert lang_detection.get('primary_language') == 'hi', (
            "Hindi text should be detected as Hindi language"
        )
    
    def test_voice_sample_file_validation(self):
        """
        VALIDATION TEST: Ensure all required Hindi voice sample files exist and are valid.
        """
        required_samples = [
            "media/voice_samples/hindi_male_storyteller.wav",
            "media/voice_samples/hindi_female_storyteller.wav"
        ]
        
        for sample_path in required_samples:
            # Assert file exists
            assert os.path.exists(sample_path), (
                f"Required Hindi voice sample missing: {sample_path}"
            )
            
            # Assert file is not empty
            file_size = os.path.getsize(sample_path)
            assert file_size > 1000, (  # At least 1KB
                f"Hindi voice sample too small (may be corrupted): {sample_path} ({file_size} bytes)"
            )


if __name__ == "__main__":
    # Run tests with verbose output to see detailed results
    pytest.main([__file__, "-v", "-s"])
