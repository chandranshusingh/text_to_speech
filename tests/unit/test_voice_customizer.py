#!/usr/bin/env python3
"""
Unit tests for AdvancedVoiceCustomizer class.

Tests all methods and functionality of the Advanced Voice Customizer
to ensure it works exactly as expected.
"""

import unittest
from unittest.mock import Mock, patch
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from tts_storytelling.core.voice_customizer import AdvancedVoiceCustomizer


class TestAdvancedVoiceCustomizer(unittest.TestCase):
    """Test cases for AdvancedVoiceCustomizer class."""

    def setUp(self):
        """Set up test fixtures."""
        self.customizer = AdvancedVoiceCustomizer()

    def test_initialization(self):
        """Test voice customizer initialization."""
        self.assertIsNotNone(self.customizer)
        self.assertIsInstance(self.customizer.VOICE_PROFILES, dict)
        self.assertGreater(len(self.customizer.VOICE_PROFILES), 0)

    def test_analyze_voice_description_female(self):
        """Test voice description analysis for female voices."""
        descriptions = [
            "female storyteller",
            "young female narrator",
            "elderly female sage",
            "playful female child"
        ]
        
        for desc in descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            self.assertEqual(profile['gender'], 'female')
            self.assertIn('age_group', profile)
            self.assertIn('speed', profile)
            self.assertIn('pitch', profile)
            self.assertIn('volume', profile)

    def test_analyze_voice_description_male(self):
        """Test voice description analysis for male voices."""
        descriptions = [
            "elderly male sage",
            "mysterious male voice",
            "energetic young man",
            "wise elderly man"
        ]
        
        for desc in descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            self.assertEqual(profile['gender'], 'male')
            self.assertIn('age_group', profile)
            self.assertIn('speed', profile)
            self.assertIn('pitch', profile)
            self.assertIn('volume', profile)

    def test_analyze_voice_description_gender_detection(self):
        """Test gender detection in voice descriptions."""
        # Female keywords
        female_descriptions = [
            "female storyteller",
            "woman narrator",
            "girl voice",
            "lady speaker"
        ]
        
        for desc in female_descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            self.assertEqual(profile['gender'], 'female')
        
        # Male keywords
        male_descriptions = [
            "male storyteller",
            "man narrator",
            "boy voice",
            "gentleman speaker"
        ]
        
        for desc in male_descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            self.assertEqual(profile['gender'], 'male')

    def test_analyze_voice_description_age_detection(self):
        """Test age group detection in voice descriptions."""
        # Elderly keywords
        elderly_descriptions = [
            "elderly female sage",
            "old man voice",
            "aged storyteller",
            "senior narrator"
        ]
        
        for desc in elderly_descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            self.assertEqual(profile['age_group'], 'elderly')
        
        # Young keywords
        young_descriptions = [
            "young female narrator",
            "energetic young man",
            "teenage voice",
            "child storyteller"
        ]
        
        for desc in young_descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            self.assertIn(profile['age_group'], ['young', 'child'])

    def test_determine_gender(self):
        """Test gender determination method."""
        # Test female keywords
        female_keywords = ['female', 'woman', 'girl', 'lady', 'she', 'her']
        for keyword in female_keywords:
            gender = self.customizer._determine_gender(f"test {keyword} voice")
            self.assertEqual(gender, 'female')
        
        # Test male keywords
        male_keywords = ['male', 'man', 'boy', 'gentleman', 'he', 'his']
        for keyword in male_keywords:
            gender = self.customizer._determine_gender(f"test {keyword} voice")
            self.assertEqual(gender, 'male')
        
        # Test default case
        gender = self.customizer._determine_gender("test voice")
        self.assertEqual(gender, 'female')  # Default to female

    def test_determine_age_group(self):
        """Test age group determination method."""
        # Test elderly keywords
        elderly_keywords = ['elderly', 'old', 'aged', 'senior', 'wise']
        for keyword in elderly_keywords:
            age_group = self.customizer._determine_age_group(f"test {keyword} voice")
            self.assertEqual(age_group, 'elderly')
        
        # Test young keywords
        young_keywords = ['young', 'teenage', 'energetic', 'child', 'playful']
        for keyword in young_keywords:
            age_group = self.customizer._determine_age_group(f"test {keyword} voice")
            self.assertIn(age_group, ['young', 'child'])
        
        # Test default case
        age_group = self.customizer._determine_age_group("test voice")
        self.assertEqual(age_group, 'normal')  # Default to normal

    def test_get_profile_key(self):
        """Test profile key generation."""
        # Test female adult (maps to storyteller_female for English)
        key = self.customizer._get_profile_key('female', 'adult', 'en')
        self.assertEqual(key, 'storyteller_female')
        
        # Test male elderly (should map to elderly_male for English)
        key = self.customizer._get_profile_key('male', 'elderly', 'en')
        self.assertEqual(key, 'elderly_male')  # Maps to elderly_male for English
        
        # Test female young
        key = self.customizer._get_profile_key('female', 'young', 'en')
        self.assertEqual(key, 'young_female')

    def test_customize_profile(self):
        """Test profile customization."""
        base_profile = {
            'gender': 'female',
            'age_group': 'adult',
            'speed': 1.0,
            'pitch': 1.0,
            'volume': 1.0,
            'description': 'test voice'
        }
        
        # Test customization
        customized = self.customizer._customize_profile(base_profile, 'female storyteller')
        
        self.assertIsInstance(customized, dict)
        self.assertEqual(customized['gender'], 'female')
        self.assertIn('speed', customized)
        self.assertIn('pitch', customized)
        self.assertIn('volume', customized)

    def test_get_available_voices(self):
        """Test getting available voices."""
        voices = self.customizer.get_available_voices('en')
        
        self.assertIsInstance(voices, list)
        self.assertGreater(len(voices), 0)
        
        for voice in voices:
            self.assertIsInstance(voice, dict)
            self.assertIn('description', voice)
            self.assertIn('gender', voice)
            self.assertIn('age_group', voice)

    def test_get_available_voices_hindi(self):
        """Test getting available voices for Hindi."""
        voices = self.customizer.get_available_voices('hi')
        
        self.assertIsInstance(voices, list)
        self.assertGreater(len(voices), 0)
        
        # Hindi should have language-specific profiles
        for voice in voices:
            self.assertIsInstance(voice, dict)
            self.assertIn('description', voice)

    def test_optimize_for_language(self):
        """Test language-specific voice optimization."""
        base_voice = {
            'gender': 'female',
            'age_group': 'adult',
            'speed': 1.0,
            'pitch': 1.0,
            'volume': 1.0
        }
        
        # Test English optimization
        optimized_en = self.customizer.optimize_for_language(base_voice, 'en')
        self.assertEqual(optimized_en['speed'], 1.0)  # No change for English
        
        # Test Hindi optimization
        optimized_hi = self.customizer.optimize_for_language(base_voice, 'hi')
        self.assertLess(optimized_hi['speed'], 1.0)  # Slower for Hindi
        self.assertGreater(optimized_hi['pitch'], 1.0)  # Higher pitch for Hindi

    def test_validate_voice_profile(self):
        """Test voice profile validation."""
        # Valid profile
        valid_profile = {
            'gender': 'female',
            'age_group': 'normal',
            'speed': 1.0,
            'pitch': 1.0,
            'volume': 1.0,
            'description': 'test voice'
        }
        self.assertTrue(self.customizer.validate_voice_profile(valid_profile))
        
        # Invalid profile (missing required fields)
        invalid_profile = {
            'gender': 'female',
            'speed': 1.0
        }
        self.assertFalse(self.customizer.validate_voice_profile(invalid_profile))

    def test_get_voice_summary(self):
        """Test voice summary generation."""
        profile = {
            'gender': 'female',
            'age_group': 'elderly',
            'speed': 0.8,
            'pitch': 0.9,
            'volume': 1.0,
            'description': 'elderly female sage'
        }
        
        summary = self.customizer.get_voice_summary(profile)
        self.assertIsInstance(summary, str)
        self.assertIn('female', summary.lower())
        self.assertIn('elderly', summary.lower())

    def test_create_custom_voice(self):
        """Test custom voice creation."""
        characteristics = {
            'gender': 'male',
            'age_group': 'young',
            'speed': 1.2,
            'pitch': 1.1,
            'volume': 0.9
        }
        
        custom_voice = self.customizer.create_custom_voice(characteristics)
        
        self.assertIsInstance(custom_voice, dict)
        self.assertEqual(custom_voice['gender'], 'male')
        self.assertEqual(custom_voice['age_group'], 'young')
        self.assertEqual(custom_voice['speed'], 1.2)
        self.assertEqual(custom_voice['pitch'], 1.1)
        self.assertEqual(custom_voice['volume'], 0.9)

    def test_voice_profiles_structure(self):
        """Test voice profiles structure."""
        for profile_key, profile in self.customizer.VOICE_PROFILES.items():
            self.assertIsInstance(profile, dict)
            self.assertIn('gender', profile)
            self.assertIn('age_group', profile)
            self.assertIn('speed', profile)
            self.assertIn('pitch', profile)
            self.assertIn('volume', profile)
            self.assertIn('description', profile)

    def test_language_voice_profiles(self):
        """Test language-specific voice profiles."""
        for lang_code, profiles in self.customizer.LANGUAGE_VOICE_PROFILES.items():
            self.assertIsInstance(profiles, dict)
            for profile_key, lang_profile in profiles.items():
                self.assertIsInstance(lang_profile, str)

    def test_edge_cases_voice_description(self):
        """Test edge cases in voice description analysis."""
        # Empty description
        profile = self.customizer.analyze_voice_description("")
        self.assertIsInstance(profile, dict)
        self.assertIn('gender', profile)
        
        # Very long description
        long_desc = "a very long voice description with many words that should still work correctly"
        profile = self.customizer.analyze_voice_description(long_desc)
        self.assertIsInstance(profile, dict)
        self.assertIn('gender', profile)
        
        # Special characters
        special_desc = "female storyteller with special chars: !@#$%^&*()"
        profile = self.customizer.analyze_voice_description(special_desc)
        self.assertIsInstance(profile, dict)
        self.assertEqual(profile['gender'], 'female')

    def test_error_handling(self):
        """Test error handling in voice customizer."""
        # Test with None input
        profile = self.customizer.analyze_voice_description(None)
        self.assertIsInstance(profile, dict)
        
        # Test with non-string input
        profile = self.customizer.analyze_voice_description(123)
        self.assertIsInstance(profile, dict)

    def test_voice_characteristics_ranges(self):
        """Test that voice characteristics are within valid ranges."""
        test_descriptions = [
            "female storyteller",
            "elderly male sage",
            "young female narrator",
            "mysterious male voice"
        ]
        
        for desc in test_descriptions:
            profile = self.customizer.analyze_voice_description(desc)
            
            # Check speed range (0.5 to 2.0)
            self.assertGreaterEqual(profile['speed'], 0.5)
            self.assertLessEqual(profile['speed'], 2.0)
            
            # Check pitch range (0.5 to 2.0)
            self.assertGreaterEqual(profile['pitch'], 0.5)
            self.assertLessEqual(profile['pitch'], 2.0)
            
            # Check volume range (0.5 to 1.5)
            self.assertGreaterEqual(profile['volume'], 0.5)
            self.assertLessEqual(profile['volume'], 1.5)

    def test_voice_customizer_edge_cases(self):
        """Test voice customizer edge cases."""
        # Test empty description
        result = self.customizer.create_custom_voice("")
        self.assertIsNotNone(result)
        self.assertIn('gender', result)
        
        # Test None description
        result = self.customizer.create_custom_voice(None)
        self.assertIsNotNone(result)
        self.assertIn('gender', result)
        
        # Test very long description
        long_desc = "very long description " * 50
        result = self.customizer.create_custom_voice(long_desc)
        self.assertIsNotNone(result)
        self.assertIn('gender', result)
        
        # Test special characters in description
        special_desc = "voice with @#$%^&*() characters"
        result = self.customizer.create_custom_voice(special_desc)
        self.assertIsNotNone(result)
        self.assertIn('gender', result)

    def test_analyze_voice_description_edge_cases(self):
        """Test voice description analysis edge cases."""
        # Test whitespace only
        result = self.customizer.analyze_voice_description("   ")
        self.assertIsNotNone(result)
        self.assertIn('gender', result)
        
        # Test numbers only
        result = self.customizer.analyze_voice_description("123456789")
        self.assertIsNotNone(result)
        self.assertIn('gender', result)
        
        # Test mixed case and punctuation
        result = self.customizer.analyze_voice_description("FEMALE!!! storyteller???")
        self.assertEqual(result['gender'], 'female')
        
        # Test contradictory descriptions
        result = self.customizer.analyze_voice_description("female male voice")
        self.assertIn('gender', result)

    def test_gender_detection_edge_cases(self):
        """Test gender detection edge cases."""
        # Test empty string
        result = self.customizer.determine_gender("")
        self.assertIn(result, ['male', 'female'])
        
        # Test None
        result = self.customizer.determine_gender(None)
        self.assertIn(result, ['male', 'female'])
        
        # Test ambiguous terms
        result = self.customizer.determine_gender("person speaker voice")
        self.assertIn(result, ['male', 'female'])

    def test_age_group_detection_edge_cases(self):
        """Test age group detection edge cases."""
        # Test empty string
        result = self.customizer.determine_age_group("")
        self.assertIn(result, ['child', 'young', 'adult', 'elderly'])
        
        # Test None
        result = self.customizer.determine_age_group(None)
        self.assertIn(result, ['child', 'young', 'adult', 'elderly'])
        
        # Test ambiguous age terms
        result = self.customizer.determine_age_group("middle-aged person")
        self.assertIn(result, ['adult', 'elderly'])

    def test_voice_profile_validation_edge_cases(self):
        """Test voice profile validation edge cases."""
        # Test empty profile
        result = self.customizer.validate_voice_profile({})
        self.assertFalse(result['valid'])
        
        # Test None profile
        result = self.customizer.validate_voice_profile(None)
        self.assertFalse(result['valid'])
        
        # Test profile with missing keys
        incomplete_profile = {'gender': 'female'}
        result = self.customizer.validate_voice_profile(incomplete_profile)
        self.assertFalse(result['valid'])
        
        # Test profile with invalid values
        invalid_profile = {
            'gender': 'invalid',
            'age_group': 'unknown',
            'speed': -1.0,
            'pitch': 10.0,
            'volume': -5.0
        }
        result = self.customizer.validate_voice_profile(invalid_profile)
        self.assertFalse(result['valid'])


if __name__ == '__main__':
    unittest.main() 