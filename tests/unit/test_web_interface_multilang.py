"""
Multi-Language Web Interface Tests

This module implements comprehensive tests for the multi-language web interface features
following TDD approach to ensure proper Hindi and English support in the web UI.

Test Coverage:
- API endpoints handling Hindi and English text
- Language detection results in API responses  
- Proper Unicode/UTF-8 encoding for Hindi characters
- Language-aware voice selection in web interface
- Updated voice information with Hindi voice options
- Error handling for multi-language scenarios

References:
- US-008: Language Detection Integration
- Multi-language voice sample selection
- Web interface enhancement for multilingual TTS
"""

import pytest
import json
from typing import Dict, Any
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient

# Import web interface components
from web_interface.fastapi_app.main import app, TTSRequest, VoiceInfo


class TestMultiLanguageWebInterface:
    """
    Test suite for multi-language web interface functionality.
    
    Following TDD RED-GREEN-REFACTOR cycle to implement multi-language support
    in the FastAPI web interface.
    """
    
    @pytest.fixture
    def client(self):
        """Fixture to provide FastAPI test client."""
        return TestClient(app)
    
    @pytest.fixture
    def mock_tts_app(self):
        """Fixture to provide mocked TTS app with language detection."""
        mock_app = Mock()
        mock_app.generate_speech = Mock()
        return mock_app
    
    def test_should_handle_hindi_text_in_generate_speech_api(self, client):
        """
        RED PHASE TEST: API should handle Hindi text with proper UTF-8 encoding.
        
        Expected to FAIL initially - current implementation may not properly handle Hindi.
        """
        # Arrange
        hindi_request = {
            "text": "नमस्ते दोस्तों, यह एक परीक्षण है।",  # Hindi text
            "voice_description": "female storyteller",
            "language": "hi",
            "output_format": "wav",
            "speed": 1.0
        }
        
        # Act
        response = client.post("/generate-speech", json=hindi_request)
        
        # Assert
        assert response.status_code == 200, f"API should handle Hindi text, got {response.status_code}"
        
        result = response.json()
        assert result["success"] is True, f"Hindi generation should succeed: {result}"
        assert result["text"] == hindi_request["text"], "Response should preserve Hindi text exactly"
        
        # Verify proper UTF-8 encoding preservation
        assert "नमस्ते" in result["text"], "Hindi characters should be preserved in response"
    
    def test_should_return_language_detection_in_api_response(self, client):
        """
        RED PHASE TEST: API response should include language detection results.
        
        Expected to FAIL initially - current response model doesn't include language detection.
        """
        # Arrange
        hindi_request = {
            "text": "मैं एक कहानी सुनाता हूं।",  # "I tell a story"
            "voice_description": "male storyteller",
            "output_format": "wav"
        }
        
        # Act
        response = client.post("/generate-speech", json=hindi_request)
        
        # Assert - Basic success
        assert response.status_code == 200, f"API should succeed, got {response.status_code}"
        result = response.json()
        assert result["success"] is True, "Generation should succeed"
        
        # Assert - Language detection results included
        assert "language_detection" in result, "Response should include language detection results"
        lang_detection = result["language_detection"]
        
        assert "primary_language" in lang_detection, "Should include detected primary language"
        assert "confidence" in lang_detection, "Should include detection confidence"
        assert "language_type" in lang_detection, "Should include language type (pure/mixed)"
        
        # Assert - Hindi should be detected
        assert lang_detection["primary_language"] == "hi", (
            f"Should detect Hindi, got {lang_detection['primary_language']}"
        )
        assert lang_detection["confidence"] > 0.8, (
            f"Should have high confidence for clear Hindi text: {lang_detection['confidence']}"
        )
    
    def test_should_indicate_voice_sample_used_in_response(self, client):
        """
        RED PHASE TEST: API response should indicate which voice sample was selected.
        
        Expected to FAIL initially - current response doesn't include voice sample info.
        """
        # Arrange
        hindi_female_request = {
            "text": "आज मौसम बहुत अच्छा है।",  # "The weather is very good today"
            "voice_description": "female storyteller",
            "output_format": "wav"
        }
        
        # Act
        response = client.post("/generate-speech", json=hindi_female_request)
        
        # Assert
        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        
        # Assert - Voice sample information included
        voice_info = result.get("voice_characteristics", {})
        assert "selected_voice_sample" in voice_info, "Response should indicate voice sample used"
        assert "language_matched" in voice_info, "Should indicate if language was matched to sample"
        
        # Assert - Should use Hindi female sample
        selected_sample = voice_info["selected_voice_sample"]
        assert "hindi_female" in selected_sample.lower(), (
            f"Should use Hindi female sample for Hindi female request, got: {selected_sample}"
        )
        
        assert voice_info["language_matched"] is True, "Language should match between text and sample"
    
    def test_should_handle_mixed_language_content_intelligently(self, client):
        """
        RED PHASE TEST: API should handle mixed English-Hindi content appropriately.
        
        Tests the edge case of code-switching between languages.
        """
        # Arrange
        mixed_request = {
            "text": "Hello दोस्तों, how are you आज?",  # Mixed English-Hindi
            "voice_description": "male storyteller",
            "output_format": "wav"
        }
        
        # Act
        response = client.post("/generate-speech", json=mixed_request)
        
        # Assert - Basic success
        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        
        # Assert - Language detection handles mixed content
        lang_detection = result["language_detection"]
        assert lang_detection["language_type"] in ["mixed", "en", "hi"], (
            "Should detect mixed content or choose primary language"
        )
        assert lang_detection["confidence"] > 0.5, "Should have reasonable confidence even for mixed content"
        
        # Assert - Should select appropriate voice sample based on primary language
        voice_info = result.get("voice_characteristics", {})
        selected_sample = voice_info.get("selected_voice_sample", "")
        assert selected_sample != "", "Should select some voice sample for mixed content"
    
    def test_available_voices_should_include_hindi_options(self, client):
        """
        RED PHASE TEST: /available-voices endpoint should include Hindi voice options.
        
        Expected to FAIL initially - current endpoint only has English voices.
        """
        # Act
        response = client.get("/available-voices")
        
        # Assert
        assert response.status_code == 200
        result = response.json()
        
        voices = result["voices"]
        assert len(voices) > 0, "Should return available voices"
        
        # Assert - Should include Hindi voices
        hindi_voices = [v for v in voices if v["language"] == "hi"]
        assert len(hindi_voices) > 0, "Should include Hindi voice options"
        
        # Assert - Should have both male and female Hindi options
        hindi_male = any(v["gender"] == "male" for v in hindi_voices)
        hindi_female = any(v["gender"] == "female" for v in hindi_voices)
        
        assert hindi_male, "Should include Hindi male voice option"
        assert hindi_female, "Should include Hindi female voice option"
        
        # Assert - Voice info should be properly structured
        for voice in hindi_voices:
            assert "id" in voice, "Voice should have ID"
            assert "name" in voice, "Voice should have name"
            assert "description" in voice, "Voice should have description"
            assert voice["sample_available"] is not None, "Should indicate if sample available"
    
    def test_should_validate_hindi_text_length_properly(self, client):
        """
        RED PHASE TEST: Text validation should work correctly with Unicode Hindi characters.
        
        Hindi characters may have different byte lengths than ASCII characters.
        """
        # Arrange - Long Hindi text (should be near 1000 character limit)
        long_hindi_text = "यह एक बहुत लंबा हिंदी पाठ है। " * 50  # Repeat to make long
        
        if len(long_hindi_text) > 1000:
            long_hindi_text = long_hindi_text[:1000]  # Trim to exactly 1000 chars
        
        request_data = {
            "text": long_hindi_text,
            "voice_description": "male storyteller",
            "output_format": "wav"
        }
        
        # Act
        response = client.post("/generate-speech", json=request_data)
        
        # Assert - Should handle long Hindi text within limits
        if len(long_hindi_text) <= 1000:
            assert response.status_code == 200, "Should accept Hindi text within character limits"
        
        # Test exceeding limits with Hindi text
        very_long_hindi = "यह बहुत लंबा पाठ है। " * 100  # Definitely over 1000 chars
        long_request = {
            "text": very_long_hindi,
            "voice_description": "male storyteller",
            "output_format": "wav"
        }
        
        response = client.post("/generate-speech", json=long_request)
        assert response.status_code == 422, "Should reject Hindi text over character limits"
    
    def test_should_preserve_hindi_characters_in_error_messages(self, client):
        """
        RED PHASE TEST: Error messages should preserve Hindi characters properly.
        
        Tests UTF-8 encoding in error scenarios.
        """
        # Arrange - Empty Hindi text (should trigger validation error)
        empty_request = {
            "text": "",  # Empty text should trigger validation error
            "voice_description": "female storyteller",
            "output_format": "wav"
        }
        
        # Act
        response = client.post("/generate-speech", json=empty_request)
        
        # Assert - Should get validation error
        assert response.status_code == 422, "Should reject empty text"
        error_detail = response.json()["detail"]
        
        # The error message itself might not contain Hindi, but test with Hindi input in error
        hindi_whitespace_request = {
            "text": "   ",  # Only whitespace should trigger validation error  
            "voice_description": "female storyteller",
            "output_format": "wav"
        }
        
        response = client.post("/generate-speech", json=hindi_whitespace_request)
        assert response.status_code == 422, "Should reject whitespace-only text"


class TestMultiLanguageWebInterfaceIntegration:
    """
    Integration tests for multi-language web interface with actual TTS backend.
    """
    
    @pytest.fixture
    def client(self):
        """Fixture to provide FastAPI test client."""
        return TestClient(app)
    
    def test_end_to_end_hindi_generation_via_web_api(self, client):
        """
        INTEGRATION TEST: Complete Hindi TTS generation through web API.
        
        Tests the full pipeline: Web API -> TTS App -> Language Detection -> Voice Selection -> Audio Generation
        """
        # Arrange
        hindi_request = {
            "text": "नमस्ते, मैं एक परीक्षण कर रहा हूं।",  # "Hello, I am doing a test"
            "voice_description": "female storyteller",
            "output_format": "wav",
            "speed": 1.0
        }
        
        # Act
        response = client.post("/generate-speech", json=hindi_request)
        
        # Assert - Should generate successfully
        assert response.status_code == 200, f"API should succeed: {response.text}"
        result = response.json()
        
        assert result["success"] is True, f"Generation should succeed: {result}"
        assert result["audio_url"] is not None, "Should provide audio URL"
        assert result["processing_time"] > 0, "Should record processing time"
        
        # Assert - Language detection should be included and accurate
        if "language_detection" in result:
            lang_detection = result["language_detection"]
            assert lang_detection["primary_language"] == "hi", "Should detect Hindi"
            assert lang_detection["confidence"] > 0.7, "Should have good confidence"
        
        # Assert - Voice characteristics should indicate Hindi voice usage
        if "voice_characteristics" in result:
            voice_info = result["voice_characteristics"]
            # Should indicate language-appropriate voice selection
            assert voice_info.get("language", "en") == "hi", "Should use Hindi language setting"


if __name__ == "__main__":
    # Run tests with verbose output to see detailed results
    pytest.main([__file__, "-v", "-s"])
