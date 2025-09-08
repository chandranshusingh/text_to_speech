"""
XTTS Voice Customization System

Implements advanced voice customization for XTTS engine with natural language
voice description processing and parameter mapping.

Updated to integrate:
- SF-026: Natural Language Voice Parser
- SF-027: Voice Characteristic Mapping
- SF-028: Voice Template System

References:
- FDD-3.2: Voice Customization
- US-005: Natural Voice Description Processing
- TDD-5.0: Strategy Pattern for voice customization
"""

# Pylint justifications for this module:
# - too-many-lines (C0302): This module aggregates voice parsing, mapping, and
#   customization logic for the POC; splitting would add indirection and hinder
#   test discoverability in this phase.
# - too-many-instance-attributes (R0902): Configurable options and services are
#   stored on instances to enable dependency injection and testing.
# - too-few-public-methods (R0903): Data containers/strategies intentionally
#   expose minimal public API for clarity.
# - import-outside-toplevel (C0415): Optional dependencies are imported lazily
#   to keep startup light and tests fast without hard runtime deps.
# - unnecessary-pass (W0107): Some abstract base constructs may include pass;
#   acceptable for readability in this context.
# - broad-exception-caught (W0718): External NLP and mapping services can raise
#   heterogeneous exceptions; we handle broadly to keep API resilient.
# - logging-fstring-interpolation (W1203): Some f-strings retained for
#   readability in non-hot paths.
# - unused-variable (W0612): Certain intermediate values are kept for
#   diagnostics and future enhancements.
# - too-many-branches/statements (R0912/R0915): Complex parsing logic is kept
#   explicit for maintainability and testing.
# pylint: disable=C0302,R0902,R0903,C0415,W0107,W0718,W1203,W0612,R0912,R0915

import re
import logging
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from src.tts_storytelling.core.voice_parser import (
    AdvancedVoiceParser,
    VoiceCharacteristics,
    Gender as ParserGender,
    AgeGroup as ParserAgeGroup,
    EmotionalTone,
    VoiceStyle as ParserVoiceStyle,
)
from src.tts_storytelling.core.voice_mapping import (
    CrossEngineVoiceMappingService,
    TTSEngine,
)


class Gender(Enum):
    """Voice gender options."""

    MALE = "male"
    FEMALE = "female"
    NEUTRAL = "neutral"


class AgeGroup(Enum):
    """Voice age group categories."""

    CHILD = "child"  # 5-12 years
    YOUNG = "young"  # 13-25 years
    ADULT = "adult"  # 26-55 years
    ELDERLY = "elderly"  # 55+ years


class VoiceStyle(Enum):
    """Voice style categories."""

    NARRATOR = "narrator"
    STORYTELLER = "storyteller"
    CONVERSATIONAL = "conversational"
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    DRAMATIC = "dramatic"
    DEFAULT = "default"


@dataclass
class VoiceParameters:
    """Voice parameters for XTTS engine."""

    gender: Gender = Gender.NEUTRAL
    age_group: AgeGroup = AgeGroup.ADULT
    style: VoiceStyle = VoiceStyle.DEFAULT
    speed: float = 1.0  # 0.5 - 2.0
    pitch: float = 1.0  # 0.5 - 2.0
    volume: float = 0.8  # 0.1 - 1.0
    emotion: str = "neutral"
    language: str = "en"
    speaker_wav: Optional[str] = None
    confidence: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for XTTS engine."""
        return {
            "gender": self.gender.value,
            "age_group": self.age_group.value,
            "style": self.style.value,
            "speed": self.speed,
            "pitch": self.pitch,
            "volume": self.volume,
            "emotion": self.emotion,
            "language": self.language,
            "speaker_wav": self.speaker_wav,
            "confidence": self.confidence,
        }


class VoiceCustomizationStrategy(ABC):
    """
    Abstract strategy for voice customization.

    Implements Strategy Pattern for different voice processing approaches.
    """

    @abstractmethod
    def process_description(self, description: str) -> VoiceParameters:
        """Process natural language voice description."""
        pass


class XTTSVoiceCustomizer(VoiceCustomizationStrategy):
    """
    XTTS-specific voice customization implementation.

    Processes natural language voice descriptions and maps them to
    XTTS-compatible voice parameters.

    Features:
    - Natural language processing for voice descriptions
    - Gender, age, and style detection
    - Emotion and tone analysis
    - Confidence scoring for parameter mapping
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize voice customizer with advanced parser integration.

        Args:
            logger: Optional logger instance
        """
        try:
            from src.tts_storytelling.utils.logger import setup_logger

            if logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger
        except ImportError:
            # Fallback for testing environment
            self.logger = logger or logging.getLogger(__name__)

        # Initialize advanced voice parser (SF-026)
        self.voice_parser = AdvancedVoiceParser(
            confidence_threshold=0.7, logger=self.logger
        )
        
        # Initialize cross-engine voice mapping service (SF-027)
        self.voice_mapping_service = CrossEngineVoiceMappingService(
            logger=self.logger
        )

        # Initialize keyword mappings for fallback processing
        self._initialize_keyword_mappings()

        self.logger.info(
            "XTTS Voice Customizer initialized with advanced parser and mapping integration"
        )

    def _initialize_keyword_mappings(self) -> None:
        """Initialize keyword mappings for voice characteristic detection."""

        # Gender keywords
        self.gender_keywords = {
            Gender.MALE: [
                "male",
                "man",
                "masculine",
                "deep",
                "bass",
                "baritone",
                "masculine",
                "gentleman",
                "sir",
                "father",
                "dad",
                "boy",
            ],
            Gender.FEMALE: [
                "female",
                "woman",
                "feminine",
                "lady",
                "soprano",
                "alto",
                "feminine",
                "mother",
                "mom",
                "girl",
                "sister",
                "daughter",
            ],
            Gender.NEUTRAL: ["neutral", "androgynous", "unisex", "generic", "default"],
        }

        # Age group keywords
        self.age_keywords = {
            AgeGroup.CHILD: [
                "child",
                "kid",
                "young child",
                "little",
                "small",
                "tiny",
                "innocent",
                "playful",
                "childish",
                "juvenile",
            ],
            AgeGroup.YOUNG: [
                "young",
                "teenager",
                "teen",
                "youth",
                "adolescent",
                "energetic",
                "vibrant",
                "fresh",
                "youthful",
            ],
            AgeGroup.ADULT: [
                "adult",
                "mature",
                "middle-aged",
                "professional",
                "working",
                "confident",
                "experienced",
                "established",
            ],
            AgeGroup.ELDERLY: [
                "elderly",
                "old",
                "senior",
                "aged",
                "wise",
                "grandfather",
                "grandmother",
                "elder",
                "sage",
                "weathered",
                "ancient",
            ],
        }

        # Style keywords
        self.style_keywords = {
            VoiceStyle.NARRATOR: [
                "narrator",
                "narrating",
                "storytelling",
                "reading",
                "reciting",
                "documentary",
                "audiobook",
                "voice-over",
            ],
            VoiceStyle.STORYTELLER: [
                "storyteller",
                "story",
                "tale",
                "bedtime",
                "fairy tale",
                "mythical",
                "enchanting",
                "magical",
            ],
            VoiceStyle.CONVERSATIONAL: [
                "conversational",
                "casual",
                "friendly",
                "chat",
                "talk",
                "informal",
                "natural",
                "everyday",
            ],
            VoiceStyle.PROFESSIONAL: [
                "professional",
                "business",
                "formal",
                "corporate",
                "official",
                "authoritative",
                "serious",
                "executive",
            ],
            VoiceStyle.DRAMATIC: [
                "dramatic",
                "theatrical",
                "expressive",
                "emotional",
                "intense",
                "passionate",
                "dynamic",
                "powerful",
            ],
        }

        # Enhanced emotion keywords for storytelling
        self.emotion_keywords = {
            # Basic emotions
            "confident": [
                "confident",
                "assured",
                "certain",
                "bold",
                "strong",
                "determined",
            ],
            "gentle": [
                "gentle",
                "soft",
                "tender",
                "kind",
                "soothing",
                "calm",
                "caring",
            ],
            "friendly": [
                "friendly",
                "warm",
                "welcoming",
                "cheerful",
                "pleasant",
                "upbeat",
            ],
            "authoritative": [
                "authoritative",
                "commanding",
                "powerful",
                "dominant",
                "leader",
            ],
            "mysterious": [
                "mysterious",
                "enigmatic",
                "secretive",
                "cryptic",
                "shadowy",
            ],
            "wise": [
                "wise",
                "knowledgeable",
                "sagely",
                "learned",
                "insightful",
                "mentor",
            ],
            "energetic": ["energetic", "lively", "dynamic", "enthusiastic", "excited"],
            "peaceful": ["peaceful", "serene", "tranquil", "meditative", "relaxed"],
            # Storytelling-specific emotions
            "dramatic": [
                "dramatic",
                "intense",
                "passionate",
                "theatrical",
                "expressive",
            ],
            "romantic": ["romantic", "loving", "tender", "affectionate", "dreamy"],
            "adventurous": ["adventurous", "bold", "daring", "brave", "heroic"],
            "humorous": ["funny", "humorous", "comedic", "witty", "playful", "amusing"],
            "scary": ["scary", "frightening", "creepy", "sinister", "ominous", "dark"],
            "melancholic": ["sad", "melancholic", "sorrowful", "mournful", "wistful"],
            "excited": ["excited", "thrilled", "elated", "joyful", "ecstatic"],
            "angry": ["angry", "furious", "rage", "mad", "irritated", "fierce"],
            "surprised": ["surprised", "shocked", "amazed", "astonished", "stunned"],
            "nostalgic": ["nostalgic", "reminiscent", "sentimental", "reflective"],
        }

        # Genre-specific voice characteristics
        self.genre_keywords = {
            # Fiction genres
            "fantasy": ["fantasy", "magical", "mythical", "enchanted", "epic", "quest"],
            "scifi": [
                "science fiction",
                "sci-fi",
                "futuristic",
                "technological",
                "space",
            ],
            "horror": [
                "horror",
                "scary",
                "terrifying",
                "haunted",
                "supernatural",
                "ghost",
            ],
            "romance": ["romance", "love story", "romantic", "passionate", "heart"],
            "mystery": ["mystery", "detective", "crime", "investigation", "thriller"],
            "adventure": ["adventure", "action", "journey", "exploration", "quest"],
            "historical": ["historical", "period", "ancient", "medieval", "vintage"],
            "western": ["western", "cowboy", "frontier", "outlaw", "saloon"],
            # Non-fiction genres
            "educational": [
                "educational",
                "learning",
                "tutorial",
                "instruction",
                "academic",
            ],
            "documentary": ["documentary", "factual", "informative", "journalistic"],
            "news": ["news", "broadcast", "reporter", "anchor", "journalism"],
            "commercial": ["commercial", "advertisement", "marketing", "promotional"],
            "meditation": ["meditation", "mindfulness", "spiritual", "calming", "zen"],
            "children": ["children", "kids", "bedtime", "fairy tale", "nursery"],
            "podcast": ["podcast", "conversational", "interview", "discussion"],
            "audiobook": ["audiobook", "narrator", "reading", "literary"],
        }

    def process_description(self, description: str) -> VoiceParameters:
        """
        Process natural language voice description into voice parameters.

        Implements SF-026/US-005 requirements for natural voice description processing.
        Now uses advanced parser for enhanced accuracy and confidence scoring.

        Args:
            description: Natural language voice description

        Returns:
            VoiceParameters object with mapped characteristics
        """
        if not description or description.strip().lower() == "default":
            return VoiceParameters()

        # Use advanced parser if available (SF-026)
        if self.voice_parser:
            return self._process_with_advanced_parser(description)
        # Fallback to original processing
        return self._process_with_fallback_parser(description)

    def _process_with_advanced_parser(self, description: str) -> VoiceParameters:
        """
        Process description using the advanced voice parser (SF-026).

        Args:
            description: Natural language voice description

        Returns:
            VoiceParameters object with mapped characteristics
        """
        try:
            # Parse using advanced NLP parser
            characteristics = self.voice_parser.parse_voice_description(description)

            # Map parser results to voice parameters (SF-027)
            voice_params = self._map_characteristics_to_parameters(characteristics)

            # Log processing results
            self.logger.info(
                f"Processed voice description with advanced parser: "
                f"confidence={characteristics.overall_confidence:.2f}"
            )

            return voice_params

        except Exception as parse_error:
            self.logger.error(
                "Advanced parser failed: %s, falling back to basic parser", parse_error
            )
            return self._process_with_fallback_parser(description)

    def _map_characteristics_to_parameters(self, characteristics) -> VoiceParameters:
        """
        Map parsed voice characteristics to XTTS voice parameters (SF-027).

        Implements Voice Characteristic Mapping with cross-engine compatibility.

        Args:
            characteristics: VoiceCharacteristics from advanced parser

        Returns:
            VoiceParameters object for XTTS engine
        """
        # Map gender from parser to voice customizer enum
        gender_mapping = {
            "male": Gender.MALE,
            "female": Gender.FEMALE,
            "child": Gender.NEUTRAL,  # Map child to neutral for XTTS
            "neutral": Gender.NEUTRAL,
        }

        # Map age group from parser to voice customizer enum
        age_mapping = {
            "child": AgeGroup.CHILD,
            "young": AgeGroup.YOUNG,
            "adult": AgeGroup.ADULT,
            "elderly": AgeGroup.ELDERLY,
        }

        # Map voice style from parser to voice customizer enum
        style_mapping = {
            "narrator": VoiceStyle.NARRATOR,
            "character": VoiceStyle.DRAMATIC,
            "professional": VoiceStyle.PROFESSIONAL,
            "conversational": VoiceStyle.CONVERSATIONAL,
            "storyteller": VoiceStyle.STORYTELLER,
            "announcer": VoiceStyle.PROFESSIONAL,
        }

        # Extract mapped values with fallbacks
        gender = gender_mapping.get(characteristics.gender.value, Gender.NEUTRAL)
        age_group = age_mapping.get(characteristics.age_group.value, AgeGroup.ADULT)
        style = style_mapping.get(
            characteristics.voice_style.value, VoiceStyle.CONVERSATIONAL
        )

        # Calculate prosodic parameters based on characteristics
        pitch_adjustment = self._calculate_pitch_adjustment(
            gender, age_group, characteristics.emotional_tone.value
        )
        speed_adjustment = self._calculate_speed_adjustment(
            style, characteristics.emotional_tone.value
        )
        volume_adjustment = self._calculate_volume_adjustment(
            characteristics.emotional_tone.value, style
        )

        # Calculate overall confidence based on parser confidence
        overall_confidence = characteristics.overall_confidence

        return VoiceParameters(
            gender=gender,
            age_group=age_group,
            style=style,
            pitch=pitch_adjustment,
            speed=speed_adjustment,
            volume=volume_adjustment,
            emotion=characteristics.emotional_tone.value,
            confidence=overall_confidence,
        )

    def _calculate_pitch_adjustment(
        self, gender: Gender, age_group: AgeGroup, emotion: str
    ) -> float:
        """Calculate pitch adjustment based on characteristics."""
        pitch = 1.0  # Neutral pitch

        # Gender-based adjustments
        if gender == Gender.MALE:
            pitch *= 0.85  # Lower pitch for male voices
        elif gender == Gender.FEMALE:
            pitch *= 1.15  # Higher pitch for female voices

        # Age-based adjustments
        if age_group == AgeGroup.CHILD:
            pitch *= 1.3  # Much higher pitch for children
        elif age_group == AgeGroup.ELDERLY:
            pitch *= 0.9  # Slightly lower pitch for elderly
        elif age_group == AgeGroup.YOUNG:
            pitch *= 1.05  # Slightly higher pitch for young adults

        # Emotion-based adjustments
        emotion_pitch_adjustments = {
            "happy": 1.1,
            "excited": 1.15,
            "angry": 0.9,
            "sad": 0.85,
            "calm": 0.95,
            "confident": 1.0,
            "gentle": 1.05,
            "mysterious": 0.9,
        }
        pitch *= emotion_pitch_adjustments.get(emotion, 1.0)

        # Ensure pitch stays within reasonable bounds
        return max(0.5, min(2.0, pitch))

    def _calculate_speed_adjustment(self, style: VoiceStyle, emotion: str) -> float:
        """Calculate speed adjustment based on characteristics."""
        speed = 1.0  # Neutral speed

        # Style-based adjustments
        style_speed_adjustments = {
            VoiceStyle.NARRATOR: 0.9,  # Slower for clarity
            VoiceStyle.STORYTELLER: 0.85,  # Slower for engagement
            VoiceStyle.PROFESSIONAL: 0.95,  # Slightly slower for authority
            VoiceStyle.CONVERSATIONAL: 1.0,  # Normal speed
            VoiceStyle.CASUAL: 1.1,  # Faster for informality
        }
        speed *= style_speed_adjustments.get(style, 1.0)

        # Emotion-based adjustments
        emotion_speed_adjustments = {
            "excited": 1.2,
            "angry": 1.1,
            "calm": 0.85,
            "gentle": 0.9,
            "confident": 1.0,
            "sad": 0.8,
            "mysterious": 0.85,
        }
        speed *= emotion_speed_adjustments.get(emotion, 1.0)

        # Ensure speed stays within reasonable bounds
        return max(0.5, min(2.0, speed))

    def _calculate_volume_adjustment(self, emotion: str, style: VoiceStyle) -> float:
        """Calculate volume adjustment based on characteristics."""
        volume = 0.8  # Standard volume

        # Emotion-based adjustments
        emotion_volume_adjustments = {
            "angry": 0.9,
            "excited": 0.85,
            "confident": 0.8,
            "gentle": 0.7,
            "calm": 0.75,
            "sad": 0.7,
            "mysterious": 0.6,
        }
        volume *= emotion_volume_adjustments.get(emotion, 1.0)

        # Style-based adjustments
        if style == VoiceStyle.PROFESSIONAL:
            volume *= 0.9  # Controlled volume

        # Ensure volume stays within bounds
        return max(0.1, min(1.0, volume))

    def get_cross_engine_parameters(
        self, description: str, target_engines: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get voice parameters for multiple TTS engines (SF-027).

        Implements cross-engine compatibility by mapping voice characteristics
        to multiple engine parameter sets.

        Args:
            description: Natural language voice description
            target_engines: List of target engine names (default: all supported)

        Returns:
            Dict mapping engine names to their parameter sets
        """
        if not self.voice_mapping_service:
            self.logger.warning("Voice mapping service not available")
            return {}

        try:
            # Parse voice characteristics first
            if self.voice_parser:
                characteristics = self.voice_parser.parse_voice_description(description)
            else:
                self.logger.warning("Using fallback parsing for cross-engine mapping")
                # Convert fallback result to characteristics format
                fallback_params = self._process_with_fallback_parser(description)
                # Create mock characteristics for mapping service
                characteristics = self._create_mock_characteristics(
                    fallback_params, description
                )

            # Determine target engines
            if target_engines is None:
                available_engines = [TTSEngine.XTTS, TTSEngine.COQUI]
            else:
                # Map string names to engine enums
                engine_mapping = {
                    "xtts": TTSEngine.XTTS,
                    "coqui": TTSEngine.COQUI,
                    "bark": TTSEngine.BARK if hasattr(TTSEngine, "BARK") else None,
                    "tortoise": TTSEngine.TORTOISE
                    if hasattr(TTSEngine, "TORTOISE")
                    else None,
                }
                available_engines = [
                    engine_mapping[name]
                    for name in target_engines
                    if name in engine_mapping and engine_mapping[name] is not None
                ]

            # Map to multiple engines
            engine_parameters = self.voice_mapping_service.map_to_multiple_engines(
                characteristics, available_engines
            )

            # Convert to dictionary format for external use
            result = {}
            for engine, param_set in engine_parameters.items():
                result[engine.value] = {
                    "parameters": param_set.get_engine_config(),
                    "confidence": param_set.confidence,
                    "metadata": param_set.metadata,
                }

            # Add cross-engine compatibility analysis
            compatibility = self.voice_mapping_service.get_cross_engine_compatibility(
                characteristics
            )
            result["compatibility_analysis"] = compatibility

            self.logger.info(f"Generated parameters for {len(result)-1} engines")
            return result

        except Exception as mapping_error:
            self.logger.error(
                f"Failed to generate cross-engine parameters: {mapping_error}"
            )
            return {}

    def _create_mock_characteristics(self, voice_params, description: str):
        """Create mock characteristics from fallback parameters for mapping service."""
        if not VoiceCharacteristics:
            return None

        # Map voice parameters back to characteristics format
        try:
            from src.tts_storytelling.core.voice_parser import (
                Gender as ParserGender,
                AgeGroup as ParserAgeGroup,
                EmotionalTone,
                VoiceStyle as ParserVoiceStyle,
            )

            # Map enums between systems
            gender_mapping = {
                Gender.MALE: ParserGender.MALE,
                Gender.FEMALE: ParserGender.FEMALE,
                Gender.NEUTRAL: ParserGender.NEUTRAL,
            }

            age_mapping = {
                AgeGroup.CHILD: ParserAgeGroup.CHILD,
                AgeGroup.YOUNG: ParserAgeGroup.YOUNG,
                AgeGroup.ADULT: ParserAgeGroup.ADULT,
                AgeGroup.ELDERLY: ParserAgeGroup.ELDERLY,
            }

            style_mapping = {
                VoiceStyle.NARRATOR: ParserVoiceStyle.NARRATOR,
                VoiceStyle.STORYTELLER: ParserVoiceStyle.STORYTELLER,
                VoiceStyle.CONVERSATIONAL: ParserVoiceStyle.CONVERSATIONAL,
                VoiceStyle.PROFESSIONAL: ParserVoiceStyle.PROFESSIONAL,
                VoiceStyle.CASUAL: ParserVoiceStyle.CONVERSATIONAL,
            }

            return VoiceCharacteristics(
                gender=gender_mapping.get(voice_params.gender, ParserGender.NEUTRAL),
                age_group=age_mapping.get(voice_params.age_group, ParserAgeGroup.ADULT),
                emotional_tone=EmotionalTone.NEUTRAL,  # Default
                voice_style=style_mapping.get(
                    voice_params.style, ParserVoiceStyle.CONVERSATIONAL
                ),
                confidence_scores={
                    "gender": voice_params.confidence,
                    "age_group": voice_params.confidence,
                    "emotional_tone": 0.5,
                    "voice_style": voice_params.confidence,
                },
                overall_confidence=voice_params.confidence,
                suggestions=[],
                source_description=description,
            )
        except Exception as build_error:
            self.logger.error(
                f"Failed to create mock characteristics: {build_error}"
            )
            return None

    def _process_with_fallback_parser(self, description: str) -> VoiceParameters:
        """
        Process description using fallback keyword-based parsing.
        Now includes voice template ID recognition.

        Args:
            description: Natural language voice description

        Returns:
            VoiceParameters object with mapped characteristics
        """
        # Check if this is a voice template ID first
        template_params = self._extract_from_template_id(description)
        if template_params:
            self.logger.info(f"Recognized voice template ID: {description}")
            return template_params

        # Clean and normalize description
        normalized_desc = self._normalize_description(description)

        # Extract voice characteristics using original method
        gender, gender_confidence = self._extract_gender(normalized_desc)
        age_group, age_confidence = self._extract_age_group(normalized_desc)
        style, style_confidence = self._extract_style(normalized_desc)
        emotion, emotion_confidence = self._extract_emotion(normalized_desc)

        # Calculate overall confidence
        overall_confidence = (
            gender_confidence + age_confidence + style_confidence + emotion_confidence
        ) / 4

        # Create voice parameters
        voice_params = VoiceParameters(
            gender=gender,
            age_group=age_group,
            style=style,
            emotion=emotion,
            confidence=overall_confidence,
        )

        # Apply parameter adjustments based on characteristics
        self._apply_parameter_adjustments(voice_params, normalized_desc)

        self.logger.debug(
            f"Processed voice description: '{description}' -> "
            f"Gender: {gender.value}, Age: {age_group.value}, "
            f"Style: {style.value}, Confidence: {overall_confidence:.2f}"
        )

        return voice_params

    def _extract_from_template_id(self, description: str) -> Optional[VoiceParameters]:
        """
        Extract voice parameters from voice template ID.
        
        Args:
            description: Voice template ID (e.g., 'young_female_narrator')
            
        Returns:
            VoiceParameters if template ID is recognized, None otherwise
        """
        try:
            # Import voice mapper to get template characteristics
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
            from config.voice_sample_mapping_config import voice_mapper
            
            # Get characteristics for the template ID
            characteristics = voice_mapper.get_voice_characteristics(description.strip())
            
            if characteristics:
                # Map characteristics to VoiceParameters
                gender_mapping = {
                    "male": Gender.MALE,
                    "female": Gender.FEMALE,
                    "neutral": Gender.NEUTRAL,
                }
                
                age_mapping = {
                    "child": AgeGroup.CHILD,
                    "young": AgeGroup.YOUNG,
                    "adult": AgeGroup.ADULT,
                    "elderly": AgeGroup.ELDERLY,
                }
                
                style_mapping = {
                    "narrator": VoiceStyle.NARRATOR,
                    "storyteller": VoiceStyle.STORYTELLER,
                    "conversational": VoiceStyle.CONVERSATIONAL,
                    "professional": VoiceStyle.PROFESSIONAL,
                    "dramatic": VoiceStyle.DRAMATIC,
                    "casual": VoiceStyle.CASUAL,
                }
                
                # Extract and map values
                gender = gender_mapping.get(characteristics.get("gender", "neutral"), Gender.NEUTRAL)
                age_group = age_mapping.get(characteristics.get("age_group", "adult"), AgeGroup.ADULT)
                style = style_mapping.get(characteristics.get("style", "conversational"), VoiceStyle.CONVERSATIONAL)
                emotion = characteristics.get("emotion", "neutral")
                
                # Calculate prosodic parameters
                pitch = self._calculate_pitch_adjustment(gender, age_group, emotion)
                # Use template speed if provided, otherwise calculate
                speed = characteristics.get("speed", self._calculate_speed_adjustment(style, emotion))
                volume = self._calculate_volume_adjustment(emotion, style)
                
                return VoiceParameters(
                    gender=gender,
                    age_group=age_group,
                    style=style,
                    emotion=emotion,
                    pitch=pitch,
                    speed=speed,
                    volume=volume,
                    confidence=1.0  # High confidence for exact template match
                )
                
        except Exception as e:
            self.logger.debug(f"Failed to extract from template ID '{description}': {e}")
            
        return None

    def _normalize_description(self, description: str) -> str:
        """Normalize description for consistent processing."""
        # Convert to lowercase and remove extra whitespace
        normalized = re.sub(r"\s+", " ", description.lower().strip())

        # Remove punctuation except hyphens
        normalized = re.sub(r"[^\w\s\-]", " ", normalized)

        return normalized

    def _extract_gender(self, description: str) -> Tuple[Gender, float]:
        """Extract gender from description with confidence score."""
        gender_scores = {}

        for gender, keywords in self.gender_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in description:
                    score += 1
            gender_scores[gender] = score

        # Find best match
        best_gender = max(gender_scores, key=lambda k: gender_scores[k])
        max_score = gender_scores[best_gender]

        # Calculate confidence (normalize by total possible matches)
        total_keywords = sum(
            len(keywords) for keywords in self.gender_keywords.values()
        )
        confidence = min(max_score / 3, 1.0)  # Cap at 1.0, normalize by 3 keywords

        # Default to neutral if no clear match
        if max_score == 0:
            return Gender.NEUTRAL, 0.5

        return best_gender, confidence

    def _extract_age_group(self, description: str) -> Tuple[AgeGroup, float]:
        """Extract age group from description with confidence score."""
        age_scores = {}

        for age_group, keywords in self.age_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in description:
                    score += 1
            age_scores[age_group] = score

        # Find best match
        best_age = max(age_scores, key=lambda k: age_scores[k])
        max_score = age_scores[best_age]

        # Calculate confidence
        confidence = min(max_score / 2, 1.0)  # Normalize by 2 keywords

        # Default to adult if no clear match
        if max_score == 0:
            return AgeGroup.ADULT, 0.5

        return best_age, confidence

    def _extract_style(self, description: str) -> Tuple[VoiceStyle, float]:
        """Extract voice style from description with confidence score."""
        style_scores = {}

        for style, keywords in self.style_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in description:
                    score += 1
            style_scores[style] = score

        # Find best match
        best_style = max(style_scores, key=lambda k: style_scores[k])
        max_score = style_scores[best_style]

        # Calculate confidence
        confidence = min(max_score / 2, 1.0)  # Normalize by 2 keywords

        # Default to default style if no clear match
        if max_score == 0:
            return VoiceStyle.DEFAULT, 0.5

        return best_style, confidence

    def _extract_emotion(self, description: str) -> Tuple[str, float]:
        """Extract emotion from description with confidence score."""
        emotion_scores = {}

        for emotion, keywords in self.emotion_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in description:
                    score += 1
            emotion_scores[emotion] = score

        # Find best match
        if emotion_scores:
            best_emotion = max(emotion_scores, key=lambda k: emotion_scores[k])
            max_score = emotion_scores[best_emotion]

            if max_score > 0:
                confidence = min(max_score / 2, 1.0)
                return best_emotion, confidence

        # Default to neutral emotion
        return "neutral", 0.5

    def _apply_parameter_adjustments(
        self, params: VoiceParameters, description: str
    ) -> None:
        """Apply fine-tuned parameter adjustments based on description, emotion, and genre."""

        description_lower = description.lower()

        # Adjust speed based on style, age, emotion, and genre
        if params.style == VoiceStyle.DRAMATIC:
            params.speed *= 0.9  # Slightly slower for dramatic effect
        elif params.age_group == AgeGroup.ELDERLY:
            params.speed *= 0.85  # Slower for elderly voices
        elif params.age_group == AgeGroup.CHILD:
            params.speed *= 1.1  # Faster for child voices

        # Emotion-based speed adjustments
        if any(
            word in description_lower
            for word in self.emotion_keywords.get("excited", [])
        ):
            params.speed *= 1.15  # Faster for excited emotions
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("peaceful", [])
        ):
            params.speed *= 0.9  # Slower for peaceful emotions
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("dramatic", [])
        ):
            params.speed *= 0.85  # Slower for dramatic emphasis
        elif any(
            word in description_lower for word in self.emotion_keywords.get("scary", [])
        ):
            params.speed *= 0.8  # Slower for scary, suspenseful effect

        # Style-based speed adjustments (storytelling-specific fix)
        if any(word in description_lower for word in ["storyteller", "story", "tale", "narrative"]):
            params.speed *= 0.85  # Slower for storytelling - better pacing
            self.logger.info(f"Applied storyteller speed adjustment: {params.speed:.2f}")
        
        # Genre-based speed adjustments
        if any(
            word in description_lower for word in self.genre_keywords.get("horror", [])
        ):
            params.speed *= 0.8  # Slower for horror atmosphere
        elif any(
            word in description_lower for word in self.genre_keywords.get("action", [])
        ):
            params.speed *= 1.1  # Faster for action scenes
        elif any(
            word in description_lower
            for word in self.genre_keywords.get("meditation", [])
        ):
            params.speed *= 0.75  # Much slower for meditation
        elif any(
            word in description_lower
            for word in self.genre_keywords.get("children", [])
        ):
            params.speed *= 1.05  # Slightly faster for children's content

        # Adjust pitch based on gender, age, emotion, and genre
        if params.gender == Gender.MALE:
            params.pitch *= 0.85  # Lower pitch for male voices
        elif params.gender == Gender.FEMALE:
            params.pitch *= 1.15  # Higher pitch for female voices

        if params.age_group == AgeGroup.CHILD:
            params.pitch *= 1.2  # Higher pitch for child voices
        elif params.age_group == AgeGroup.ELDERLY:
            params.pitch *= 0.95  # Slightly lower pitch for elderly

        # Emotion-based pitch adjustments
        if any(
            word in description_lower
            for word in self.emotion_keywords.get("excited", [])
        ):
            params.pitch *= 1.1  # Higher pitch for excitement
        elif any(
            word in description_lower for word in self.emotion_keywords.get("scary", [])
        ):
            params.pitch *= 0.9  # Lower pitch for scary effect
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("romantic", [])
        ):
            params.pitch *= 1.05  # Slightly higher for romantic tone
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("authoritative", [])
        ):
            params.pitch *= 0.9  # Lower pitch for authority

        # Genre-based pitch adjustments
        if any(
            word in description_lower for word in self.genre_keywords.get("horror", [])
        ):
            params.pitch *= 0.85  # Lower pitch for horror
        elif any(
            word in description_lower
            for word in self.genre_keywords.get("children", [])
        ):
            params.pitch *= 1.15  # Higher pitch for children's content
        elif any(
            word in description_lower
            for word in self.genre_keywords.get("commercial", [])
        ):
            params.pitch *= 1.05  # Slightly higher for commercial appeal

        # Adjust volume based on style, emotion, and genre
        if params.style == VoiceStyle.PROFESSIONAL:
            params.volume = 0.85  # Professional, controlled volume
        elif "loud" in description_lower or "strong" in description_lower:
            params.volume = min(params.volume * 1.1, 1.0)
        elif "soft" in description_lower or "quiet" in description_lower:
            params.volume = max(params.volume * 0.8, 0.1)

        # Emotion-based volume adjustments
        if any(
            word in description_lower
            for word in self.emotion_keywords.get("energetic", [])
        ):
            params.volume = min(params.volume * 1.1, 1.0)  # Louder for energetic
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("gentle", [])
        ):
            params.volume = max(params.volume * 0.8, 0.3)  # Softer for gentle
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("authoritative", [])
        ):
            params.volume = min(params.volume * 1.05, 0.95)  # Controlled authority
        elif any(
            word in description_lower
            for word in self.emotion_keywords.get("mysterious", [])
        ):
            params.volume = max(params.volume * 0.85, 0.4)  # Quieter for mystery

        # Genre-based volume adjustments
        if any(
            word in description_lower
            for word in self.genre_keywords.get("meditation", [])
        ):
            params.volume = max(params.volume * 0.7, 0.3)  # Quiet for meditation
        elif any(
            word in description_lower
            for word in self.genre_keywords.get("commercial", [])
        ):
            params.volume = min(params.volume * 1.1, 0.9)  # Clear for commercials
        elif any(
            word in description_lower
            for word in self.genre_keywords.get("children", [])
        ):
            params.volume = min(
                params.volume * 1.05, 0.85
            )  # Clear but not overwhelming

        # Ensure parameters are within valid ranges
        params.speed = max(0.5, min(2.0, params.speed))
        params.pitch = max(0.5, min(2.0, params.pitch))
        params.volume = max(0.1, min(1.0, params.volume))

    def get_voice_suggestions(self, description: str) -> List[Dict[str, Any]]:
        """
        Get voice suggestions based on partial description.

        Args:
            description: Partial or ambiguous voice description

        Returns:
            List of suggested voice configurations
        """
        suggestions = []

        # Process current description
        current_params = self.process_description(description)

        # Generate variations based on common combinations
        base_suggestions = [
            {"gender": "male", "age": "adult", "style": "narrator"},
            {"gender": "female", "age": "adult", "style": "storyteller"},
            {"gender": "male", "age": "elderly", "style": "wise"},
            {"gender": "female", "age": "young", "style": "friendly"},
            {"gender": "neutral", "age": "adult", "style": "professional"},
        ]

        for suggestion in base_suggestions:
            suggested_params = VoiceParameters(
                gender=Gender(suggestion["gender"]),
                age_group=AgeGroup(suggestion["age"]),
                style=VoiceStyle(suggestion["style"]),
            )

            suggestions.append(
                {
                    "description": self._generate_description(suggested_params),
                    "parameters": suggested_params.to_dict(),
                    "confidence": 0.8,
                }
            )

        return suggestions[:3]  # Return top 3 suggestions

    def _extract_genre(self, description: str) -> Optional[str]:
        """
        Extract genre information from voice description.

        Args:
            description: Voice description text

        Returns:
            Detected genre or None
        """
        description_lower = description.lower()

        for genre, keywords in self.genre_keywords.items():
            for keyword in keywords:
                if keyword in description_lower:
                    self.logger.debug(
                        "Detected genre '%s' from keyword '%s'", genre, keyword
                    )
                    return genre

        return None

    def _generate_description(self, params: VoiceParameters) -> str:
        """Generate human-readable description from parameters."""
        parts = []

        if params.age_group != AgeGroup.ADULT:
            parts.append(params.age_group.value)

        if params.gender != Gender.NEUTRAL:
            parts.append(params.gender.value)

        if params.style != VoiceStyle.DEFAULT:
            parts.append(params.style.value)

        if params.emotion != "neutral":
            parts.append(params.emotion)

        return " ".join(parts) if parts else "default voice"

    def parse_voice_description_dict(self, description: str) -> Dict[str, Any]:
        """
        Parse voice description and return dictionary for compatibility.
        
        Args:
            description: Natural language voice description
            
        Returns:
            Dictionary with voice parameters
        """
        try:
            # Get VoiceCharacteristics object
            voice_chars = self.parse_voice_description(description)
            
            # Also get VoiceParameters with applied adjustments
            voice_params = self._map_characteristics_to_parameters(voice_chars)
            
            # Convert to dictionary with actual adjusted parameters
            return {
                'gender': voice_chars.gender.value if hasattr(voice_chars.gender, 'value') else str(voice_chars.gender),
                'age_group': voice_chars.age_group.value if hasattr(voice_chars.age_group, 'value') else str(voice_chars.age_group),
                'style': voice_chars.voice_style.value if hasattr(voice_chars.voice_style, 'value') else str(voice_chars.voice_style),
                'emotion': voice_chars.emotional_tone.value if hasattr(voice_chars.emotional_tone, 'value') else str(voice_chars.emotional_tone),
                'confidence': voice_chars.overall_confidence,
                'speed': voice_params.speed,  # Use actual adjusted speed
                'pitch': voice_params.pitch,  # Use actual adjusted pitch
                'volume': voice_params.volume,  # Use actual adjusted volume
                'language': 'en',
                'speaker_wav': None
            }
        except Exception as e:
            self.logger.error(f"Error converting voice description to dict: {e}")
            # Return default values
            return {
                'gender': 'neutral',
                'age_group': 'adult',
                'style': 'default',
                'emotion': 'neutral',
                'confidence': 0.0,
                'speed': 1.0,
                'pitch': 1.0,
                'volume': 0.8,
                'language': 'en',
                'speaker_wav': None
            }

    def parse_voice_description(self, description: str) -> VoiceCharacteristics:
        """
        Parse voice description and return VoiceCharacteristics object.
        
        This method bridges the gap between the existing process_description method
        and the expected VoiceCharacteristics return type for US-005 acceptance criteria.
        
        Args:
            description: Natural language voice description
            
        Returns:
            VoiceCharacteristics object with parsed attributes
        """
        try:
            # Use existing advanced parser if available
            if hasattr(self, 'voice_parser') and self.voice_parser:
                return self.voice_parser.parse_voice_description(description)

            # Fallback: use existing process_description and convert to VoiceCharacteristics
            voice_params = self.process_description(description)

            # Create VoiceCharacteristics from VoiceParameters

            # Map local enums to parser enums
            if voice_params.gender == Gender.MALE:
                parser_gender = ParserGender.MALE
            elif voice_params.gender == Gender.FEMALE:
                parser_gender = ParserGender.FEMALE
            else:
                parser_gender = ParserGender.NEUTRAL

            if voice_params.age_group == AgeGroup.CHILD:
                parser_age = ParserAgeGroup.CHILD
            elif voice_params.age_group == AgeGroup.YOUNG:
                parser_age = ParserAgeGroup.YOUNG
            elif voice_params.age_group == AgeGroup.ELDERLY:
                parser_age = ParserAgeGroup.ELDERLY
            else:
                parser_age = ParserAgeGroup.ADULT

            if voice_params.style == VoiceStyle.NARRATOR:
                parser_style = ParserVoiceStyle.NARRATOR
            elif voice_params.style == VoiceStyle.STORYTELLER:
                parser_style = ParserVoiceStyle.STORYTELLER
            elif voice_params.style == VoiceStyle.PROFESSIONAL:
                parser_style = ParserVoiceStyle.PROFESSIONAL
            elif voice_params.style == VoiceStyle.DRAMATIC:
                parser_style = ParserVoiceStyle.CHARACTER
            else:
                parser_style = ParserVoiceStyle.CONVERSATIONAL

            # Map VoiceParameters to VoiceCharacteristics
            emotion_tone = (EmotionalTone.CONFIDENT if voice_params.emotion == "confident"
                           else EmotionalTone.NEUTRAL)

            characteristics = VoiceCharacteristics(
                gender=parser_gender,
                age_group=parser_age,
                emotional_tone=emotion_tone,
                voice_style=parser_style,
                source_description=description,
                overall_confidence=0.8,  # Default confidence for fallback
                confidence_scores={
                    'gender': 0.8,
                    'age_group': 0.8,
                    'emotional_tone': 0.7,
                    'voice_style': 0.8
                },
                suggestions=[],
                processing_notes=["Processed using fallback parser"]
            )

            return characteristics
        except Exception as error:
            self.logger.error("Voice description parsing failed: %s", str(error))
            # Return minimal characteristics with low confidence
            return VoiceCharacteristics(
                gender=ParserGender.NEUTRAL,
                age_group=ParserAgeGroup.ADULT,
                emotional_tone=EmotionalTone.NEUTRAL,
                voice_style=ParserVoiceStyle.CONVERSATIONAL,
                source_description=description,
                overall_confidence=0.0,
                confidence_scores={},
                suggestions=["Please provide a more detailed voice description"],
                processing_notes=[f"Parsing failed: {str(error)}"]
            )

    def create_voice_profile_from_description(self, description: str) -> Dict[str, Any]:
        """
        Create a voice profile from natural language description.
        
        This method creates a complete voice profile that can be used
        for speech generation, fulfilling US-005 acceptance criteria.
        
        Args:
            description: Natural language voice description
            
        Returns:
            Dictionary containing voice profile with ID and parameters
        """
        try:
            # Parse the voice description
            characteristics = self.parse_voice_description(description)

            # Convert characteristics to voice parameters
            voice_params = self._map_characteristics_to_parameters(characteristics)

            # Generate unique profile ID
            import uuid
            profile_id = str(uuid.uuid4())

            # Create voice profile
            has_to_dict = hasattr(characteristics, 'to_dict')
            has_confidence = hasattr(characteristics, 'overall_confidence')

            voice_profile = {
                'id': profile_id,
                'description': description,
                'characteristics': characteristics.to_dict() if has_to_dict else {},
                'parameters': voice_params.to_dict(),
                'confidence': characteristics.overall_confidence if has_confidence else 0.8,
                'created_at': time.time(),
                'engine': 'xtts'
            }

            self.logger.info("Created voice profile %s from description: %s",
                           profile_id, description)
            return voice_profile

        except Exception as error:
            self.logger.error("Voice profile creation failed: %s", str(error))
            # Return basic profile with error information
            import uuid
            return {
                'id': str(uuid.uuid4()),
                'description': description,
                'characteristics': {},
                'parameters': VoiceParameters().to_dict(),
                'confidence': 0.0,
                'created_at': time.time(),
                'engine': 'xtts',
                'error': str(error)
            }


# Create alias for backward compatibility and test expectations
VoiceCustomizer = XTTSVoiceCustomizer
