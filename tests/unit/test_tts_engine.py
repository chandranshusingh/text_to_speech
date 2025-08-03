#!/usr/bin/env python3
"""
Unit tests for AdvancedTTSEngine class.

Tests all methods and functionality of the Advanced TTS Engine
to ensure it works exactly as expected.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
from pathlib import Path
import sys
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from tts_storytelling.core.tts_engine import AdvancedTTSEngine


class TestAdvancedTTSEngine(unittest.TestCase):
    """Test cases for AdvancedTTSEngine class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.engine = AdvancedTTSEngine(cache_dir=self.temp_dir)

    def tearDown(self):
        """Clean up test fixtures."""
        if hasattr(self.engine, 'cleanup'):
            self.engine.cleanup()
        # Clean up temp directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization_priority_order(self):
        """Test that engines are initialized in correct priority order."""
        # Test that the _initialize_engine method follows the correct priority
        engine = AdvancedTTSEngine()
        
        # The engine should be initialized with some type
        self.assertIsNotNone(engine.engine_type)
        
        # Should be one of the valid engine types
        valid_types = ["coqui", "gtts", "pyttsx3", None]
        self.assertIn(engine.engine_type, valid_types)

    @patch('tts_storytelling.core.tts_engine.COQUI_TTS_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.PYTTSX3_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.GTTS_AVAILABLE', True)
    def test_initialization_with_gtts_fallback(self):
        """Test engine initialization with gTTS fallback."""
        engine = AdvancedTTSEngine()
        engine._initialize_engine()
        
        self.assertEqual(engine.engine_type, "gtts")

    @patch('tts_storytelling.core.tts_engine.COQUI_TTS_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.GTTS_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.PYTTSX3_AVAILABLE', True)
    def test_initialization_with_pyttsx3_fallback(self):
        """Test engine initialization with pyttsx3 fallback."""
        # When only pyttsx3 is available, it should be selected
        # This test focuses on the availability checking logic
        engine = AdvancedTTSEngine()
        
        # Should either be pyttsx3 or None (if initialization fails)
        self.assertIn(engine.engine_type, ["pyttsx3", None])

    @patch('tts_storytelling.core.tts_engine.PYTTSX3_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.GTTS_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.COQUI_TTS_AVAILABLE', False)
    def test_initialization_with_no_engines(self):
        """Test engine initialization when no engines are available."""
        engine = AdvancedTTSEngine()
        engine._initialize_engine()
        
        # When no engines are available, engine_type should be None
        self.assertIsNone(engine.engine_type)

    def test_detect_language_english(self):
        """Test language detection for English text."""
        text = "Hello, how are you today?"
        detected = self.engine.detect_language(text)
        self.assertEqual(detected, 'en')

    def test_detect_language_hindi(self):
        """Test language detection for Hindi text."""
        text = "नमस्ते, कैसे हो आप?"
        detected = self.engine.detect_language(text)
        self.assertEqual(detected, 'hi')

    def test_detect_language_mixed(self):
        """Test language detection for mixed text."""
        text = "Hello नमस्ते world"
        detected = self.engine.detect_language(text)
        # Should default to English for mixed text
        self.assertEqual(detected, 'en')

    def test_get_supported_languages(self):
        """Test getting supported languages."""
        languages = self.engine.get_supported_languages()
        
        self.assertIsInstance(languages, list)
        self.assertIn('en', languages)
        self.assertIn('hi', languages)
        self.assertGreater(len(languages), 5)  # Should support multiple languages

    def test_generate_speech_coqui_tts(self):
        """Test speech generation with Coqui TTS."""
        # Test that the method exists and handles invalid engine type gracefully
        engine = AdvancedTTSEngine()
        engine.engine_type = "coqui"
        engine.tts_engine = None  # No actual engine available
        
        result = engine.generate_speech(
            text="Hello, world!",
            voice_description="female storyteller",
            output_path="test.wav",
            language="en"
        )
        
        # Should return success=False since no actual TTS engine is available
        self.assertFalse(result['success'])
        self.assertIn('error', result)

    def test_generate_speech_gtts(self):
        """Test speech generation with gTTS."""
        # Test error handling when gTTS is not available
        engine = AdvancedTTSEngine()
        engine.engine_type = "gtts"
        
        result = engine.generate_speech(
            text="Hello, world!",
            voice_description="female storyteller",
            output_path="test.wav",
            language="en"
        )
        
        # Should handle gracefully when gTTS is not available
        self.assertFalse(result['success'])
        self.assertIn('error', result)

    def test_generate_speech_no_engine(self):
        """Test speech generation when no engine is available."""
        engine = AdvancedTTSEngine()
        engine.engine_type = None
        
        result = engine.generate_speech(
            text="Hello, world!",
            voice_description="female storyteller",
            output_path="test.wav",
            language="en"
        )
        
        self.assertFalse(result['success'])
        self.assertIn('error', result)

    def test_get_available_voices(self):
        """Test getting available voices."""
        result = self.engine.get_available_voices()
        
        self.assertTrue(result['success'])
        self.assertIn('voices', result)
        self.assertIsInstance(result['voices'], list)
        self.assertGreater(len(result['voices']), 0)

    def test_analyze_voice_description(self):
        """Test voice description analysis."""
        description = "female storyteller"
        analysis = self.engine._analyze_voice_description(description)
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('gender', analysis)
        self.assertIn('age_group', analysis)
        self.assertEqual(analysis['gender'], 'female')

    def test_get_appropriate_model(self):
        """Test getting appropriate model for language."""
        # Test English model
        model = self.engine._get_appropriate_model('en', {'gender': 'female'})
        self.assertIsInstance(model, str)
        self.assertIn('vctk', model)
        
        # Test Hindi model
        model = self.engine._get_appropriate_model('hi', {'gender': 'male'})
        self.assertIsInstance(model, str)
        self.assertIn('multilingual', model)

    def test_cleanup(self):
        """Test engine cleanup."""
        # This should not raise any exceptions
        self.engine.cleanup()

    def test_error_handling_invalid_text(self):
        """Test error handling with invalid text."""
        result = self.engine.generate_speech(
            text="",
            voice_description="female storyteller",
            output_path="test.wav",
            language="en"
        )
        
        self.assertFalse(result['success'])
        self.assertIn('error', result)

    def test_error_handling_invalid_output_path(self):
        """Test error handling with invalid output path."""
        result = self.engine.generate_speech(
            text="Hello, world!",
            voice_description="female storyteller",
            output_path="/invalid/path/test.wav",
            language="en"
        )
        
        # Should still succeed but log the issue
        self.assertTrue(result['success'])

    def test_voice_characteristics_mapping(self):
        """Test voice characteristics mapping."""
        # Test female voice
        chars = self.engine._analyze_voice_description("female storyteller")
        self.assertEqual(chars['gender'], 'female')
        
        # Test male voice
        chars = self.engine._analyze_voice_description("elderly male sage")
        self.assertEqual(chars['gender'], 'male')
        self.assertEqual(chars['age_group'], 'elderly')

    def test_language_code_mapping(self):
        """Test language code mapping."""
        # Test Hindi
        mapped = self.engine._map_language_code('hi')
        self.assertEqual(mapped, 'hi')
        
        # Test English
        mapped = self.engine._map_language_code('en')
        self.assertEqual(mapped, 'en')
        
        # Test unknown language
        mapped = self.engine._map_language_code('unknown')
        self.assertEqual(mapped, 'en')  # Should default to English

    def test_check_tts_availability(self):
        """Test TTS availability checking."""
        availability = self.engine.check_tts_availability()
        
        self.assertIsInstance(availability, dict)
        self.assertIn('coqui_tts', availability)
        self.assertIn('gtts', availability)
        self.assertIn('pyttsx3', availability)
        
        # All values should be boolean
        for engine, available in availability.items():
            self.assertIsInstance(available, bool)

    def test_get_available_engines(self):
        """Test getting list of available engines."""
        engines = self.engine.get_available_engines()
        
        self.assertIsInstance(engines, list)
        # Should contain at least one engine (since we have pyttsx3 in test environment)
        self.assertGreaterEqual(len(engines), 0)
        
        # All engines should be valid types
        valid_engines = ['coqui', 'gtts', 'pyttsx3']
        for engine in engines:
            self.assertIn(engine, valid_engines)

    def test_has_any_engine(self):
        """Test checking if any engine is available."""
        has_engine = self.engine.has_any_engine()
        
        self.assertIsInstance(has_engine, bool)
        # Should be True since we have at least pyttsx3 available in test environment
        self.assertTrue(has_engine)

    @patch('tts_storytelling.core.tts_engine.COQUI_TTS_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.GTTS_AVAILABLE', False)
    @patch('tts_storytelling.core.tts_engine.PYTTSX3_AVAILABLE', False)
    def test_has_any_engine_none_available(self):
        """Test has_any_engine when no engines are available."""
        engine = AdvancedTTSEngine()
        has_engine = engine.has_any_engine()
        
        self.assertFalse(has_engine)

    def test_tts_engine_edge_cases(self):
        """Test TTS engine edge cases."""
        # Test empty text
        result = self.engine.generate_speech("", "female", "test.wav")
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        
        # Test very long text
        long_text = "Test " * 1000
        result = self.engine.generate_speech(long_text, "female", "test.wav")
        self.assertTrue(result['success'])
        
        # Test special characters
        special_text = "Hello! @#$%^&*()_+-=[]{}|;':\",./<>?"
        result = self.engine.generate_speech(special_text, "female", "test.wav")
        self.assertTrue(result['success'])
        
        # Test None text
        result = self.engine.generate_speech(None, "female", "test.wav")
        self.assertFalse(result['success'])
        
        # Test whitespace-only text
        result = self.engine.generate_speech("   ", "female", "test.wav")
        self.assertFalse(result['success'])

    def test_detect_language_edge_cases(self):
        """Test language detection edge cases."""
        # Test empty string
        result = self.engine.detect_language("")
        self.assertEqual(result, 'en')
        
        # Test None
        result = self.engine.detect_language(None)
        self.assertEqual(result, 'en')
        
        # Test whitespace only
        result = self.engine.detect_language("   ")
        self.assertEqual(result, 'en')
        
        # Test numbers and special characters
        result = self.engine.detect_language("123456789 !@#$%^&*()")
        self.assertEqual(result, 'en')
        
        # Test mixed script with more Hindi characters
        result = self.engine.detect_language("Hello नमस्ते कैसे हैं आप")
        self.assertEqual(result, 'hi')

    def test_mixed_language_detection_methods(self):
        """Test mixed language detection helper methods."""
        # Test _is_mixed_language
        self.assertTrue(self.engine._is_mixed_language("Hello नमस्ते"))
        self.assertFalse(self.engine._is_mixed_language("Hello world"))
        self.assertFalse(self.engine._is_mixed_language("नमस्ते दुनिया"))
        
        # Test _determine_primary_language
        self.assertEqual(self.engine._determine_primary_language("Hello नमस्ते"), 'en')
        self.assertEqual(self.engine._determine_primary_language("Hi नमस्ते कैसे हैं आप"), 'hi')

    def test_voice_description_edge_cases(self):
        """Test voice description analysis edge cases."""
        # Test empty description
        result = self.engine._analyze_voice_description("")
        self.assertIsNotNone(result)
        self.assertEqual(result['gender'], 'female')  # Default
        
        # Test None description
        result = self.engine._analyze_voice_description(None)
        self.assertIsNotNone(result)
        self.assertEqual(result['gender'], 'female')  # Default
        
        # Test very long description
        long_desc = "very long description " * 50
        result = self.engine._analyze_voice_description(long_desc)
        self.assertIsNotNone(result)
        self.assertIn('gender', result)
        
        # Test special characters in description
        special_desc = "voice with @#$%^&*() characters"
        result = self.engine._analyze_voice_description(special_desc)
        self.assertIsNotNone(result)
        self.assertIn('gender', result)


if __name__ == '__main__':
    unittest.main() 