"""
Emotional Tone Control System

Implements SF-033: Emotional Tone Control with comprehensive emotional
characteristics, tone consistency, and psychological modeling following
Strategy and Factory patterns.

References:
- SF-033: Emotional Tone Control
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

# pylint: disable=too-many-lines
# Complex emotion control system with comprehensive characteristics

import logging
import math
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

from src.tts_storytelling.utils.common import (
    setup_logger,
    scale_parameter,
    calculate_safe_ratio,
    calculate_transformation_quality,
    get_presets,
    compare_transformations,
    get_transformation_characteristics,
    apply_transformation,
    calculate_speaker_preservation,
    generate_common_recommendations,
)

try:
    from src.tts_storytelling.core.voice_parser import EmotionalTone
    from src.tts_storytelling.core.voice_validation import (
        VoiceParameterValidationService,
    )
    from src.tts_storytelling.core.voice_preview import VoicePreviewService
    from src.tts_storytelling.core.voice_transformation import (
        TransformationResult,
        VoiceTransformationController,
    )
except ImportError:
    # Fallback for testing environment
    EmotionalTone = None
    VoiceParameterValidationService = None
    VoicePreviewService = None


class EmotionCategory(Enum):
    """Primary emotion categories based on psychological research."""

    POSITIVE = "positive"  # Joy, happiness, excitement
    NEGATIVE = "negative"  # Sadness, anger, fear
    NEUTRAL = "neutral"  # Calm, professional, informative
    COMPLEX = "complex"  # Mixed emotions, subtle expressions


class EmotionIntensity(Enum):
    """Intensity levels for emotional expression."""

    SUBTLE = "subtle"  # 10-30% emotional expression
    MODERATE = "moderate"  # 30-60% emotional expression
    STRONG = "strong"  # 60-85% emotional expression
    EXTREME = "extreme"  # 85-100% emotional expression


class EmotionDynamics(Enum):
    """Dynamic emotion behavior patterns."""

    STATIC = "static"  # Consistent emotion throughout
    GRADUAL = "gradual"  # Gradual emotional change
    DYNAMIC = "dynamic"  # Variable emotional expression
    CONTEXTUAL = "contextual"  # Context-sensitive emotions


class ArousalDimension(Enum):
    """Arousal dimension of emotional state."""

    LOW = "low"  # Calm, relaxed, sleepy
    MODERATE = "moderate"  # Alert, attentive
    HIGH = "high"  # Excited, energetic, anxious


class ValenceDimension(Enum):
    """Valence dimension of emotional state."""

    NEGATIVE = "negative"  # Unpleasant, sad, angry
    NEUTRAL = "neutral"  # Neither pleasant nor unpleasant
    POSITIVE = "positive"  # Pleasant, happy, joyful


@dataclass
class EmotionalCharacteristics:  # pylint: disable=too-many-instance-attributes
    """
    Emotional voice characteristics.

    Defines the acoustic and prosodic properties that contribute to
    emotional expression in synthesized speech based on psychological
    and acoustic research.
    """

    # Core emotional parameters
    fundamental_frequency_mean: float = 1.0  # F0 mean shift
    fundamental_frequency_range: float = 1.0  # F0 variability
    fundamental_frequency_dynamics: float = 1.0  # F0 movement patterns

    # Prosodic emotional markers
    speech_rate: float = 1.0  # Speaking speed variation
    rhythm_regularity: float = 1.0  # Rhythmic consistency
    pause_patterns: float = 1.0  # Pause frequency and duration
    stress_patterns: float = 1.0  # Word/syllable emphasis

    # Vocal quality emotions
    breathiness: float = 0.0  # Breathy voice quality (0-1)
    tension: float = 0.0  # Vocal tension level (0-1)
    roughness: float = 0.0  # Voice roughness/harshness (0-1)
    shimmer: float = 0.0  # Amplitude variation (0-1)
    jitter: float = 0.0  # Frequency variation (0-1)

    # Articulation and clarity
    consonant_precision: float = 1.0  # Consonant clarity
    vowel_formants: float = 1.0  # Vowel space modification
    articulation_rate: float = 1.0  # Articulation speed

    # Emotional expression markers
    volume_dynamics: float = 1.0  # Volume variation patterns
    pitch_contour: float = 1.0  # Intonation patterns
    temporal_dynamics: float = 1.0  # Timing variations

    # Psychological dimensions
    arousal_level: ArousalDimension = ArousalDimension.MODERATE
    valence_level: ValenceDimension = ValenceDimension.NEUTRAL
    emotion_category: EmotionCategory = EmotionCategory.NEUTRAL

    # Quality and consistency
    consistency: float = 1.0  # Emotional consistency
    naturalness: float = 1.0  # Perceived naturalness
    authenticity: float = 1.0  # Emotional authenticity
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert characteristics to dictionary."""
        return {
            "fundamental_frequency_mean": self.fundamental_frequency_mean,
            "fundamental_frequency_range": self.fundamental_frequency_range,
            "fundamental_frequency_dynamics": self.fundamental_frequency_dynamics,
            "speech_rate": self.speech_rate,
            "rhythm_regularity": self.rhythm_regularity,
            "pause_patterns": self.pause_patterns,
            "stress_patterns": self.stress_patterns,
            "breathiness": self.breathiness,
            "tension": self.tension,
            "roughness": self.roughness,
            "shimmer": self.shimmer,
            "jitter": self.jitter,
            "consonant_precision": self.consonant_precision,
            "vowel_formants": self.vowel_formants,
            "articulation_rate": self.articulation_rate,
            "volume_dynamics": self.volume_dynamics,
            "pitch_contour": self.pitch_contour,
            "temporal_dynamics": self.temporal_dynamics,
            "arousal_level": self.arousal_level.value,
            "valence_level": self.valence_level.value,
            "emotion_category": self.emotion_category.value,
            "consistency": self.consistency,
            "naturalness": self.naturalness,
            "authenticity": self.authenticity,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmotionalCharacteristics":
        """Create characteristics from dictionary."""
        # Convert enum strings back to enums
        if "arousal_level" in data and isinstance(data["arousal_level"], str):
            data["arousal_level"] = ArousalDimension(data["arousal_level"])

        if "valence_level" in data and isinstance(data["valence_level"], str):
            data["valence_level"] = ValenceDimension(data["valence_level"])

        if "emotion_category" in data and isinstance(data["emotion_category"], str):
            data["emotion_category"] = EmotionCategory(data["emotion_category"])

        return cls(**data)


@dataclass
class EmotionTransformationRequest:  # pylint: disable=too-many-instance-attributes
    """
    Request for emotional voice transformation.

    Encapsulates all parameters needed for emotional voice
    transformation with psychological modeling and validation.
    """

    target_emotion: Union[EmotionalTone, str]
    source_emotion: Optional[Union[EmotionalTone, str]] = None
    intensity: EmotionIntensity = EmotionIntensity.MODERATE
    dynamics: EmotionDynamics = EmotionDynamics.STATIC
    preserve_speaker_identity: bool = True
    custom_characteristics: Optional[EmotionalCharacteristics] = None
    context: Optional[str] = None  # Emotional context
    duration_ms: Optional[int] = None  # Target duration for emotional expression
    reference_audio: Optional[str] = None  # Reference audio for emotion matching
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validate and normalize request parameters."""
        # Normalize emotion inputs
        if isinstance(self.target_emotion, str):
            self.target_emotion = self._normalize_emotion_string(self.target_emotion)

        if isinstance(self.source_emotion, str):
            self.source_emotion = self._normalize_emotion_string(self.source_emotion)

    def _normalize_emotion_string(self, emotion_str: str) -> Union[EmotionalTone, str]:
        """Normalize emotion string to EmotionalTone enum or standardized string."""
        if not EmotionalTone:
            return emotion_str.lower()

        emotion_mapping = {
            "happy": EmotionalTone.HAPPY,
            "joy": EmotionalTone.HAPPY,
            "joyful": EmotionalTone.HAPPY,
            "excited": EmotionalTone.EXCITED,
            "sad": EmotionalTone.SAD,
            "sadness": EmotionalTone.SAD,
            "melancholy": EmotionalTone.SAD,
            "angry": EmotionalTone.ANGRY,
            "anger": EmotionalTone.ANGRY,
            "mad": EmotionalTone.ANGRY,
            "furious": EmotionalTone.ANGRY,
            "calm": EmotionalTone.CALM,
            "peaceful": EmotionalTone.CALM,
            "relaxed": EmotionalTone.CALM,
            "serious": EmotionalTone.CONFIDENT,  # Map serious to confident as closest match
            "stern": EmotionalTone.CONFIDENT,
            "formal": EmotionalTone.CONFIDENT,
            "professional": EmotionalTone.CONFIDENT,
            "neutral": EmotionalTone.NEUTRAL,
            "normal": EmotionalTone.NEUTRAL,
            "default": EmotionalTone.NEUTRAL,
            "confident": EmotionalTone.CONFIDENT,
            "gentle": EmotionalTone.GENTLE,
            "mysterious": EmotionalTone.MYSTERIOUS,
            "dramatic": EmotionalTone.DRAMATIC,
        }

        normalized = emotion_str.lower().strip().replace("-", "").replace("_", "")
        return emotion_mapping.get(normalized, EmotionalTone.NEUTRAL)


@dataclass
class EmotionTransformationResult(
    TransformationResult
):  # pylint: disable=too-many-instance-attributes
    """
    Result of emotional voice transformation.

    Contains transformed voice parameters, emotional quality metrics,
    and consistency assessment data.
    """

    request: EmotionTransformationRequest
    applied_characteristics: Optional[EmotionalCharacteristics] = None
    emotional_quality: float = 0.0  # 0-1 emotional expression quality
    consistency_score: float = 0.0  # 0-1 emotional consistency
    authenticity_score: float = 0.0  # 0-1 emotional authenticity

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        data = super().to_dict()
        data.update(
            {
                "applied_characteristics": (
                    self.applied_characteristics.to_dict()
                    if self.applied_characteristics
                    else None
                ),
                "emotional_quality": self.emotional_quality,
                "consistency_score": self.consistency_score,
                "authenticity_score": self.authenticity_score,
            }
        )
        return data


class EmotionalCharacteristicsProvider(ABC):
    """
    Abstract provider for emotional voice characteristics.

    Implements Strategy Pattern for different approaches to defining
    emotional voice characteristics and transformations.
    """

    @abstractmethod
    def get_characteristics(
        self, emotion: Union[EmotionalTone, str], intensity: EmotionIntensity
    ) -> EmotionalCharacteristics:
        """Get emotion-specific voice characteristics."""
        raise NotImplementedError

    @abstractmethod
    def get_transformation_matrix(
        self,
        source_emotion: Union[EmotionalTone, str],
        target_emotion: Union[EmotionalTone, str],
        intensity: EmotionIntensity,
    ) -> EmotionalCharacteristics:
        """Get transformation characteristics between emotions."""
        raise NotImplementedError

    @abstractmethod
    def validate_transformation(
        self, request: EmotionTransformationRequest
    ) -> Tuple[bool, List[str]]:
        """Validate if emotional transformation is feasible."""
        raise NotImplementedError


class PsychologicalEmotionProvider(EmotionalCharacteristicsProvider):
    """
    Psychological model-based emotion provider.

    Implements research-based emotional voice characteristics using
    psychological models like circumplex model of affect and
    dimensional theories of emotion.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize psychological emotion provider."""
        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Research-based emotional characteristics
        self.base_characteristics = self._initialize_base_characteristics()
        self.intensity_curves = self._initialize_intensity_curves()
        self.emotion_mappings = self._initialize_emotion_mappings()
        self.arousal_valence_map = self._initialize_arousal_valence_map()

        self.logger.info("Psychological Emotion Provider initialized")

    def _initialize_base_characteristics(self) -> Dict[str, EmotionalCharacteristics]:
        """Initialize research-based emotional characteristics."""
        return {
            "happy": EmotionalCharacteristics(
                fundamental_frequency_mean=1.2,  # Higher F0 for happiness
                fundamental_frequency_range=1.4,  # More F0 variation
                fundamental_frequency_dynamics=1.3,  # Dynamic F0 movement
                speech_rate=1.1,  # Slightly faster speech
                rhythm_regularity=1.2,  # More rhythmic
                pause_patterns=0.8,  # Fewer, shorter pauses
                stress_patterns=1.3,  # More emphasis
                breathiness=0.1,  # Slight breathiness
                tension=0.2,  # Moderate tension
                roughness=0.05,  # Minimal roughness
                consonant_precision=1.1,  # Clear articulation
                vowel_formants=1.1,  # Expanded vowel space
                articulation_rate=1.1,  # Faster articulation
                volume_dynamics=1.3,  # Dynamic volume
                pitch_contour=1.4,  # Varied pitch patterns
                temporal_dynamics=1.2,  # Rhythmic timing
                arousal_level=ArousalDimension.HIGH,
                valence_level=ValenceDimension.POSITIVE,
                emotion_category=EmotionCategory.POSITIVE,
                consistency=0.9,
                naturalness=0.95,
                authenticity=0.9,
            ),
            "sad": EmotionalCharacteristics(
                fundamental_frequency_mean=0.85,  # Lower F0 for sadness
                fundamental_frequency_range=0.7,  # Reduced F0 variation
                fundamental_frequency_dynamics=0.6,  # Less dynamic F0
                speech_rate=0.8,  # Slower speech
                rhythm_regularity=0.7,  # Less regular rhythm
                pause_patterns=1.4,  # More, longer pauses
                stress_patterns=0.7,  # Reduced emphasis
                breathiness=0.2,  # Increased breathiness
                tension=0.1,  # Low tension
                roughness=0.1,  # Some roughness
                consonant_precision=0.85,  # Reduced precision
                vowel_formants=0.9,  # Compressed vowel space
                articulation_rate=0.8,  # Slower articulation
                volume_dynamics=0.7,  # Less dynamic volume
                pitch_contour=0.6,  # Flatter pitch patterns
                temporal_dynamics=0.8,  # Slower timing
                arousal_level=ArousalDimension.LOW,
                valence_level=ValenceDimension.NEGATIVE,
                emotion_category=EmotionCategory.NEGATIVE,
                consistency=0.95,
                naturalness=0.9,
                authenticity=0.95,
            ),
            "angry": EmotionalCharacteristics(
                fundamental_frequency_mean=1.15,  # Elevated F0 for anger
                fundamental_frequency_range=1.2,  # Moderate F0 variation
                fundamental_frequency_dynamics=1.1,  # Controlled F0 movement
                speech_rate=1.2,  # Faster speech
                rhythm_regularity=0.9,  # Less regular (aggressive)
                pause_patterns=0.7,  # Shorter pauses
                stress_patterns=1.4,  # Strong emphasis
                breathiness=0.05,  # Minimal breathiness
                tension=0.8,  # High tension
                roughness=0.3,  # Increased roughness
                consonant_precision=1.2,  # Forceful articulation
                vowel_formants=1.05,  # Slightly expanded
                articulation_rate=1.15,  # Aggressive articulation
                volume_dynamics=1.2,  # Forceful volume
                pitch_contour=1.1,  # Controlled pitch patterns
                temporal_dynamics=1.1,  # Aggressive timing
                arousal_level=ArousalDimension.HIGH,
                valence_level=ValenceDimension.NEGATIVE,
                emotion_category=EmotionCategory.NEGATIVE,
                consistency=0.85,
                naturalness=0.85,
                authenticity=0.9,
            ),
            "calm": EmotionalCharacteristics(
                fundamental_frequency_mean=0.95,  # Slightly lower F0
                fundamental_frequency_range=0.8,  # Reduced F0 variation
                fundamental_frequency_dynamics=0.7,  # Stable F0
                speech_rate=0.9,  # Slower, measured speech
                rhythm_regularity=1.1,  # Regular rhythm
                pause_patterns=1.2,  # Thoughtful pauses
                stress_patterns=0.9,  # Gentle emphasis
                breathiness=0.15,  # Relaxed breathiness
                tension=0.1,  # Low tension
                roughness=0.02,  # Minimal roughness
                consonant_precision=1.0,  # Clear but relaxed
                vowel_formants=0.95,  # Slightly compressed
                articulation_rate=0.9,  # Measured articulation
                volume_dynamics=0.8,  # Controlled volume
                pitch_contour=0.8,  # Gentle pitch patterns
                temporal_dynamics=0.9,  # Measured timing
                arousal_level=ArousalDimension.LOW,
                valence_level=ValenceDimension.POSITIVE,
                emotion_category=EmotionCategory.POSITIVE,
                consistency=0.98,
                naturalness=0.95,
                authenticity=0.95,
            ),
            "confident": EmotionalCharacteristics(
                fundamental_frequency_mean=0.95,  # Slightly lower F0 for authority
                fundamental_frequency_range=0.9,  # Controlled F0 variation
                fundamental_frequency_dynamics=1.0,  # Steady F0 movement
                speech_rate=0.9,  # Deliberate speech
                rhythm_regularity=1.1,  # Regular rhythm
                pause_patterns=1.0,  # Natural pauses
                stress_patterns=1.2,  # Confident emphasis
                breathiness=0.05,  # Minimal breathiness
                tension=0.2,  # Controlled tension
                roughness=0.05,  # Minimal roughness
                consonant_precision=1.1,  # Clear articulation
                vowel_formants=1.0,  # Natural vowel space
                articulation_rate=0.95,  # Deliberate articulation
                volume_dynamics=1.0,  # Confident volume
                pitch_contour=1.0,  # Confident pitch patterns
                temporal_dynamics=1.0,  # Confident timing
                arousal_level=ArousalDimension.MODERATE,
                valence_level=ValenceDimension.POSITIVE,
                emotion_category=EmotionCategory.POSITIVE,
                consistency=0.95,
                naturalness=0.95,
                authenticity=0.95,
            ),
            "serious": EmotionalCharacteristics(
                fundamental_frequency_mean=0.92,  # Lower F0 for authority
                fundamental_frequency_range=0.75,  # Controlled F0 variation
                fundamental_frequency_dynamics=0.8,  # Measured F0 movement
                speech_rate=0.85,  # Deliberate speech
                rhythm_regularity=1.15,  # Very regular rhythm
                pause_patterns=1.1,  # Strategic pauses
                stress_patterns=1.1,  # Deliberate emphasis
                breathiness=0.05,  # Minimal breathiness
                tension=0.3,  # Controlled tension
                roughness=0.1,  # Slight roughness for authority
                consonant_precision=1.15,  # Precise articulation
                vowel_formants=0.95,  # Controlled vowel space
                articulation_rate=0.9,  # Deliberate articulation
                volume_dynamics=0.9,  # Controlled volume
                pitch_contour=0.85,  # Measured pitch patterns
                temporal_dynamics=0.95,  # Deliberate timing
                arousal_level=ArousalDimension.MODERATE,
                valence_level=ValenceDimension.NEUTRAL,
                emotion_category=EmotionCategory.NEUTRAL,
                consistency=0.95,
                naturalness=0.9,
                authenticity=0.9,
            ),
            "neutral": EmotionalCharacteristics(
                fundamental_frequency_mean=1.0,  # Baseline F0
                fundamental_frequency_range=1.0,  # Standard F0 variation
                fundamental_frequency_dynamics=1.0,  # Natural F0 movement
                speech_rate=1.0,  # Standard speech rate
                rhythm_regularity=1.0,  # Natural rhythm
                pause_patterns=1.0,  # Natural pauses
                stress_patterns=1.0,  # Natural emphasis
                breathiness=0.05,  # Natural breathiness
                tension=0.2,  # Natural tension
                roughness=0.05,  # Minimal roughness
                consonant_precision=1.0,  # Clear articulation
                vowel_formants=1.0,  # Natural vowel space
                articulation_rate=1.0,  # Natural articulation
                volume_dynamics=1.0,  # Natural volume
                pitch_contour=1.0,  # Natural pitch patterns
                temporal_dynamics=1.0,  # Natural timing
                arousal_level=ArousalDimension.MODERATE,
                valence_level=ValenceDimension.NEUTRAL,
                emotion_category=EmotionCategory.NEUTRAL,
                consistency=1.0,
                naturalness=1.0,
                authenticity=1.0,
            ),
        }

    def _initialize_intensity_curves(self) -> Dict[str, float]:
        """Initialize intensity scaling curves."""
        return {
            EmotionIntensity.SUBTLE.value: 0.3,
            EmotionIntensity.MODERATE.value: 0.6,
            EmotionIntensity.STRONG.value: 0.8,
            EmotionIntensity.EXTREME.value: 0.95,
        }

    def _initialize_emotion_mappings(self) -> Dict[str, EmotionCategory]:
        """Initialize emotion to category mappings."""
        return {
            "happy": EmotionCategory.POSITIVE,
            "sad": EmotionCategory.NEGATIVE,
            "angry": EmotionCategory.NEGATIVE,
            "calm": EmotionCategory.POSITIVE,
            "confident": EmotionCategory.POSITIVE,
            "serious": EmotionCategory.NEUTRAL,
            "neutral": EmotionCategory.NEUTRAL,
        }

    def _initialize_arousal_valence_map(
        self,
    ) -> Dict[str, Tuple[ArousalDimension, ValenceDimension]]:
        """Initialize emotion to arousal-valence mappings."""
        return {
            "happy": (ArousalDimension.HIGH, ValenceDimension.POSITIVE),
            "sad": (ArousalDimension.LOW, ValenceDimension.NEGATIVE),
            "angry": (ArousalDimension.HIGH, ValenceDimension.NEGATIVE),
            "calm": (ArousalDimension.LOW, ValenceDimension.POSITIVE),
            "confident": (ArousalDimension.MODERATE, ValenceDimension.POSITIVE),
            "serious": (ArousalDimension.MODERATE, ValenceDimension.NEUTRAL),
            "neutral": (ArousalDimension.MODERATE, ValenceDimension.NEUTRAL),
        }

    def get_characteristics(
        self, emotion: Union[EmotionalTone, str], intensity: EmotionIntensity
    ) -> EmotionalCharacteristics:
        """Get emotion-specific voice characteristics with intensity scaling."""
        # Normalize emotion
        if hasattr(emotion, "value"):
            emotion_key = emotion.value.lower()
        else:
            emotion_key = str(emotion).lower()

        # Get base characteristics
        base_chars = self.base_characteristics.get(
            emotion_key, self.base_characteristics["neutral"]
        )

        # Apply intensity scaling
        intensity_factor = self.intensity_curves.get(intensity.value, 0.6)
        scaled_chars = self._apply_intensity_scaling(base_chars, intensity_factor)

        self.logger.debug(
            "Generated %s characteristics with %s intensity",
            emotion_key,
            intensity.value,
        )

        return scaled_chars

    def get_transformation_matrix(
        self,
        source_emotion: Union[EmotionalTone, str],
        target_emotion: Union[EmotionalTone, str],
        intensity: EmotionIntensity,
    ) -> EmotionalCharacteristics:
        """Calculate transformation between emotions."""
        # Get source and target characteristics
        source_chars = self.get_characteristics(
            source_emotion, EmotionIntensity.MODERATE
        )
        target_chars = self.get_characteristics(target_emotion, intensity)

        # Calculate transformation delta
        transformation = EmotionalCharacteristics(
            fundamental_frequency_mean=self._calculate_safe_ratio(
                target_chars.fundamental_frequency_mean,
                source_chars.fundamental_frequency_mean,
            ),
            fundamental_frequency_range=self._calculate_safe_ratio(
                target_chars.fundamental_frequency_range,
                source_chars.fundamental_frequency_range,
            ),
            fundamental_frequency_dynamics=self._calculate_safe_ratio(
                target_chars.fundamental_frequency_dynamics,
                source_chars.fundamental_frequency_dynamics,
            ),
            speech_rate=self._calculate_safe_ratio(
                target_chars.speech_rate, source_chars.speech_rate
            ),
            rhythm_regularity=self._calculate_safe_ratio(
                target_chars.rhythm_regularity, source_chars.rhythm_regularity
            ),
            pause_patterns=self._calculate_safe_ratio(
                target_chars.pause_patterns, source_chars.pause_patterns
            ),
            stress_patterns=self._calculate_safe_ratio(
                target_chars.stress_patterns, source_chars.stress_patterns
            ),
            breathiness=target_chars.breathiness,
            tension=target_chars.tension,
            roughness=target_chars.roughness,
            shimmer=target_chars.shimmer,
            jitter=target_chars.jitter,
            consonant_precision=self._calculate_safe_ratio(
                target_chars.consonant_precision, source_chars.consonant_precision
            ),
            vowel_formants=self._calculate_safe_ratio(
                target_chars.vowel_formants, source_chars.vowel_formants
            ),
            articulation_rate=self._calculate_safe_ratio(
                target_chars.articulation_rate, source_chars.articulation_rate
            ),
            volume_dynamics=self._calculate_safe_ratio(
                target_chars.volume_dynamics, source_chars.volume_dynamics
            ),
            pitch_contour=self._calculate_safe_ratio(
                target_chars.pitch_contour, source_chars.pitch_contour
            ),
            temporal_dynamics=self._calculate_safe_ratio(
                target_chars.temporal_dynamics, source_chars.temporal_dynamics
            ),
            arousal_level=target_chars.arousal_level,
            valence_level=target_chars.valence_level,
            emotion_category=target_chars.emotion_category,
            consistency=min(source_chars.consistency, target_chars.consistency),
            naturalness=self._calculate_transformation_naturalness(
                source_emotion, target_emotion, intensity
            ),
            authenticity=target_chars.authenticity
            * 0.9,  # Slight reduction for cross-emotion
            metadata={
                "source_emotion": str(source_emotion),
                "target_emotion": str(target_emotion),
                "transformation_type": "emotional_shift",
            },
        )

        self.logger.info(
            "Calculated emotion transformation from %s to %s with %s intensity",
            source_emotion,
            target_emotion,
            intensity.value,
        )

        return transformation

    def validate_transformation(
        self, request: EmotionTransformationRequest
    ) -> Tuple[bool, List[str]]:
        """Validate emotional transformation request."""
        warnings = []

        # Check for extreme transformations
        if request.intensity == EmotionIntensity.EXTREME:
            warnings.append("Extreme emotional intensity may sound unnatural")

        # Check for emotionally conflicting combinations
        if request.source_emotion and request.target_emotion:
            emotion_distance = self._calculate_emotion_distance(
                request.source_emotion, request.target_emotion
            )
            if emotion_distance > 2:  # Very different emotions
                warnings.append(
                    "Large emotional distance may result in abrupt transition"
                )

        # Check for dynamic emotion with static request
        if (
            request.dynamics == EmotionDynamics.STATIC
            and request.intensity == EmotionIntensity.EXTREME
        ):
            warnings.append(
                "Extreme intensity with static dynamics may lack natural variation"
            )

        # Check for context mismatch
        if request.context:
            context_emotion = self._infer_context_emotion(request.context)
            if (
                context_emotion
                and context_emotion != str(request.target_emotion).lower()
            ):
                warnings.append(
                    f"Target emotion may not match context (suggests {context_emotion})"
                )

        # Always valid (warnings don't prevent transformation)
        is_valid = True

        return is_valid, warnings

    def _apply_intensity_scaling(
        self, base_chars: EmotionalCharacteristics, intensity_factor: float
    ) -> EmotionalCharacteristics:
        """Apply intensity scaling to emotional characteristics."""
        scaled = EmotionalCharacteristics(
            fundamental_frequency_mean=self._scale_parameter(
                base_chars.fundamental_frequency_mean, intensity_factor, 1.0
            ),
            fundamental_frequency_range=self._scale_parameter(
                base_chars.fundamental_frequency_range, intensity_factor, 1.0
            ),
            fundamental_frequency_dynamics=self._scale_parameter(
                base_chars.fundamental_frequency_dynamics, intensity_factor, 1.0
            ),
            speech_rate=self._scale_parameter(
                base_chars.speech_rate, intensity_factor, 1.0
            ),
            rhythm_regularity=self._scale_parameter(
                base_chars.rhythm_regularity, intensity_factor, 1.0
            ),
            pause_patterns=self._scale_parameter(
                base_chars.pause_patterns, intensity_factor, 1.0
            ),
            stress_patterns=self._scale_parameter(
                base_chars.stress_patterns, intensity_factor, 1.0
            ),
            breathiness=base_chars.breathiness * intensity_factor,
            tension=base_chars.tension * intensity_factor,
            roughness=base_chars.roughness * intensity_factor,
            shimmer=base_chars.shimmer * intensity_factor,
            jitter=base_chars.jitter * intensity_factor,
            consonant_precision=self._scale_parameter(
                base_chars.consonant_precision, intensity_factor, 1.0
            ),
            vowel_formants=self._scale_parameter(
                base_chars.vowel_formants, intensity_factor, 1.0
            ),
            articulation_rate=self._scale_parameter(
                base_chars.articulation_rate, intensity_factor, 1.0
            ),
            volume_dynamics=self._scale_parameter(
                base_chars.volume_dynamics, intensity_factor, 1.0
            ),
            pitch_contour=self._scale_parameter(
                base_chars.pitch_contour, intensity_factor, 1.0
            ),
            temporal_dynamics=self._scale_parameter(
                base_chars.temporal_dynamics, intensity_factor, 1.0
            ),
            arousal_level=base_chars.arousal_level,
            valence_level=base_chars.valence_level,
            emotion_category=base_chars.emotion_category,
            consistency=base_chars.consistency * (1.0 - intensity_factor * 0.1),
            naturalness=base_chars.naturalness * (1.0 - intensity_factor * 0.2),
            authenticity=base_chars.authenticity * (1.0 - intensity_factor * 0.15),
            metadata={"intensity_factor": intensity_factor},
        )

        return scaled

    def _scale_parameter(
        self, value: float, intensity: float, neutral_value: float
    ) -> float:
        """Scale parameter value based on intensity."""
        return scale_parameter(value, intensity, neutral_value)

    def _calculate_safe_ratio(self, target: float, source: float) -> float:
        """Calculate safe transformation ratio."""
        return calculate_safe_ratio(target, source)

    def _calculate_transformation_naturalness(
        self,
        source_emotion: Union[EmotionalTone, str],
        target_emotion: Union[EmotionalTone, str],
        intensity: EmotionIntensity,
    ) -> float:
        """Calculate expected naturalness for emotion transformation."""
        # Same emotion transformation
        if source_emotion == target_emotion:
            intensity_val = 0.6 if intensity == EmotionIntensity.MODERATE else 0.3
            return 1.0 - intensity_val * 0.1

        # Cross-emotion transformation
        emotion_distance = self._calculate_emotion_distance(
            source_emotion, target_emotion
        )

        intensity_penalty = {
            EmotionIntensity.SUBTLE: 0.05,
            EmotionIntensity.MODERATE: 0.15,
            EmotionIntensity.STRONG: 0.25,
            EmotionIntensity.EXTREME: 0.4,
        }

        base_naturalness = 0.9 - (emotion_distance * 0.15)  # Distance penalty
        penalty = intensity_penalty.get(intensity, 0.15)

        return max(0.2, base_naturalness - penalty)

    def _calculate_emotion_distance(
        self, emotion1: Union[EmotionalTone, str], emotion2: Union[EmotionalTone, str]
    ) -> int:
        """Calculate psychological distance between emotions."""
        # Get arousal-valence coordinates for both emotions
        emotion1_str = str(emotion1).lower()
        emotion2_str = str(emotion2).lower()

        if hasattr(emotion1, "value"):
            emotion1_str = emotion1.value.lower()
        if hasattr(emotion2, "value"):
            emotion2_str = emotion2.value.lower()

        coord1 = self.arousal_valence_map.get(
            emotion1_str, (ArousalDimension.MODERATE, ValenceDimension.NEUTRAL)
        )
        coord2 = self.arousal_valence_map.get(
            emotion2_str, (ArousalDimension.MODERATE, ValenceDimension.NEUTRAL)
        )

        # Convert to numeric values for distance calculation
        arousal_map = {
            ArousalDimension.LOW: 0,
            ArousalDimension.MODERATE: 1,
            ArousalDimension.HIGH: 2,
        }
        valence_map = {
            ValenceDimension.NEGATIVE: 0,
            ValenceDimension.NEUTRAL: 1,
            ValenceDimension.POSITIVE: 2,
        }

        arousal1, valence1 = arousal_map[coord1[0]], valence_map[coord1[1]]
        arousal2, valence2 = arousal_map[coord2[0]], valence_map[coord2[1]]

        # Calculate Euclidean distance
        distance = math.sqrt((arousal1 - arousal2) ** 2 + (valence1 - valence2) ** 2)
        return int(round(distance))

    def _infer_context_emotion(self, context: str) -> Optional[str]:
        """Infer appropriate emotion from context string."""
        context_lower = context.lower()

        # Simple keyword-based inference
        if any(
            word in context_lower
            for word in ["celebrate", "party", "success", "achievement"]
        ):
            return "happy"
        if any(
            word in context_lower for word in ["funeral", "loss", "tragedy", "breakup"]
        ):
            return "sad"
        if any(
            word in context_lower
            for word in ["argument", "conflict", "injustice", "frustration"]
        ):
            return "angry"
        if any(
            word in context_lower
            for word in ["meditation", "relaxation", "peaceful", "serene"]
        ):
            return "calm"
        if any(
            word in context_lower
            for word in ["meeting", "presentation", "formal", "business"]
        ):
            return "serious"

        return None


class EmotionVoiceController(VoiceTransformationController):
    """
    Main controller for emotional voice transformations.

    Implements Facade Pattern providing unified interface for emotional
    voice control with validation, transformation, and consistency assessment.
    """

    def __init__(
        self,
        characteristics_provider: Optional[EmotionalCharacteristicsProvider] = None,
        validation_service: Optional[VoiceParameterValidationService] = None,
        preview_service: Optional[VoicePreviewService] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize emotion voice controller."""
        characteristics_provider = (
            characteristics_provider or PsychologicalEmotionProvider()
        )
        try:
            if setup_logger and logger is None:
                logger = setup_logger(__name__, component="voice_customizer")
            else:
                logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            logger = logger or logging.getLogger(__name__)

        super().__init__(
            characteristics_provider, validation_service, preview_service, logger
        )

        self.naturalness_score = 0.0
        self.logger.info("Emotion Voice Controller initialized")

    def _create_result(self, request: Any) -> TransformationResult:
        """Create a transformation result object."""
        return EmotionTransformationResult(request=request)

    def _get_transformation_characteristics(
        self, request: EmotionTransformationRequest
    ) -> EmotionalCharacteristics:
        """Get emotional transformation characteristics, using cache if available."""
        return get_transformation_characteristics(
            request, self.characteristics_provider, self._transformation_cache, self.logger
        )

    def _apply_transformation(
        self,
        base_parameters: Dict[str, Any],
        characteristics: EmotionalCharacteristics,
        _request: EmotionTransformationRequest,
    ) -> Dict[str, Any]:
        """Apply emotional transformation to voice parameters."""
        return apply_transformation(base_parameters, characteristics)

    def _calculate_quality_metrics(
        self,
        result: TransformationResult,
        base_parameters: Dict[str, Any],
        transformed_parameters: Dict[str, Any],
        characteristics: Any,
    ) -> TransformationResult:
        """Calculate quality metrics."""
        result.emotional_quality = self._calculate_transformation_quality(
            base_parameters, transformed_parameters, characteristics
        )
        result.naturalness_score = characteristics.naturalness
        result.consistency_score = characteristics.consistency
        result.speaker_preservation = self._calculate_speaker_preservation(
            result.request, characteristics
        )
        return result

    def _generate_recommendations(
        self,
        request: EmotionTransformationRequest,
        characteristics: EmotionalCharacteristics,
        result: EmotionTransformationResult,
    ) -> List[str]:
        """Generate recommendations for improving emotion transformation."""
        recommendations = generate_common_recommendations(
            request, characteristics, result, "emotional_quality"
        )

        # Consistency-based recommendations
        if result.consistency_score < 0.6:
            recommendations.append(
                "Try STATIC dynamics for more consistent emotional expression"
            )

        # Emotion-specific recommendations
        target_emotion_str = str(request.target_emotion).lower()
        if (
            "angry" in target_emotion_str
            and request.intensity == EmotionIntensity.EXTREME
        ):
            recommendations.append(
                "EXTREME intensity with angry emotion may sound aggressive - "
                "consider STRONG intensity"
            )

        if (
            "happy" in target_emotion_str
            and request.intensity == EmotionIntensity.EXTREME
        ):
            recommendations.append(
                "EXTREME intensity with happy emotion may sound unnatural - "
                "consider STRONG intensity"
            )

        # Dynamics recommendations
        if request.dynamics == EmotionDynamics.DYNAMIC:
            recommendations.append(
                "DYNAMIC emotions may benefit from contextual variation in intensity"
            )

        # Characteristics-based recommendations
        if characteristics.consistency < 0.7:
            recommendations.append(
                "Low consistency detected - consider using STATIC dynamics"
            )

        return recommendations

    def _log_transformation_success(
        self, request: Any, result: TransformationResult
    ) -> None:
        """Log transformation success."""
        self.logger.info(
            "Emotion transformation completed: %s -> %s (quality: %.2f, consistency: %.2f)",
            request.source_emotion or "unknown",
            request.target_emotion,
            result.emotional_quality,
            result.consistency_score,
        )

    def get_emotion_presets(
        self, intensity: EmotionIntensity = EmotionIntensity.MODERATE
    ) -> Dict[str, EmotionalCharacteristics]:
        """Get predefined emotional characteristic presets."""
        return get_presets(
            intensity, self.characteristics_provider, EmotionalTone
        )

    def compare_emotion_transformations(
        self,
        base_parameters: Dict[str, Any],
        requests: List[EmotionTransformationRequest],
    ) -> List[Dict[str, Any]]:
        """Compare multiple emotion transformations and return results."""
        return compare_transformations(
            base_parameters, requests, self.transform_voice
        )

    def _calculate_transformation_quality(
        self,
        base_parameters: Dict[str, Any],
        transformed_parameters: Dict[str, Any],
        characteristics: EmotionalCharacteristics,
    ) -> float:
        """Calculate transformation quality score."""
        base_quality = characteristics.authenticity * characteristics.naturalness
        return calculate_transformation_quality(
            base_parameters, transformed_parameters, base_quality
        )

    def _calculate_speaker_preservation(
        self,
        request: EmotionTransformationRequest,
        characteristics: EmotionalCharacteristics,
    ) -> float:
        """Calculate speaker identity preservation score."""
        intensity_map = {
            EmotionIntensity.SUBTLE: 0.95,
            EmotionIntensity.MODERATE: 0.8,
            EmotionIntensity.STRONG: 0.6,
            EmotionIntensity.EXTREME: 0.4,
        }
        distance = 0
        if request.source_emotion:
            if hasattr(self.characteristics_provider, "_calculate_emotion_distance"):
                distance = self.characteristics_provider._calculate_emotion_distance(  # pylint: disable=protected-access
                    request.source_emotion, request.target_emotion
                )
            else:
                distance = 1

        return calculate_speaker_preservation(
            request=request,
            characteristics=characteristics,
            intensity_map=intensity_map,
            distance=distance,
            final_factor_name="authenticity",
        )

    def _calculate_compatibility_score(
        self,
        voice_parameters: Dict[str, Any],
        ideal_characteristics: EmotionalCharacteristics,
    ) -> float:
        """Calculate compatibility score between parameters and emotional characteristics."""
        scores = []

        # Pitch compatibility
        if "pitch" in voice_parameters:
            pitch_ratio = (
                voice_parameters["pitch"]
                / ideal_characteristics.fundamental_frequency_mean
            )
            pitch_score = 1.0 - abs(1.0 - pitch_ratio) * 0.3
            scores.append(max(0.0, min(1.0, pitch_score)))

        # Speed compatibility
        if "speed" in voice_parameters:
            speed_ratio = (
                voice_parameters["speed"] / ideal_characteristics.speech_rate
            )
            speed_score = 1.0 - abs(1.0 - speed_ratio) * 0.25
            scores.append(max(0.0, min(1.0, speed_score)))

        # Volume compatibility
        if "volume" in voice_parameters:
            volume_ratio = (
                voice_parameters["volume"] / ideal_characteristics.volume_dynamics
            )
            volume_score = 1.0 - abs(1.0 - volume_ratio) * 0.2
            scores.append(max(0.0, min(1.0, volume_score)))

        # Average compatibility score
        if scores:
            return sum(scores) / len(scores)

        return 0.5


def create_emotion_voice_controller(
    validation_service: Optional[VoiceParameterValidationService] = None,
    preview_service: Optional[VoicePreviewService] = None,
) -> EmotionVoiceController:
    """
    Factory function to create emotion voice controller with dependencies.

    Args:
        validation_service: Parameter validation service (optional)
        preview_service: Voice preview service (optional)

    Returns:
        EmotionVoiceController: Configured emotion voice controller
    """
    # Create characteristics provider
    characteristics_provider = PsychologicalEmotionProvider()

    return EmotionVoiceController(
        characteristics_provider=characteristics_provider,
        validation_service=validation_service,
        preview_service=preview_service,
    )
