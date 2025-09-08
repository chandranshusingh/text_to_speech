"""
Natural Language Voice Parser

Implements SF-026: Natural Language Voice Parser with NLP-based voice description
analysis and parameter extraction following TDD principles.

References:
- SF-026: Natural Language Voice Parser
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from abc import ABC, abstractmethod

try:
    from src.tts_storytelling.utils.logger import setup_logger
    from src.tts_storytelling.utils.config_manager import TTSConfiguration
except ImportError:
    # Fallback for testing environment
    setup_logger = None
    TTSConfiguration = None


class Gender(Enum):
    """Gender enumeration for voice characteristics."""

    MALE = "male"
    FEMALE = "female"
    CHILD = "child"
    NEUTRAL = "neutral"


class AgeGroup(Enum):
    """Age group enumeration for voice characteristics."""

    CHILD = "child"
    YOUNG = "young"
    ADULT = "adult"
    ELDERLY = "elderly"


class EmotionalTone(Enum):
    """Emotional tone enumeration for voice characteristics."""

    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    EXCITED = "excited"
    CALM = "calm"
    CONFIDENT = "confident"
    GENTLE = "gentle"
    MYSTERIOUS = "mysterious"
    DRAMATIC = "dramatic"


class VoiceStyle(Enum):
    """Voice style enumeration for voice characteristics."""

    NARRATOR = "narrator"
    CHARACTER = "character"
    PROFESSIONAL = "professional"
    CONVERSATIONAL = "conversational"
    STORYTELLER = "storyteller"
    ANNOUNCER = "announcer"


@dataclass
class ExtractionResult:
    """Result of characteristic extraction."""

    value: Any
    confidence: float
    source_text: str
    alternatives: List[Tuple[Any, float]] = None

    def __post_init__(self):
        """Initialize alternatives if not provided."""
        if self.alternatives is None:
            self.alternatives = []


@dataclass
class VoiceCharacteristics:
    """Complete voice characteristics with confidence scores."""

    gender: Gender
    age_group: AgeGroup
    emotional_tone: EmotionalTone
    voice_style: VoiceStyle
    confidence_scores: Dict[str, float]
    overall_confidence: float
    suggestions: List[str]
    source_description: str
    processing_notes: List[str] = None

    def __post_init__(self):
        """Initialize processing notes if not provided."""
        if self.processing_notes is None:
            self.processing_notes = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "gender": self.gender.value,
            "age_group": self.age_group.value,
            "emotional_tone": self.emotional_tone.value,
            "voice_style": self.voice_style.value,
            "confidence_scores": self.confidence_scores,
            "overall_confidence": self.overall_confidence,
            "suggestions": self.suggestions,
            "source_description": self.source_description,
            "processing_notes": self.processing_notes,
        }


class CharacteristicExtractor(ABC):
    """Abstract base class for characteristic extractors."""

    @abstractmethod
    def extract(self, text: str) -> ExtractionResult:
        """Extract characteristic from text."""
        pass


class GenderExtractor(CharacteristicExtractor):
    """
    Gender characteristic extractor.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on gender detection from voice descriptions.
    """

    def __init__(self):
        """Initialize gender extractor with keyword mappings."""
        self.gender_keywords = {
            Gender.MALE: [
                "male",
                "man",
                "masculine",
                "boy",
                "gentleman",
                "father",
                "dad",
                "brother",
                "uncle",
                "grandfather",
                "husband",
                "sir",
                "deep voice",
                "bass",
                "baritone",
                "masculine voice",
                "manly",
                "rugged",
            ],
            Gender.FEMALE: [
                "female",
                "woman",
                "feminine",
                "girl",
                "lady",
                "mother",
                "mom",
                "sister",
                "aunt",
                "grandmother",
                "wife",
                "madam",
                "soprano",
                "alto",
                "feminine voice",
                "sweet voice",
                "melodic",
                "graceful",
            ],
            Gender.CHILD: [
                "child",
                "kid",
                "young",
                "little",
                "small",
                "tiny",
                "high voice",
                "squeaky",
                "childish",
                "innocent",
                "playful",
                "youthful",
            ],
            Gender.NEUTRAL: [
                "neutral",
                "androgynous",
                "unisex",
                "generic",
                "balanced",
                "middle",
                "moderate",
                "ambiguous",
            ],
        }

        # Weight multipliers for different types of keywords
        self.keyword_weights = {
            "direct": 1.0,  # Direct gender mentions
            "voice_quality": 0.8,  # Voice quality descriptors
            "personality": 0.6,  # Personality traits
            "age_related": 0.7,  # Age-related terms
        }

    def extract(self, text: str) -> ExtractionResult:
        """
        Extract gender from voice description text.

        Args:
            text: Voice description text

        Returns:
            ExtractionResult: Gender extraction result with confidence
        """
        text_lower = text.lower()
        gender_scores = {gender: 0.0 for gender in Gender}
        matched_keywords = []

        # Score each gender based on keyword matches
        for gender, keywords in self.gender_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Calculate weight based on keyword type
                    weight = self._get_keyword_weight(keyword)

                    # Add bonus for exact word matches vs partial matches
                    if re.search(r"\b" + re.escape(keyword) + r"\b", text_lower):
                        score = weight * 1.0  # Full score for exact match
                    else:
                        score = weight * 0.5  # Reduced score for partial match

                    gender_scores[gender] += score
                    matched_keywords.append((keyword, gender, score))

        # Apply conflict resolution
        resolved_scores = self._resolve_gender_conflicts(gender_scores, text_lower)

        # Find best gender and calculate confidence
        best_gender = max(resolved_scores, key=resolved_scores.get)
        best_score = resolved_scores[best_gender]

        # Calculate confidence (0.0 to 1.0)
        total_score = sum(resolved_scores.values())
        if total_score > 0:
            confidence = best_score / total_score
        else:
            # No matches found - assign low default confidence
            confidence = 0.1

        # Apply confidence adjustments
        confidence = self._adjust_confidence(confidence, matched_keywords, text_lower)

        # Generate alternatives (always include at least one alternative for unclear cases)
        alternatives = []
        for gender, score in resolved_scores.items():
            if gender != best_gender:
                if total_score > 0:
                    alt_confidence = score / total_score
                else:
                    # For unclear cases, provide reasonable alternative confidences
                    alt_confidence = 0.05

                if (
                    alt_confidence > 0.01 or confidence < 0.3
                ):  # Include alternatives for low confidence
                    alternatives.append((gender, alt_confidence))

        # If no clear winner and no alternatives, add some reasonable ones
        if confidence < 0.3 and len(alternatives) == 0:
            for gender in [Gender.MALE, Gender.FEMALE, Gender.NEUTRAL]:
                if gender != best_gender:
                    alternatives.append((gender, 0.05))

        alternatives.sort(key=lambda x: x[1], reverse=True)

        return ExtractionResult(
            value=best_gender,
            confidence=confidence,
            source_text=text,
            alternatives=alternatives[:3],  # Top 3 alternatives
        )

    def _get_keyword_weight(self, keyword: str) -> float:
        """Get weight for keyword based on its type."""
        direct_gender = ["male", "female", "man", "woman", "boy", "girl"]
        voice_quality = ["deep", "high", "bass", "soprano", "alto", "baritone"]

        if keyword in direct_gender:
            return self.keyword_weights["direct"]
        elif keyword in voice_quality:
            return self.keyword_weights["voice_quality"]
        else:
            return self.keyword_weights["personality"]

    def _resolve_gender_conflicts(
        self, scores: Dict[Gender, float], text: str
    ) -> Dict[Gender, float]:
        """Resolve conflicts between gender categories."""
        resolved = scores.copy()

        # Handle child vs adult gender conflicts
        if scores[Gender.CHILD] > 0 and (
            scores[Gender.MALE] > 0 or scores[Gender.FEMALE] > 0
        ):
            # Check for age indicators
            age_indicators = ["young", "little", "small", "kid", "child"]
            age_score = sum(1 for indicator in age_indicators if indicator in text)

            if age_score >= 2:
                # Strong age indication - boost child score
                resolved[Gender.CHILD] *= 1.5
            else:
                # Weak age indication - reduce child score
                resolved[Gender.CHILD] *= 0.7

        # Handle neutral vs specific gender conflicts
        if (
            scores[Gender.NEUTRAL] > 0
            and max(scores[Gender.MALE], scores[Gender.FEMALE]) > 0
        ):
            # If specific gender strongly indicated, reduce neutral
            max_specific = max(scores[Gender.MALE], scores[Gender.FEMALE])
            if max_specific > scores[Gender.NEUTRAL] * 1.5:
                resolved[Gender.NEUTRAL] *= 0.5

        return resolved

    def _adjust_confidence(
        self, confidence: float, matched_keywords: List, text: str
    ) -> float:
        """Adjust confidence based on context and quality of matches."""
        adjusted = confidence

        # Boost confidence for multiple consistent matches
        if len(matched_keywords) >= 3:
            adjusted *= 1.2

        # Reduce confidence for very short descriptions
        if len(text.split()) < 3:
            adjusted *= 0.8

        # Boost confidence for explicit gender mentions
        explicit_terms = ["male", "female", "man", "woman", "boy", "girl"]
        if any(term in text.lower() for term in explicit_terms):
            adjusted *= 1.1

        # Ensure confidence stays within bounds
        return min(max(adjusted, 0.0), 1.0)


class AgeExtractor(CharacteristicExtractor):
    """
    Age group characteristic extractor.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on age group detection from voice descriptions.
    """

    def __init__(self):
        """Initialize age extractor with keyword mappings."""
        self.age_keywords = {
            AgeGroup.CHILD: [
                "child",
                "kid",
                "little",
                "small",
                "tiny",
                "baby",
                "toddler",
                "infant",
                "juvenile",
                "immature",
                "playful",
                "innocent",
                "squeaky",
                "high voice",
            ],
            AgeGroup.YOUNG: [
                "young",
                "teenage",
                "teen",
                "adolescent",
                "youth",
                "junior",
                "fresh",
                "energetic",
                "vibrant",
                "lively",
                "spirited",
                "modern",
                "contemporary",
                "new",
            ],
            AgeGroup.ADULT: [
                "adult",
                "mature",
                "middle-aged",
                "grown",
                "professional",
                "experienced",
                "established",
                "confident",
                "authoritative",
                "responsible",
                "settled",
                "stable",
            ],
            AgeGroup.ELDERLY: [
                "elderly",
                "old",
                "aged",
                "senior",
                "wise",
                "grandfather",
                "grandmother",
                "ancient",
                "weathered",
                "experienced",
                "sage",
                "elder",
                "veteran",
                "gruff",
                "gravelly",
            ],
        }

    def extract(self, text: str) -> ExtractionResult:
        """
        Extract age group from voice description text.

        Args:
            text: Voice description text

        Returns:
            ExtractionResult: Age group extraction result with confidence
        """
        text_lower = text.lower()
        age_scores = {age: 0.0 for age in AgeGroup}
        matched_keywords = []

        # Score each age group based on keyword matches
        for age_group, keywords in self.age_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Exact word match gets full score
                    if re.search(r"\b" + re.escape(keyword) + r"\b", text_lower):
                        score = 1.0
                    else:
                        score = 0.5

                    age_scores[age_group] += score
                    matched_keywords.append((keyword, age_group, score))

        # Apply context-based adjustments
        age_scores = self._apply_age_context(age_scores, text_lower)

        # Find best age group and calculate confidence
        best_age = max(age_scores, key=age_scores.get)
        best_score = age_scores[best_age]

        total_score = sum(age_scores.values())
        if total_score > 0:
            confidence = best_score / total_score
        else:
            # No matches found - assign low default confidence
            confidence = 0.1

        # Generate alternatives
        alternatives = []
        for age, score in age_scores.items():
            if age != best_age:
                if total_score > 0:
                    alt_confidence = score / total_score
                else:
                    alt_confidence = 0.05

                if alt_confidence > 0.01 or confidence < 0.3:
                    alternatives.append((age, alt_confidence))

        alternatives.sort(key=lambda x: x[1], reverse=True)

        return ExtractionResult(
            value=best_age,
            confidence=confidence,
            source_text=text,
            alternatives=alternatives[:3],
        )

    def _apply_age_context(
        self, scores: Dict[AgeGroup, float], text: str
    ) -> Dict[AgeGroup, float]:
        """Apply contextual adjustments based on voice characteristics."""
        adjusted = scores.copy()

        # Voice quality indicators - add scores if no direct age keywords found
        total_direct_score = sum(scores.values())

        # Deep/bass voice indicators (strongly suggest adult/elderly)
        if any(term in text for term in ["deep", "bass", "low", "gravelly"]):
            if (
                total_direct_score < 1.0
            ):  # If no direct age keywords, boost based on voice quality
                adjusted[AgeGroup.ADULT] += 2.0
                adjusted[AgeGroup.ELDERLY] += 1.5
            else:
                adjusted[AgeGroup.ADULT] *= 1.3
                adjusted[AgeGroup.ELDERLY] *= 1.2

        # High/squeaky voice indicators (strongly suggest child/young)
        if any(term in text for term in ["high", "squeaky", "light", "bright"]):
            if (
                total_direct_score < 1.0
            ):  # If no direct age keywords, boost based on voice quality
                adjusted[AgeGroup.CHILD] += 2.5
                adjusted[AgeGroup.YOUNG] += 1.5
            else:
                adjusted[AgeGroup.CHILD] *= 1.4
                adjusted[AgeGroup.YOUNG] *= 1.2

        # Weathered/experienced voice (suggests elderly)
        if any(term in text for term in ["weathered", "experienced", "wise", "gruff"]):
            if total_direct_score < 1.0:
                adjusted[AgeGroup.ELDERLY] += 2.0
            else:
                adjusted[AgeGroup.ELDERLY] *= 1.5

        # Professional context
        if any(term in text for term in ["professional", "business", "corporate"]):
            adjusted[AgeGroup.ADULT] *= 1.3

        return adjusted


class EmotionExtractor(CharacteristicExtractor):
    """
    Emotional tone characteristic extractor.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on emotional tone detection from voice descriptions.
    """

    def __init__(self):
        """Initialize emotion extractor with keyword mappings."""
        self.emotion_keywords = {
            EmotionalTone.HAPPY: [
                "happy",
                "cheerful",
                "joyful",
                "upbeat",
                "bright",
                "sunny",
                "positive",
                "optimistic",
                "enthusiastic",
                "bubbly",
                "lively",
            ],
            EmotionalTone.SAD: [
                "sad",
                "melancholy",
                "somber",
                "mournful",
                "dejected",
                "downcast",
                "gloomy",
                "sorrowful",
                "depressed",
            ],
            EmotionalTone.ANGRY: [
                "angry",
                "furious",
                "aggressive",
                "hostile",
                "irritated",
                "fierce",
                "harsh",
                "stern",
                "intense",
                "forceful",
            ],
            EmotionalTone.EXCITED: [
                "excited",
                "energetic",
                "enthusiastic",
                "animated",
                "vibrant",
                "dynamic",
                "passionate",
                "spirited",
                "zealous",
            ],
            EmotionalTone.CALM: [
                "calm",
                "peaceful",
                "serene",
                "tranquil",
                "soothing",
                "gentle",
                "soft",
                "relaxed",
                "composed",
                "steady",
            ],
            EmotionalTone.CONFIDENT: [
                "confident",
                "assured",
                "strong",
                "bold",
                "authoritative",
                "commanding",
                "powerful",
                "assertive",
                "determined",
            ],
            EmotionalTone.GENTLE: [
                "gentle",
                "tender",
                "kind",
                "warm",
                "caring",
                "nurturing",
                "loving",
                "compassionate",
                "sweet",
                "soft",
            ],
            EmotionalTone.MYSTERIOUS: [
                "mysterious",
                "enigmatic",
                "secretive",
                "dark",
                "shadowy",
                "intriguing",
                "cryptic",
                "elusive",
                "haunting",
            ],
            EmotionalTone.DRAMATIC: [
                "dramatic",
                "theatrical",
                "expressive",
                "emotional",
                "intense",
                "passionate",
                "powerful",
                "captivating",
            ],
            EmotionalTone.NEUTRAL: [
                "neutral",
                "normal",
                "standard",
                "regular",
                "balanced",
                "moderate",
                "even",
                "steady",
                "consistent",
            ],
        }

    def extract(self, text: str) -> ExtractionResult:
        """Extract emotional tone from voice description text."""
        text_lower = text.lower()
        emotion_scores = {emotion: 0.0 for emotion in EmotionalTone}

        # Score each emotion based on keyword matches
        for emotion, keywords in self.emotion_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    if re.search(r"\b" + re.escape(keyword) + r"\b", text_lower):
                        emotion_scores[emotion] += 1.0
                    else:
                        emotion_scores[emotion] += 0.5

        # Find best emotion and calculate confidence
        best_emotion = max(emotion_scores, key=emotion_scores.get)
        best_score = emotion_scores[best_emotion]

        total_score = sum(emotion_scores.values())
        confidence = best_score / max(total_score, 1.0) if total_score > 0 else 0.0

        # Generate alternatives
        alternatives = []
        for emotion, score in emotion_scores.items():
            if emotion != best_emotion and score > 0:
                alt_confidence = score / max(total_score, 1.0)
                alternatives.append((emotion, alt_confidence))

        alternatives.sort(key=lambda x: x[1], reverse=True)

        return ExtractionResult(
            value=best_emotion,
            confidence=confidence,
            source_text=text,
            alternatives=alternatives[:3],
        )


class StyleExtractor(CharacteristicExtractor):
    """
    Voice style characteristic extractor.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on voice style detection from voice descriptions.
    """

    def __init__(self):
        """Initialize style extractor with keyword mappings."""
        self.style_keywords = {
            VoiceStyle.NARRATOR: [
                "narrator",
                "story",
                "tale",
                "narrative",
                "reading",
                "book",
                "chapter",
                "once upon",
            ],
            VoiceStyle.CHARACTER: [
                "character",
                "role",
                "acting",
                "persona",
                "personality",
                "dramatic",
                "theatrical",
                "performance",
            ],
            VoiceStyle.PROFESSIONAL: [
                "professional",
                "business",
                "corporate",
                "formal",
                "authoritative",
                "executive",
                "official",
                "presentation",
            ],
            VoiceStyle.CONVERSATIONAL: [
                "conversational",
                "casual",
                "friendly",
                "informal",
                "chat",
                "talk",
                "everyday",
                "natural",
            ],
            VoiceStyle.STORYTELLER: [
                "storyteller",
                "bard",
                "tale",
                "legend",
                "myth",
                "epic",
                "adventure",
                "journey",
                "saga",
            ],
            VoiceStyle.ANNOUNCER: [
                "announcer",
                "broadcaster",
                "presenter",
                "host",
                "radio",
                "tv",
                "news",
                "commercial",
                "advertisement",
            ],
        }

    def extract(self, text: str) -> ExtractionResult:
        """Extract voice style from voice description text."""
        text_lower = text.lower()
        style_scores = {style: 0.0 for style in VoiceStyle}

        # Score each style based on keyword matches
        for style, keywords in self.style_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    if re.search(r"\b" + re.escape(keyword) + r"\b", text_lower):
                        style_scores[style] += 1.0
                    else:
                        style_scores[style] += 0.5

        # Find best style and calculate confidence
        best_style = max(style_scores, key=style_scores.get)
        best_score = style_scores[best_style]

        total_score = sum(style_scores.values())
        confidence = best_score / max(total_score, 1.0) if total_score > 0 else 0.0

        # Generate alternatives
        alternatives = []
        for style, score in style_scores.items():
            if style != best_style and score > 0:
                alt_confidence = score / max(total_score, 1.0)
                alternatives.append((style, alt_confidence))

        alternatives.sort(key=lambda x: x[1], reverse=True)

        return ExtractionResult(
            value=best_style,
            confidence=confidence,
            source_text=text,
            alternatives=alternatives[:3],
        )


class AdvancedVoiceParser:
    """
    Advanced Natural Language Voice Parser.

    Implements SF-026: Natural Language Voice Parser with comprehensive
    NLP-based voice description analysis and parameter extraction.

    Features:
    - Gender, age, emotion, and style extraction
    - Confidence scoring and conflict resolution
    - Alternative suggestions and recommendations
    - Processing notes and error handling
    """

    def __init__(
        self, confidence_threshold: float = 0.7, logger: Optional[logging.Logger] = None
    ):
        """
        Initialize advanced voice parser.

        Args:
            confidence_threshold: Minimum confidence for accepting results
            logger: Optional logger instance
        """
        self.confidence_threshold = confidence_threshold

        # Initialize logger
        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except Exception:
            self.logger = logger or logging.getLogger(__name__)

        # Initialize characteristic extractors
        self.extractors = {
            "gender": GenderExtractor(),
            "age_group": AgeExtractor(),
            "emotional_tone": EmotionExtractor(),
            "voice_style": StyleExtractor(),
        }

        self.logger.info("Advanced Voice Parser initialized")

    def parse_voice_description(self, description: str) -> VoiceCharacteristics:
        """
        Parse natural language voice description into structured characteristics.

        Implements SF-026 acceptance criteria:
        - Extract gender, age, emotion from voice description text
        - Provide confidence scores for each extraction
        - Handle ambiguous descriptions with alternatives

        Args:
            description: Natural language voice description

        Returns:
            VoiceCharacteristics: Structured voice characteristics with confidence
        """
        if not description or not description.strip():
            return self._create_default_characteristics(
                description, "Empty description"
            )

        # Check if this is a voice template ID first
        template_characteristics = self._extract_from_template_id(description.strip())
        if template_characteristics:
            self.logger.info(f"Recognized voice template ID: {description}")
            return template_characteristics

        # Preprocess description
        cleaned_description = self._preprocess_description(description)

        # Extract characteristics using specialized extractors
        extraction_results = {}
        confidence_scores = {}
        processing_notes = []

        for char_type, extractor in self.extractors.items():
            try:
                result = extractor.extract(cleaned_description)
                extraction_results[char_type] = result.value
                confidence_scores[char_type] = result.confidence

                # Add processing notes for low confidence
                if result.confidence < self.confidence_threshold:
                    processing_notes.append(
                        f"Low confidence for {char_type}: {result.confidence:.2f}"
                    )

            except Exception as e:
                self.logger.warning(f"Error extracting {char_type}: {e}")
                # Use defaults for failed extractions
                extraction_results[char_type] = self._get_default_value(char_type)
                confidence_scores[char_type] = 0.0
                processing_notes.append(f"Failed to extract {char_type}: {e}")

        # Resolve conflicts and ambiguities
        resolved_characteristics = self._resolve_conflicts(
            extraction_results, confidence_scores, cleaned_description
        )

        # Calculate overall confidence
        overall_confidence = self._calculate_overall_confidence(confidence_scores)

        # Generate suggestions and recommendations
        suggestions = self._generate_suggestions(
            resolved_characteristics,
            confidence_scores,
            cleaned_description,
            overall_confidence,
        )

        return VoiceCharacteristics(
            gender=resolved_characteristics["gender"],
            age_group=resolved_characteristics["age_group"],
            emotional_tone=resolved_characteristics["emotional_tone"],
            voice_style=resolved_characteristics["voice_style"],
            confidence_scores=confidence_scores,
            overall_confidence=overall_confidence,
            suggestions=suggestions,
            source_description=description,
            processing_notes=processing_notes,
        )

    def _preprocess_description(self, description: str) -> str:
        """Preprocess voice description for better analysis."""
        # Convert to lowercase for analysis
        cleaned = description.lower().strip()

        # Remove excessive whitespace
        cleaned = re.sub(r"\s+", " ", cleaned)

        # Handle common abbreviations
        abbreviations = {
            "m": "male",
            "f": "female",
            "prof": "professional",
            "conv": "conversational",
        }

        for abbrev, full in abbreviations.items():
            cleaned = re.sub(r"\b" + abbrev + r"\b", full, cleaned)

        return cleaned

    def _resolve_conflicts(
        self,
        characteristics: Dict[str, Any],
        confidence_scores: Dict[str, float],
        description: str,
    ) -> Dict[str, Any]:
        """Resolve conflicts between characteristics using confidence scores."""
        resolved = characteristics.copy()

        # Handle gender-age conflicts
        if characteristics["gender"] == Gender.CHILD and characteristics[
            "age_group"
        ] in [AgeGroup.ADULT, AgeGroup.ELDERLY]:
            if confidence_scores["age_group"] > confidence_scores["gender"]:
                # Age confidence higher - adjust gender
                if characteristics["age_group"] == AgeGroup.ELDERLY:
                    resolved["gender"] = Gender.NEUTRAL
                else:
                    # Keep gender but note conflict
                    pass
            else:
                # Gender confidence higher - adjust age
                resolved["age_group"] = AgeGroup.CHILD

        # Handle young age group - should not default to child
        if characteristics["age_group"] == AgeGroup.YOUNG and characteristics[
            "gender"
        ] in [Gender.MALE, Gender.FEMALE]:
            # Young age group with specific gender should remain young
            # Only override if there are strong child indicators
            if "child" in description.lower() or "kid" in description.lower():
                if confidence_scores["age_group"] < 0.8:
                    resolved["age_group"] = AgeGroup.CHILD

        # Handle emotion-style conflicts
        if (
            characteristics["emotional_tone"] == EmotionalTone.ANGRY
            and characteristics["voice_style"] == VoiceStyle.CONVERSATIONAL
        ):
            # Aggressive tone rarely matches casual conversation
            if confidence_scores["emotional_tone"] > confidence_scores["voice_style"]:
                resolved["voice_style"] = VoiceStyle.PROFESSIONAL
            else:
                resolved["emotional_tone"] = EmotionalTone.CONFIDENT

        # Handle child voice with professional style
        if (
            characteristics["age_group"] == AgeGroup.CHILD
            and characteristics["voice_style"] == VoiceStyle.PROFESSIONAL
        ):
            # Children rarely have professional voices
            if confidence_scores["age_group"] > confidence_scores["voice_style"]:
                resolved["voice_style"] = VoiceStyle.CONVERSATIONAL
            else:
                resolved["age_group"] = AgeGroup.YOUNG

        return resolved

    def _calculate_overall_confidence(
        self, confidence_scores: Dict[str, float]
    ) -> float:
        """Calculate overall confidence score."""
        if not confidence_scores:
            return 0.0

        # Weighted average with higher weight for critical characteristics
        weights = {
            "gender": 0.3,
            "age_group": 0.25,
            "emotional_tone": 0.25,
            "voice_style": 0.2,
        }

        weighted_sum = sum(
            confidence_scores.get(char, 0.0) * weights.get(char, 0.0)
            for char in weights
        )

        return min(weighted_sum, 1.0)

    def _generate_suggestions(
        self,
        characteristics: Dict[str, Any],
        confidence_scores: Dict[str, float],
        description: str,
        overall_confidence: float = 0.0,
    ) -> List[str]:
        """Generate suggestions for improving voice description."""
        suggestions = []

        # Overall quality suggestion (prioritize this)
        if len(description.split()) < 3:
            suggestions.append(
                "Provide more detailed description for better voice matching"
            )

        # General suggestion for low confidence
        if overall_confidence < 0.5:
            suggestions.append(
                "Consider providing more detailed voice characteristics for better accuracy"
            )

        # Low confidence suggestions
        for char_type, confidence in confidence_scores.items():
            if confidence < self.confidence_threshold:
                suggestions.append(
                    f"Consider being more specific about {char_type.replace('_', ' ')}"
                )

        # Missing key descriptors
        if "voice" not in description.lower():
            suggestions.append(
                "Consider adding voice quality descriptors (deep, high, soft, etc.)"
            )

        # Age-specific suggestions
        if (
            characteristics["age_group"] == AgeGroup.CHILD
            and confidence_scores["age_group"] < 0.8
        ):
            suggestions.append(
                "For child voices, specify age range (toddler, young child, etc.)"
            )

        # Style-specific suggestions
        if (
            characteristics["voice_style"] == VoiceStyle.NARRATOR
            and "story" not in description
        ):
            suggestions.append("For narrator voices, specify storytelling context")

        return suggestions[:5]  # Limit to top 5 suggestions

    def _get_default_value(self, char_type: str) -> Any:
        """Get default value for characteristic type."""
        defaults = {
            "gender": Gender.NEUTRAL,
            "age_group": AgeGroup.ADULT,
            "emotional_tone": EmotionalTone.NEUTRAL,
            "voice_style": VoiceStyle.CONVERSATIONAL,
        }
        return defaults.get(char_type, None)

    def _create_default_characteristics(
        self, description: str, reason: str
    ) -> VoiceCharacteristics:
        """Create default characteristics for invalid input."""
        return VoiceCharacteristics(
            gender=Gender.NEUTRAL,
            age_group=AgeGroup.ADULT,
            emotional_tone=EmotionalTone.NEUTRAL,
            voice_style=VoiceStyle.CONVERSATIONAL,
            confidence_scores={
                "gender": 0.0,
                "age_group": 0.0,
                "emotional_tone": 0.0,
                "voice_style": 0.0,
            },
            overall_confidence=0.0,
            suggestions=[f"Unable to process description: {reason}"],
            source_description=description,
            processing_notes=[reason],
        )

    def _extract_from_template_id(self, description: str) -> Optional[VoiceCharacteristics]:
        """
        Extract voice characteristics from voice template ID.
        
        Args:
            description: Voice template ID (e.g., 'young_female_narrator')
            
        Returns:
            VoiceCharacteristics if template ID is recognized, None otherwise
        """
        try:
            # Import voice mapper
            import sys
            import os
            # Add project root to path
            current_dir = os.path.dirname(__file__)
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
            if project_root not in sys.path:
                sys.path.append(project_root)
            
            self.logger.debug(f"Attempting to import voice_mapper for template ID: {description}")
            from config.voice_sample_mapping_config import voice_mapper

            characteristics = voice_mapper.get_voice_characteristics(description)
            self.logger.debug(f"Voice mapper returned: {characteristics}")

            if characteristics:
                # Map characteristics to parser enums
                gender_mapping = {
                    "male": Gender.MALE,
                    "female": Gender.FEMALE,
                    "neutral": Gender.NEUTRAL,
                    "child": Gender.CHILD,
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
                    "character": VoiceStyle.CHARACTER,
                    "announcer": VoiceStyle.ANNOUNCER,
                }
                emotion_mapping = {
                    "neutral": EmotionalTone.NEUTRAL,
                    "cheerful": EmotionalTone.HAPPY,
                    "happy": EmotionalTone.HAPPY,
                    "calm": EmotionalTone.CALM,
                    "energetic": EmotionalTone.EXCITED,
                    "excited": EmotionalTone.EXCITED,
                    "confident": EmotionalTone.CONFIDENT,
                    "gentle": EmotionalTone.GENTLE,
                    "dramatic": EmotionalTone.DRAMATIC,
                }

                gender = gender_mapping.get(characteristics.get("gender", "neutral"), Gender.NEUTRAL)
                age_group = age_mapping.get(characteristics.get("age_group", "adult"), AgeGroup.ADULT)
                style = style_mapping.get(characteristics.get("style", "conversational"), VoiceStyle.CONVERSATIONAL)
                emotion = emotion_mapping.get(characteristics.get("emotion", "neutral"), EmotionalTone.NEUTRAL)

                return VoiceCharacteristics(
                    gender=gender,
                    age_group=age_group,
                    emotional_tone=emotion,
                    voice_style=style,
                    confidence_scores={
                        "gender": 1.0,
                        "age_group": 1.0,
                        "emotional_tone": 1.0,
                        "voice_style": 1.0,
                    },
                    overall_confidence=1.0,
                    suggestions=[],
                    source_description=description,
                    processing_notes=[f"Recognized voice template ID: {description}"],
                )
        except Exception as e:
            self.logger.error(f"Failed to extract from template ID '{description}': {e}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
        return None
