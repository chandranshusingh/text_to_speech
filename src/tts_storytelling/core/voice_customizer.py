"""
Advanced Voice Customizer - Superior Voice Quality and Language Support

This module provides advanced voice customization features for the
superior TTS engine with excellent support for Hindi, English, and
other Indian languages.
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class AdvancedVoiceCustomizer:
    """
    Advanced Voice Customizer for superior TTS storytelling.

    Provides comprehensive voice customization with support for
    multiple languages and voice characteristics.
    """

    # Voice characteristics mapping for superior quality
    VOICE_PROFILES = {
        "female": {
            "gender": "female",
            "age_group": "normal",
            "speed": 1.0,
            "pitch": 1.0,
            "volume": 0.8,
            "description": "Clear female voice",
        },
        "male": {
            "gender": "male",
            "age_group": "normal",
            "speed": 1.0,
            "pitch": 0.9,
            "volume": 0.8,
            "description": "Clear male voice",
        },
        "elderly_female": {
            "gender": "female",
            "age_group": "elderly",
            "speed": 0.8,
            "pitch": 0.9,
            "volume": 0.7,
            "description": "Elderly female voice with wisdom",
        },
        "elderly_male": {
            "gender": "male",
            "age_group": "elderly",
            "speed": 0.8,
            "pitch": 0.8,
            "volume": 0.7,
            "description": "Elderly male voice with experience",
        },
        "young_female": {
            "gender": "female",
            "age_group": "young",
            "speed": 1.2,
            "pitch": 1.1,
            "volume": 0.9,
            "description": "Young energetic female voice",
        },
        "young_male": {
            "gender": "male",
            "age_group": "young",
            "speed": 1.2,
            "pitch": 1.0,
            "volume": 0.9,
            "description": "Young energetic male voice",
        },
        "mysterious_female": {
            "gender": "female",
            "age_group": "mysterious",
            "speed": 0.9,
            "pitch": 0.9,
            "volume": 0.6,
            "description": "Mysterious female voice with intrigue",
        },
        "mysterious_male": {
            "gender": "male",
            "age_group": "mysterious",
            "speed": 0.9,
            "pitch": 0.8,
            "volume": 0.6,
            "description": "Mysterious male voice with depth",
        },
        "playful_female": {
            "gender": "female",
            "age_group": "playful",
            "speed": 1.1,
            "pitch": 1.1,
            "volume": 0.9,
            "description": "Playful and cheerful female voice",
        },
        "playful_male": {
            "gender": "male",
            "age_group": "playful",
            "speed": 1.1,
            "pitch": 1.0,
            "volume": 0.9,
            "description": "Playful and cheerful male voice",
        },
        "storyteller_female": {
            "gender": "female",
            "age_group": "normal",
            "speed": 0.95,
            "pitch": 1.0,
            "volume": 0.8,
            "description": "Warm female storyteller voice",
        },
        "storyteller_male": {
            "gender": "male",
            "age_group": "normal",
            "speed": 0.95,
            "pitch": 0.9,
            "volume": 0.8,
            "description": "Warm male storyteller voice",
        },
    }

    # Language-specific voice profile mappings
    LANGUAGE_VOICE_PROFILES = {
        "en": {  # English
            "female": "storyteller_female",
            "male": "storyteller_male",
            "elderly_female": "elderly_female",
            "elderly_male": "elderly_male",
            "young_female": "young_female",
            "young_male": "young_male",
            "mysterious_female": "mysterious_female",
            "mysterious_male": "mysterious_male",
            "playful_female": "playful_female",
            "playful_male": "playful_male",
            # Add additional mappings for Sprint 02 compatibility
            "storyteller": "storyteller_female",
            "elderly_sage": "elderly_male",
            "young_hero": "young_male",
            "wise_woman": "storyteller_female",
            "mysterious_narrator": "mysterious_male",
            "playful_child": "playful_female",
            "serious_guardian": "storyteller_male",
        },
        "hi": {  # Hindi
            "female": "storyteller_female",
            "male": "storyteller_male",
            "elderly_female": "elderly_female",
            "elderly_male": "elderly_male",
            "young_female": "young_female",
            "young_male": "young_male",
            "mysterious_female": "mysterious_female",
            "mysterious_male": "mysterious_male",
            "playful_female": "playful_female",
            "playful_male": "playful_male",
            # Add additional mappings for Sprint 02 compatibility
            "storyteller": "storyteller_female",
            "elderly_sage": "elderly_male",
            "young_hero": "young_male",
            "wise_woman": "storyteller_female",
            "mysterious_narrator": "mysterious_male",
            "playful_child": "playful_female",
            "serious_guardian": "storyteller_male",
        },
    }

    def __init__(self):
        """Initialize the Advanced Voice Customizer."""
        self.voice_profiles = self.VOICE_PROFILES.copy()
        self.language_profiles = self.LANGUAGE_VOICE_PROFILES.copy()

    def analyze_voice_description(
        self, description: str, language: str = "en"
    ) -> Dict[str, Any]:
        """
        Analyze voice description and return optimal voice characteristics.

        Args:
            description: Voice description text
            language: Language code for optimization

        Returns:
            Dictionary with voice characteristics
        """
        if not description or not isinstance(description, str):
            return {
                "gender": "female",
                "age_group": "normal",
                "speed": 1.0,
                "pitch": 1.0,
                "volume": 0.8,
                "description": "default voice",
            }

        description_lower = description.lower()

        # Determine gender
        gender = self._determine_gender(description_lower)

        # Determine age/character type
        age_group = self._determine_age_group(description_lower)

        # Get language-specific profile
        profile_key = self._get_profile_key(description, language)

        # Get base profile - try the detected profile key first, fallback to gender-based selection
        if profile_key in self.voice_profiles:
            base_profile = self.voice_profiles[profile_key]
        else:
            # Fallback to gender-age combination
            fallback_key = f"{age_group}_{gender}" if age_group != "normal" else gender
            base_profile = self.voice_profiles.get(
                fallback_key, self.voice_profiles["female"]
            )

        # Ensure the detected gender is reflected in the final profile
        base_profile = base_profile.copy()
        base_profile["gender"] = gender
        base_profile["age_group"] = age_group

        # Customize based on description
        customized_profile = self._customize_profile(base_profile, description_lower)

        return customized_profile

    def _determine_gender(self, description: str) -> str:
        """Determine gender from voice description with improved logic."""
        if not description:
            return "female"  # Default fallback

        description_lower = description.lower()

        # Explicit gender indicators (highest priority)
        male_indicators = ["male", "man", "boy", "gentleman", "sir", "he", "his"]
        female_indicators = ["female", "woman", "girl", "lady", "madam", "she", "her"]

        # Check for explicit gender indicators first
        for indicator in male_indicators:
            if f" {indicator} " in f" {description_lower} ":
                return "male"

        for indicator in female_indicators:
            if f" {indicator} " in f" {description_lower} ":
                return "female"

        # Check for age-specific gender indicators
        age_gender_patterns = [
            ("elderly male", "male"),
            ("elderly female", "female"),
            ("young male", "male"),
            ("young female", "female"),
            ("male elderly", "male"),
            ("female elderly", "female"),
        ]

        for pattern, gender in age_gender_patterns:
            if pattern in description_lower:
                return gender

        # Default to female if no clear indicator
        return "female"

    def _determine_age_group(self, description: str) -> str:
        """
        Determine age group or character type from description.

        Note: This method returns both actual age groups (young, elderly, adult, normal)
        and character types (mysterious, playful) for voice selection purposes.

        Returns:
            str: Age group ('young', 'elderly', 'adult', 'normal') or
                 character type ('mysterious', 'playful')
        """
        age_indicators = {
            "elderly": [
                "elderly",
                "old",
                "senior",
                "aged",
                "wise",
                "experienced",
                "sage",
                "grandfather",
                "grandmother",
                "granny",
                "grandpa",
            ],
            "young": [
                "young",
                "youth",
                "teen",
                "teenager",
                "child",
                "kid",
                "baby",
                "toddler",
                "juvenile",
                "youthful",
            ],
            "adult": [
                "adult",
                "mature",
                "grown",
                "grownup",
                "middle-aged",
                "midlife",
            ],
        }

        # Separate personality/mood indicators for character types
        character_indicators = {
            "mysterious": [
                "mysterious",
                "dark",
                "whisper",
                "secret",
                "enigmatic",
                "shadow",
            ],
            "playful": [
                "playful",
                "fun",
                "cheerful",
                "happy",
                "joyful",
                "energetic",
                "lively",
            ],
        }

        # Check for specific age groups first (actual age-related terms)
        for age_group, indicators in age_indicators.items():
            for indicator in indicators:
                if indicator in description:
                    return age_group

        # Check for character/personality types that might influence voice choice
        # Map certain personality traits to age-appropriate voices for user experience
        for character_type, indicators in character_indicators.items():
            for indicator in indicators:
                if indicator in description:
                    # Map playful personality to young voice for better user experience
                    if character_type == "playful":
                        return "young"  # Playful typically implies youthful voice
                    return character_type

        # Default to normal/adult if no specific age or character indicators found
        return "normal"

    def _get_profile_key(  # pylint: disable=too-many-return-statements,too-many-branches
        self, gender_or_description, age_group_or_language=None, language="en"
    ) -> str:
        """Get voice profile key with backward compatibility."""
        # Handle backward compatibility - if called with old signature
        # Proper age groups and character types
        age_groups = ["young", "elderly", "adult", "normal", "child"]
        character_types = ["mysterious", "playful"]
        valid_categories = age_groups + character_types
        if age_group_or_language and age_group_or_language in valid_categories:
            # Old signature: _get_profile_key(gender, age_group, language)
            gender = gender_or_description
            age_group = age_group_or_language

            # Fall back to default profiles based on age and gender
            if age_group == "elderly":
                return f"elderly_{gender}"
            if age_group == "young":
                return f"young_{gender}"
            if age_group == "mysterious":
                return f"mysterious_{gender}"
            if age_group == "playful":
                return f"playful_{gender}"
            if age_group == "adult":
                return f"storyteller_{gender}"  # Adult maps to storyteller
            return gender

        # New signature: _get_profile_key(description, language)
        description = gender_or_description
        if age_group_or_language and age_group_or_language != language:
            language = age_group_or_language

        if not description:
            return "storyteller"

        description_lower = description.lower()

        # Check for exact template matches first
        templates = self.LANGUAGE_VOICE_PROFILES.get(language, {}).keys()
        for template in templates:
            if template in description_lower:
                return template

        # Check for gender-specific patterns
        if "elderly male" in description_lower or "male elderly" in description_lower:
            return "elderly_male"
        if (
            "elderly female" in description_lower
            or "female elderly" in description_lower
        ):
            return "elderly_female"
        if "young male" in description_lower:
            return "young_male"
        if "young female" in description_lower:
            return "young_female"

        # Default mapping based on gender detection
        gender = self._determine_gender(description)
        if gender == "male":
            return "elderly_sage"  # Default male voice
        return "storyteller"  # Default female voice

    def _customize_profile(
        self, base_profile: Dict[str, Any], description: str
    ) -> Dict[str, Any]:
        """Customize voice profile based on description."""
        customized = base_profile.copy()

        # Adjust based on emotional indicators
        if any(word in description for word in ["excited", "energetic", "fast"]):
            customized["speed"] = min(customized["speed"] * 1.2, 1.5)
            customized["pitch"] = min(customized["pitch"] * 1.1, 1.3)

        if any(word in description for word in ["slow", "calm", "gentle"]):
            customized["speed"] = max(customized["speed"] * 0.8, 0.6)
            customized["pitch"] = max(customized["pitch"] * 0.9, 0.7)

        if any(word in description for word in ["loud", "strong", "powerful"]):
            customized["volume"] = min(customized["volume"] * 1.2, 1.0)

        if any(word in description for word in ["soft", "quiet", "whisper"]):
            customized["volume"] = max(customized["volume"] * 0.7, 0.4)

        return customized

    def get_available_voices(self, language: str = "en") -> List[Dict[str, Any]]:
        """
        Get available voices for a specific language.

        Args:
            language: Language code

        Returns:
            List of available voice profiles
        """
        try:
            voices = []

            # Get language-specific profiles
            if language in self.language_profiles:
                lang_profiles = self.language_profiles[language]

                for voice_type, profile_key in lang_profiles.items():
                    if profile_key in self.voice_profiles:
                        profile = self.voice_profiles[profile_key].copy()
                        profile["voice_type"] = voice_type
                        profile["language"] = language
                        voices.append(profile)

            # Add default voices if no language-specific ones
            if not voices:
                for profile_key, profile in self.voice_profiles.items():
                    profile_copy = profile.copy()
                    profile_copy["voice_type"] = profile_key
                    profile_copy["language"] = language
                    voices.append(profile_copy)

            return voices

        except (ValueError, TypeError, KeyError) as e:
            logger.error("Error getting available voices: %s", e)
            return []

    def create_custom_voice(self, characteristics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a custom voice profile based on characteristics.

        Args:
            characteristics: Voice characteristics dictionary

        Returns:
            Custom voice profile
        """
        try:
            # Start with default profile
            custom_profile = {
                "gender": "female",
                "age_group": "normal",
                "speed": 1.0,
                "pitch": 1.0,
                "volume": 0.8,
                "description": "Custom voice",
            }

            # Update with provided characteristics
            for key, value in characteristics.items():
                if key in custom_profile:
                    custom_profile[key] = value

            # Validate the profile
            if self.validate_voice_profile(custom_profile):
                return custom_profile
            logger.warning("Invalid voice profile created, using defaults")
            return self.VOICE_PROFILES["female"]

        except (ValueError, TypeError, KeyError) as e:
            logger.error("Error creating custom voice: %s", e)
            return self.VOICE_PROFILES["female"]

    def optimize_for_language(
        self, voice_profile: Dict[str, Any], language: str
    ) -> Dict[str, Any]:
        """
        Optimize voice profile for specific language.

        Args:
            voice_profile: Base voice profile
            language: Target language code

        Returns:
            Optimized voice profile
        """
        try:
            optimized = voice_profile.copy()

            # Language-specific optimizations
            if language == "hi":  # Hindi
                optimized["speed"] = (
                    optimized["speed"] * 0.95
                )  # Slightly slower for Hindi
                optimized["pitch"] = optimized["pitch"] * 1.05  # Slightly higher pitch
            elif language == "bn":  # Bengali
                optimized["speed"] = optimized["speed"] * 0.9  # Slower for Bengali
                optimized["pitch"] = optimized["pitch"] * 1.1  # Higher pitch
            elif language == "te":  # Telugu
                optimized["speed"] = (
                    optimized["speed"] * 1.05
                )  # Slightly faster for Telugu
                optimized["pitch"] = optimized["pitch"] * 0.95  # Slightly lower pitch

            return optimized

        except (ValueError, TypeError, KeyError) as e:
            logger.error("Error optimizing voice for language: %s", e)
            return voice_profile

    # pylint: disable=too-many-return-statements
    def validate_voice_profile(self, profile: Dict[str, Any]) -> bool:
        """
        Validate voice profile parameters.

        Args:
            profile: Voice profile to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            required_keys = ["gender", "age_group", "speed", "pitch", "volume"]

            # Check required keys
            for key in required_keys:
                if key not in profile:
                    logger.error("Missing required key in voice profile: %s", key)
                    return False

            # Validate ranges
            if not 0.5 <= profile["speed"] <= 2.0:
                logger.error("Speed must be between 0.5 and 2.0")
                return False

            if not 0.5 <= profile["pitch"] <= 2.0:
                logger.error("Pitch must be between 0.5 and 2.0")
                return False

            if not 0.1 <= profile["volume"] <= 1.0:
                logger.error("Volume must be between 0.1 and 1.0")
                return False

            # Validate gender
            if profile["gender"] not in ["male", "female"]:
                logger.error("Gender must be 'male' or 'female'")
                return False

            # Validate age group
            valid_age_groups = [
                "child",
                "young",
                "normal",
                "elderly",
                "mysterious",
                "playful",
            ]
            if profile["age_group"] not in valid_age_groups:
                logger.error("Age group must be one of: %s", valid_age_groups)
                return False

            return True

        except (ValueError, TypeError, KeyError) as e:
            logger.error("Error validating voice profile: %s", e)
            return False

    def get_voice_summary(self, profile: Dict[str, Any]) -> str:
        """
        Generate a human-readable summary of the voice profile.

        Args:
            profile: Voice profile dictionary

        Returns:
            Voice summary string
        """
        try:
            gender = profile.get("gender", "unknown")
            age_group = profile.get("age_group", "normal")
            speed = profile.get("speed", 1.0)
            pitch = profile.get("pitch", 1.0)
            volume = profile.get("volume", 0.8)

            # Create a more descriptive summary
            if "description" in profile and profile["description"] != "Custom voice":
                return profile["description"]

            # Check if this is a custom voice profile
            if "description" in profile and profile["description"] == "Custom voice":
                return f"Custom {gender} voice"

            speed_desc = "fast" if speed > 1.2 else "slow" if speed < 0.8 else "normal"
            pitch_desc = "high" if pitch > 1.1 else "low" if pitch < 0.9 else "normal"
            volume_desc = (
                "loud" if volume > 0.9 else "quiet" if volume < 0.6 else "normal"
            )

            return (
                f"{gender} {age_group} voice with {speed_desc} speed, "
                f"{pitch_desc} pitch, and {volume_desc} volume"
            )

        except (ValueError, TypeError, KeyError) as e:
            logger.error("Error generating voice summary: %s", e)
            return "Unknown voice profile"


# Backward compatibility
VoiceCustomizer = AdvancedVoiceCustomizer
