"""
Age Group Voice Control System

Implements SF-032: Age Group Voice Control with age-appropriate prosody,
speaking patterns, vocal characteristics, and natural age progression
following Strategy and Factory patterns.

References:
- SF-032: Age Group Voice Control
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

# pylint: disable=too-many-lines
# Complex age control system with comprehensive characteristics

import logging
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

class AgeIntensity(Enum):
    """Intensity levels for age transformation."""
    MINIMAL = "minimal"
    MODERATE = "moderate"
    STRONG = "strong"
    EXTREME = "extreme"

from src.tts_storytelling.utils.common import (
    setup_logger,
    scale_parameter,
    calculate_safe_ratio,
    calculate_compatibility_score,
    get_presets,
    get_transformation_characteristics,
    apply_transformation,
    calculate_transformation_quality,
    calculate_speaker_preservation,
    generate_common_recommendations,
)
from src.tts_storytelling.core.voice_customizer import AgeGroup
from src.tts_storytelling.core.voice_validation import (
    VoiceParameterValidationService,
)
from src.tts_storytelling.core.voice_preview import VoicePreviewService
from src.tts_storytelling.utils.common_patterns import setup_core_logger
from src.tts_storytelling.core.voice_transformation import (
    TransformationResult,
    VoiceTransformationController,
)


class AgeTransformationType(Enum):
    """Types of age voice transformations."""

    NATURAL = "natural"  # Natural age-appropriate characteristics
    ENHANCED = "enhanced"  # Enhanced age features
    PROGRESSIVE = "progressive"  # Gradual age progression
    DRAMATIC = "dramatic"  # Dramatic age transformation
    SUBTLE = "subtle"  # Subtle age hints


class VocalMaturity(Enum):
    """Vocal maturity levels for age control."""

    DEVELOPING = "developing"  # Child/young voice development
    MATURE = "mature"  # Adult vocal maturity
    EXPERIENCED = "experienced"  # Middle-aged experience
    AGED = "aged"  # Elderly vocal changes


@dataclass
class AgeCharacteristics:  # pylint: disable=too-many-instance-attributes
    """
    Age-specific voice characteristics.

    Defines the acoustic properties and prosodic patterns that contribute
    to age perception in synthesized speech based on vocal development.
    """

    # Core age parameters
    fundamental_frequency: float = 1.0  # F0 scaling based on age
    formant_frequencies: float = 1.0  # Formant frequency shifts
    vocal_tract_length: float = 1.0  # Vocal tract size simulation

    # Prosodic patterns
    speech_rate: float = 1.0  # Age-appropriate speaking speed
    pause_frequency: float = 1.0  # Frequency of pauses
    pause_duration: float = 1.0  # Length of pauses
    intonation_patterns: float = 1.0  # Pitch variation patterns

    # Articulation characteristics
    consonant_clarity: float = 1.0  # Consonant precision
    vowel_stability: float = 1.0  # Vowel steadiness
    coarticulation_degree: float = 1.0  # Sound blending patterns

    # Vocal quality changes
    breathiness: float = 0.0  # Breathy voice quality (0-1)
    roughness: float = 0.0  # Voice roughness (0-1)
    tremor: float = 0.0  # Voice tremor/shakiness (0-1)
    vocal_effort: float = 1.0  # Vocal effort level

    # Cognitive-linguistic patterns
    sentence_complexity: float = 1.0  # Sentence structure complexity
    vocabulary_sophistication: float = 1.0  # Word choice complexity
    discourse_coherence: float = 1.0  # Narrative coherence

    # Physical constraints
    lung_capacity: float = 1.0  # Respiratory support
    muscle_coordination: float = 1.0  # Articulatory coordination
    hearing_compensation: float = 1.0  # Hearing-related adjustments

    # Metadata
    vocal_maturity: VocalMaturity = VocalMaturity.MATURE
    confidence: float = 1.0  # Transformation confidence
    naturalness: float = 1.0  # Perceived naturalness
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert characteristics to dictionary."""
        return {
            "fundamental_frequency": self.fundamental_frequency,
            "formant_frequencies": self.formant_frequencies,
            "vocal_tract_length": self.vocal_tract_length,
            "speech_rate": self.speech_rate,
            "pause_frequency": self.pause_frequency,
            "pause_duration": self.pause_duration,
            "intonation_patterns": self.intonation_patterns,
            "consonant_clarity": self.consonant_clarity,
            "vowel_stability": self.vowel_stability,
            "coarticulation_degree": self.coarticulation_degree,
            "breathiness": self.breathiness,
            "roughness": self.roughness,
            "tremor": self.tremor,
            "vocal_effort": self.vocal_effort,
            "sentence_complexity": self.sentence_complexity,
            "vocabulary_sophistication": self.vocabulary_sophistication,
            "discourse_coherence": self.discourse_coherence,
            "lung_capacity": self.lung_capacity,
            "muscle_coordination": self.muscle_coordination,
            "hearing_compensation": self.hearing_compensation,
            "vocal_maturity": self.vocal_maturity.value,
            "confidence": self.confidence,
            "naturalness": self.naturalness,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgeCharacteristics":
        """Create characteristics from dictionary."""
        # Convert vocal_maturity string back to enum
        if "vocal_maturity" in data and isinstance(data["vocal_maturity"], str):
            data["vocal_maturity"] = VocalMaturity(data["vocal_maturity"])

        return cls(**data)


@dataclass
class AgeTransformationRequest:  # pylint: disable=too-many-instance-attributes
    """
    Request for age-based voice transformation.

    Encapsulates all parameters needed for age-based voice
    transformation with validation and metadata tracking.
    """

    target_age_group: Union[AgeGroup, str]
    source_age_group: Optional[Union[AgeGroup, str]] = None
    transformation_type: AgeTransformationType = AgeTransformationType.NATURAL
    intensity: AgeIntensity = AgeIntensity.MODERATE
    preserve_speaker_identity: bool = True
    custom_characteristics: Optional[AgeCharacteristics] = None
    target_maturity: Optional[VocalMaturity] = None
    reference_voice: Optional[str] = None  # Reference voice ID
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validate and normalize request parameters."""
        # Normalize age group inputs
        if isinstance(self.target_age_group, str):
            self.target_age_group = self._normalize_age_string(self.target_age_group)

        if isinstance(self.source_age_group, str):
            self.source_age_group = self._normalize_age_string(self.source_age_group)

    def _normalize_age_string(self, age_str: str) -> Union[AgeGroup, str]:
        """Normalize age string to AgeGroup enum or standardized string."""
        if not AgeGroup:
            return age_str.lower()

        age_mapping = {
            "child": AgeGroup.CHILD,
            "children": AgeGroup.CHILD,
            "kid": AgeGroup.CHILD,
            "young": AgeGroup.YOUNG,
            "youth": AgeGroup.YOUNG,
            "teenager": AgeGroup.YOUNG,
            "teen": AgeGroup.YOUNG,
            "adult": AgeGroup.ADULT,
            "grown": AgeGroup.ADULT,
            "grownup": AgeGroup.ADULT,
            "middle": AgeGroup.ADULT,
            "middle-aged": AgeGroup.ADULT,
            "elderly": AgeGroup.ELDERLY,
            "old": AgeGroup.ELDERLY,
            "senior": AgeGroup.ELDERLY,
            "aged": AgeGroup.ELDERLY,
        }

        normalized = age_str.lower().strip().replace("-", "").replace("_", "")
        return age_mapping.get(normalized, AgeGroup.ADULT)


@dataclass
class AgeTransformationResult(
    TransformationResult
):  # pylint: disable=too-many-instance-attributes
    """
    Result of age-based voice transformation.

    Contains transformed voice parameters, quality metrics,
    and age-specific transformation metadata.
    """

    request: AgeTransformationRequest
    applied_characteristics: Optional[AgeCharacteristics] = None
    transformation_quality: float = 0.0  # 0-1 quality score
    naturalness_score: float = 0.0  # 0-1 naturalness score
    age_authenticity: float = 0.0  # 0-1 age authenticity score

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
                "transformation_quality": self.transformation_quality,
                "naturalness_score": self.naturalness_score,
                "age_authenticity": self.age_authenticity,
            }
        )
        return data


class AgeCharacteristicsProvider(ABC):
    """
    Abstract provider for age-specific voice characteristics.

    Implements Strategy Pattern for different approaches to defining
    age-appropriate voice characteristics and transformations.
    """

    @abstractmethod
    def get_characteristics(
        self, age_group: Union[AgeGroup, str], intensity: AgeIntensity
    ) -> AgeCharacteristics:
        """Get age-specific voice characteristics."""
        raise NotImplementedError

    @abstractmethod
    def get_transformation_matrix(
        self,
        source_age: Union[AgeGroup, str],
        target_age: Union[AgeGroup, str],
        intensity: AgeIntensity,
    ) -> AgeCharacteristics:
        """Get transformation characteristics between age groups."""
        raise NotImplementedError

    @abstractmethod
    def validate_transformation(
        self, request: AgeTransformationRequest
    ) -> Tuple[bool, List[str]]:
        """Validate if transformation is feasible and safe."""
        raise NotImplementedError


class StandardAgeProvider(AgeCharacteristicsProvider):
    """
    Standard provider for age voice characteristics.

    Implements research-based age voice characteristics with
    physiological accuracy and natural age progression patterns.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize standard age provider."""
        self.logger = setup_core_logger(
            __name__, logger, setup_logger, "voice_customizer"
        )

        # Research-based age characteristics
        self.base_characteristics = self._initialize_base_characteristics()
        self.intensity_curves = self._initialize_intensity_curves()
        self.maturity_mappings = self._initialize_maturity_mappings()

        self.logger.info("Standard Age Provider initialized")

    def _initialize_base_characteristics(self) -> Dict[str, AgeCharacteristics]:
        """Initialize research-based age characteristics."""
        return {
            "child": AgeCharacteristics(
                fundamental_frequency=1.4,  # Higher F0 (~200-400 Hz)
                formant_frequencies=1.15,  # Higher formants (smaller vocal tract)
                vocal_tract_length=0.7,  # Shorter vocal tract
                speech_rate=0.85,  # Slower speech development
                pause_frequency=1.2,  # More frequent pauses
                pause_duration=0.9,  # Shorter pause duration
                intonation_patterns=1.3,  # More varied intonation
                consonant_clarity=0.8,  # Developing articulation
                vowel_stability=0.85,  # Less stable vowels
                coarticulation_degree=1.2,  # More coarticulation
                breathiness=0.1,  # Some breathiness
                roughness=0.05,  # Minimal roughness
                tremor=0.0,  # No tremor
                vocal_effort=0.9,  # Less vocal control
                sentence_complexity=0.7,  # Simpler sentences
                vocabulary_sophistication=0.6,  # Basic vocabulary
                discourse_coherence=0.8,  # Developing coherence
                lung_capacity=0.7,  # Smaller lung capacity
                muscle_coordination=0.8,  # Developing coordination
                hearing_compensation=1.0,  # Normal hearing
                vocal_maturity=VocalMaturity.DEVELOPING,
                confidence=0.9,
                naturalness=0.95,
            ),
            "young": AgeCharacteristics(
                fundamental_frequency=1.15,  # Moderately higher F0 (~150-250 Hz)
                formant_frequencies=1.05,  # Slightly higher formants
                vocal_tract_length=0.9,  # Nearly adult size
                speech_rate=1.1,  # Faster speech
                pause_frequency=0.9,  # Fewer pauses
                pause_duration=0.8,  # Shorter pauses
                intonation_patterns=1.2,  # Expressive intonation
                consonant_clarity=0.95,  # Good articulation
                vowel_stability=0.95,  # Stable vowels
                coarticulation_degree=1.05,  # Moderate coarticulation
                breathiness=0.05,  # Minimal breathiness
                roughness=0.02,  # Very little roughness
                tremor=0.0,  # No tremor
                vocal_effort=1.05,  # Good vocal control
                sentence_complexity=0.9,  # Complex sentences
                vocabulary_sophistication=0.85,  # Developing vocabulary
                discourse_coherence=0.9,  # Good coherence
                lung_capacity=0.95,  # Nearly full capacity
                muscle_coordination=0.95,  # Good coordination
                hearing_compensation=1.0,  # Normal hearing
                vocal_maturity=VocalMaturity.MATURE,
                confidence=0.95,
                naturalness=0.98,
            ),
            "adult": AgeCharacteristics(
                fundamental_frequency=1.0,  # Standard F0 (~100-200 Hz)
                formant_frequencies=1.0,  # Standard formants
                vocal_tract_length=1.0,  # Full adult size
                speech_rate=1.0,  # Standard speech rate
                pause_frequency=1.0,  # Standard pausing
                pause_duration=1.0,  # Standard pause length
                intonation_patterns=1.0,  # Standard intonation
                consonant_clarity=1.0,  # Clear articulation
                vowel_stability=1.0,  # Stable vowels
                coarticulation_degree=1.0,  # Standard coarticulation
                breathiness=0.02,  # Minimal breathiness
                roughness=0.01,  # Minimal roughness
                tremor=0.0,  # No tremor
                vocal_effort=1.0,  # Optimal vocal control
                sentence_complexity=1.0,  # Complex sentences
                vocabulary_sophistication=1.0,  # Rich vocabulary
                discourse_coherence=1.0,  # Good coherence
                lung_capacity=1.0,  # Full capacity
                muscle_coordination=1.0,  # Optimal coordination
                hearing_compensation=1.0,  # Normal hearing
                vocal_maturity=VocalMaturity.EXPERIENCED,
                confidence=1.0,
                naturalness=1.0,
            ),
            "elderly": AgeCharacteristics(
                fundamental_frequency=0.9,  # Slightly lower F0 (age-related changes)
                formant_frequencies=0.95,  # Slightly lower formants
                vocal_tract_length=1.05,  # Slight changes in vocal tract
                speech_rate=0.85,  # Slower speech
                pause_frequency=1.3,  # More frequent pauses
                pause_duration=1.4,  # Longer pauses
                intonation_patterns=0.9,  # Reduced intonation range
                consonant_clarity=0.9,  # Slightly reduced clarity
                vowel_stability=0.85,  # Less stable vowels
                coarticulation_degree=0.9,  # Reduced coarticulation
                breathiness=0.15,  # Increased breathiness
                roughness=0.1,  # Some roughness
                tremor=0.05,  # Slight tremor
                vocal_effort=0.85,  # Reduced vocal effort
                sentence_complexity=0.95,  # Slightly simpler sentences
                vocabulary_sophistication=1.1,  # Rich vocabulary from experience
                discourse_coherence=0.9,  # Good but slower coherence
                lung_capacity=0.8,  # Reduced lung capacity
                muscle_coordination=0.85,  # Reduced coordination
                hearing_compensation=0.9,  # Potential hearing changes
                vocal_maturity=VocalMaturity.AGED,
                confidence=0.9,
                naturalness=0.95,
            ),
        }

    def _initialize_intensity_curves(self) -> Dict[str, float]:
        """Initialize intensity scaling curves."""
        return {
            AgeIntensity.MINIMAL.value: 0.25,
            AgeIntensity.MODERATE.value: 0.5,
            AgeIntensity.STRONG.value: 0.75,
            AgeIntensity.EXTREME.value: 0.95,
        }

    def _initialize_maturity_mappings(self) -> Dict[str, VocalMaturity]:
        """Initialize age group to vocal maturity mappings."""
        return {
            "child": VocalMaturity.DEVELOPING,
            "young": VocalMaturity.MATURE,
            "adult": VocalMaturity.EXPERIENCED,
            "elderly": VocalMaturity.AGED,
        }

    def get_characteristics(
        self, age_group: Union[AgeGroup, str], intensity: AgeIntensity
    ) -> AgeCharacteristics:
        """Get age-specific voice characteristics with intensity scaling."""
        # Normalize age group
        if hasattr(age_group, "value"):
            age_key = age_group.value.lower()
        else:
            age_key = str(age_group).lower()

        # Get base characteristics
        base_chars = self.base_characteristics.get(
            age_key, self.base_characteristics["adult"]
        )

        # Apply intensity scaling
        intensity_factor = self.intensity_curves.get(intensity.value, 0.5)
        scaled_chars = self._apply_intensity_scaling(base_chars, intensity_factor)

        self.logger.debug(
            "Generated %s characteristics with %s intensity",
            age_key,
            intensity.value,
        )

        return scaled_chars

    def get_transformation_matrix(
        self,
        source_age: Union[AgeGroup, str],
        target_age: Union[AgeGroup, str],
        intensity: AgeIntensity,
    ) -> AgeCharacteristics:
        """Calculate transformation between age groups."""
        # Get source and target characteristics
        source_chars = self.get_characteristics(source_age, AgeIntensity.MODERATE)
        target_chars = self.get_characteristics(target_age, intensity)

        # Calculate transformation delta
        transformation = AgeCharacteristics(
            fundamental_frequency=self._calculate_safe_ratio(
                target_chars.fundamental_frequency, source_chars.fundamental_frequency
            ),
            formant_frequencies=self._calculate_safe_ratio(
                target_chars.formant_frequencies, source_chars.formant_frequencies
            ),
            vocal_tract_length=self._calculate_safe_ratio(
                target_chars.vocal_tract_length, source_chars.vocal_tract_length
            ),
            speech_rate=self._calculate_safe_ratio(
                target_chars.speech_rate, source_chars.speech_rate
            ),
            pause_frequency=self._calculate_safe_ratio(
                target_chars.pause_frequency, source_chars.pause_frequency
            ),
            pause_duration=self._calculate_safe_ratio(
                target_chars.pause_duration, source_chars.pause_duration
            ),
            intonation_patterns=self._calculate_safe_ratio(
                target_chars.intonation_patterns, source_chars.intonation_patterns
            ),
            consonant_clarity=self._calculate_safe_ratio(
                target_chars.consonant_clarity, source_chars.consonant_clarity
            ),
            vowel_stability=self._calculate_safe_ratio(
                target_chars.vowel_stability, source_chars.vowel_stability
            ),
            coarticulation_degree=self._calculate_safe_ratio(
                target_chars.coarticulation_degree, source_chars.coarticulation_degree
            ),
            breathiness=target_chars.breathiness,
            roughness=target_chars.roughness,
            tremor=target_chars.tremor,
            vocal_effort=self._calculate_safe_ratio(
                target_chars.vocal_effort, source_chars.vocal_effort
            ),
            sentence_complexity=self._calculate_safe_ratio(
                target_chars.sentence_complexity, source_chars.sentence_complexity
            ),
            vocabulary_sophistication=self._calculate_safe_ratio(
                target_chars.vocabulary_sophistication,
                source_chars.vocabulary_sophistication,
            ),
            discourse_coherence=self._calculate_safe_ratio(
                target_chars.discourse_coherence, source_chars.discourse_coherence
            ),
            lung_capacity=self._calculate_safe_ratio(
                target_chars.lung_capacity, source_chars.lung_capacity
            ),
            muscle_coordination=self._calculate_safe_ratio(
                target_chars.muscle_coordination, source_chars.muscle_coordination
            ),
            hearing_compensation=self._calculate_safe_ratio(
                target_chars.hearing_compensation, source_chars.hearing_compensation
            ),
            vocal_maturity=target_chars.vocal_maturity,
            confidence=min(source_chars.confidence, target_chars.confidence),
            naturalness=self._calculate_transformation_naturalness(
                source_age, target_age, intensity
            ),
            metadata={
                "source_age": str(source_age),
                "target_age": str(target_age),
                "transformation_type": "age_progression",
            },
        )

        self.logger.info(
            "Calculated age transformation from %s to %s with %s intensity",
            source_age,
            target_age,
            intensity.value,
        )

        return transformation

    def validate_transformation(
        self, request: AgeTransformationRequest
    ) -> Tuple[bool, List[str]]:
        """Validate age transformation request for safety and feasibility."""
        warnings = []

        # Check for extreme transformations
        if request.intensity == AgeIntensity.EXTREME:
            warnings.append("Extreme age transformation may reduce voice naturalness")

        # Check for dramatic age differences
        if request.source_age_group and request.target_age_group:
            age_distance = self._calculate_age_distance(
                request.source_age_group, request.target_age_group
            )
            if age_distance > 2:  # More than 2 age groups apart
                warnings.append(
                    "Large age difference may result in unnatural voice transformation"
                )

        # Check for conflicting parameters
        if (
            request.transformation_type == AgeTransformationType.SUBTLE
            and request.intensity == AgeIntensity.EXTREME
        ):
            warnings.append(
                "Extreme intensity with subtle transformation type may be contradictory"
            )

        # Check elderly transformations with high intensity
        target_age_str = str(request.target_age_group).lower()
        if "elderly" in target_age_str and request.intensity in [
            AgeIntensity.STRONG,
            AgeIntensity.EXTREME,
        ]:
            warnings.append(
                "High intensity elderly transformation may introduce excessive vocal artifacts"
            )

        # Always valid (warnings don't prevent transformation)
        is_valid = True

        return is_valid, warnings

    def _apply_intensity_scaling(
        self, base_chars: AgeCharacteristics, intensity_factor: float
    ) -> AgeCharacteristics:
        """Apply intensity scaling to age characteristics."""
        # Create new characteristics with intensity scaling
        scaled = AgeCharacteristics(
            fundamental_frequency=self._scale_parameter(
                base_chars.fundamental_frequency, intensity_factor, 1.0
            ),
            formant_frequencies=self._scale_parameter(
                base_chars.formant_frequencies, intensity_factor, 1.0
            ),
            vocal_tract_length=self._scale_parameter(
                base_chars.vocal_tract_length, intensity_factor, 1.0
            ),
            speech_rate=self._scale_parameter(
                base_chars.speech_rate, intensity_factor, 1.0
            ),
            pause_frequency=self._scale_parameter(
                base_chars.pause_frequency, intensity_factor, 1.0
            ),
            pause_duration=self._scale_parameter(
                base_chars.pause_duration, intensity_factor, 1.0
            ),
            intonation_patterns=self._scale_parameter(
                base_chars.intonation_patterns, intensity_factor, 1.0
            ),
            consonant_clarity=self._scale_parameter(
                base_chars.consonant_clarity, intensity_factor, 1.0
            ),
            vowel_stability=self._scale_parameter(
                base_chars.vowel_stability, intensity_factor, 1.0
            ),
            coarticulation_degree=self._scale_parameter(
                base_chars.coarticulation_degree, intensity_factor, 1.0
            ),
            breathiness=base_chars.breathiness * intensity_factor,
            roughness=base_chars.roughness * intensity_factor,
            tremor=base_chars.tremor * intensity_factor,
            vocal_effort=self._scale_parameter(
                base_chars.vocal_effort, intensity_factor, 1.0
            ),
            sentence_complexity=self._scale_parameter(
                base_chars.sentence_complexity, intensity_factor, 1.0
            ),
            vocabulary_sophistication=self._scale_parameter(
                base_chars.vocabulary_sophistication, intensity_factor, 1.0
            ),
            discourse_coherence=self._scale_parameter(
                base_chars.discourse_coherence, intensity_factor, 1.0
            ),
            lung_capacity=self._scale_parameter(
                base_chars.lung_capacity, intensity_factor, 1.0
            ),
            muscle_coordination=self._scale_parameter(
                base_chars.muscle_coordination, intensity_factor, 1.0
            ),
            hearing_compensation=self._scale_parameter(
                base_chars.hearing_compensation, intensity_factor, 1.0
            ),
            vocal_maturity=base_chars.vocal_maturity,
            confidence=base_chars.confidence * (1.0 - intensity_factor * 0.1),
            naturalness=base_chars.naturalness * (1.0 - intensity_factor * 0.15),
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
        source_age: Union[AgeGroup, str],
        target_age: Union[AgeGroup, str],
        intensity: AgeIntensity,
    ) -> float:
        """Calculate expected naturalness for age transformation."""
        # Same age transformation
        if source_age == target_age:
            # Handle enum or string intensity values
            if hasattr(intensity, "value"):
                intensity_val = 0.5 if intensity.value == "moderate" else 0.2
            else:
                intensity_val = 0.5
            return 1.0 - intensity_val * 0.1

        # Cross-age transformation
        age_distance = self._calculate_age_distance(source_age, target_age)

        intensity_penalty = {
            AgeIntensity.MINIMAL: 0.05,
            AgeIntensity.MODERATE: 0.15,
            AgeIntensity.STRONG: 0.3,
            AgeIntensity.EXTREME: 0.5,
        }

        base_naturalness = 0.95 - (age_distance * 0.1)  # Distance penalty
        penalty = intensity_penalty.get(intensity, 0.15)

        return max(0.3, base_naturalness - penalty)

    def _calculate_age_distance(
        self, age1: Union[AgeGroup, str], age2: Union[AgeGroup, str]
    ) -> int:
        """Calculate distance between age groups."""
        age_order = ["child", "young", "adult", "elderly"]

        # Normalize age strings
        age1_str = str(age1).lower()
        age2_str = str(age2).lower()

        # Handle enum values
        if hasattr(age1, "value"):
            age1_str = age1.value.lower()
        if hasattr(age2, "value"):
            age2_str = age2.value.lower()

        try:
            idx1 = age_order.index(age1_str)
            idx2 = age_order.index(age2_str)
            return abs(idx1 - idx2)
        except ValueError:
            return 1  # Default distance for unknown ages


class AgeVoiceController(VoiceTransformationController):
    """
    Main controller for age-based voice transformations.

    Implements Facade Pattern providing unified interface for age
    voice control with validation, transformation, and quality assessment.
    """

    def __init__(
        self,
        characteristics_provider: Optional[AgeCharacteristicsProvider] = None,
        validation_service: Optional[VoiceParameterValidationService] = None,
        preview_service: Optional[VoicePreviewService] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize age voice controller."""
        characteristics_provider = characteristics_provider or StandardAgeProvider()
        logger = setup_core_logger(
            __name__, logger, setup_logger, "voice_customizer"
        )
        super().__init__(
            characteristics_provider, validation_service, preview_service, logger
        )

        self.logger.info("Age Voice Controller initialized")

    def _create_result(self, request: Any) -> TransformationResult:
        """Create a transformation result object."""
        return AgeTransformationResult(request=request)

    def _get_transformation_characteristics(
        self, request: AgeTransformationRequest
    ) -> AgeCharacteristics:
        """Get age transformation characteristics, using cache if available."""
        return get_transformation_characteristics(
            request, self.characteristics_provider, self._transformation_cache, self.logger
        )

    def _apply_transformation(
        self,
        base_parameters: Dict[str, Any],
        characteristics: AgeCharacteristics,
        _request: AgeTransformationRequest,
    ) -> Dict[str, Any]:
        """Apply age transformation to voice parameters."""
        return apply_transformation(base_parameters, characteristics)

    def _calculate_quality_metrics(
        self,
        result: TransformationResult,
        base_parameters: Dict[str, Any],
        transformed_parameters: Dict[str, Any],
        characteristics: Any,
    ) -> TransformationResult:
        """Calculate quality metrics."""
        result.transformation_quality = self._calculate_transformation_quality(
            base_parameters, transformed_parameters, characteristics
        )
        result.naturalness_score = characteristics.naturalness
        result.age_authenticity = self._calculate_age_authenticity(
            result.request, characteristics
        )
        result.speaker_preservation = self._calculate_speaker_preservation(
            result.request, characteristics
        )
        return result

    def _generate_recommendations(
        self,
        request: AgeTransformationRequest,
        characteristics: AgeCharacteristics,
        result: AgeTransformationResult,
    ) -> List[str]:
        """Generate recommendations for improving age transformation."""
        recommendations = generate_common_recommendations(
            request, characteristics, result, "transformation_quality"
        )

        # Authenticity-based recommendations
        if result.age_authenticity < 0.6:
            recommendations.append(
                "Try NATURAL transformation type for more authentic age characteristics"
            )

        # Age-specific recommendations
        target_age_str = str(request.target_age_group).lower()
        if "elderly" in target_age_str and request.intensity == AgeIntensity.EXTREME:
            recommendations.append(
                "EXTREME intensity with elderly voice may introduce excessive tremor and roughness"
            )

        if "child" in target_age_str and request.intensity == AgeIntensity.EXTREME:
            recommendations.append(
                "EXTREME intensity with child voice may sound unnatural - consider STRONG intensity"
            )

        # Transformation type recommendations
        if request.transformation_type == AgeTransformationType.DRAMATIC:
            recommendations.append(
                "DRAMATIC transformation may benefit from gradual intensity progression"
            )

        return recommendations

    def _log_transformation_success(
        self, request: Any, result: TransformationResult
    ) -> None:
        """Log transformation success."""
        self.logger.info(
            "Age transformation completed: %s -> %s (quality: %.2f, authenticity: %.2f)",
            request.source_age_group or "unknown",
            request.target_age_group,
            result.transformation_quality,
            result.age_authenticity,
        )

    def get_age_presets(
        self, intensity: AgeIntensity = AgeIntensity.MODERATE
    ) -> Dict[str, AgeCharacteristics]:
        """Get predefined age characteristic presets."""
        return get_presets(
            intensity, self.characteristics_provider, AgeGroup
        )

    def compare_age_transformations(
        self,
        base_parameters: Dict[str, Any],
        target_ages: List[Union[AgeGroup, str]],
        intensity: AgeIntensity = AgeIntensity.MODERATE,
    ) -> Dict[str, AgeTransformationResult]:
        """Compare transformations to multiple target ages."""
        results = {}

        for target_age in target_ages:
            request = AgeTransformationRequest(
                target_age_group=target_age,
                intensity=intensity,
                transformation_type=AgeTransformationType.NATURAL,
            )

            result = self.transform_voice(
                base_parameters, request, validate_result=False
            )
            age_key = (
                target_age.value if hasattr(target_age, "value") else str(target_age)
            )
            results[age_key] = result

        self.logger.info(
            "Compared age transformations for %d age groups", len(target_ages)
        )
        return results

    def _calculate_transformation_quality(
        self,
        base_parameters: Dict[str, Any],
        transformed_parameters: Dict[str, Any],
        characteristics: AgeCharacteristics,
    ) -> float:
        """Calculate transformation quality score."""
        base_quality = characteristics.confidence * characteristics.naturalness
        return calculate_transformation_quality(
            base_parameters, transformed_parameters, base_quality
        )

    def _calculate_age_authenticity(
        self, request: AgeTransformationRequest, characteristics: AgeCharacteristics
    ) -> float:
        """Calculate age authenticity score."""
        # Base authenticity from characteristics naturalness
        authenticity = characteristics.naturalness

        # Bonus for appropriate vocal maturity
        target_age_str = str(request.target_age_group).lower()
        expected_maturity = self.characteristics_provider.maturity_mappings.get(
            target_age_str, VocalMaturity.MATURE
        )

        if characteristics.vocal_maturity == expected_maturity:
            authenticity += 0.1

        # Penalty for conflicting transformations
        if (
            request.transformation_type == AgeTransformationType.SUBTLE
            and request.intensity in [AgeIntensity.STRONG, AgeIntensity.EXTREME]
        ):
            authenticity -= 0.2

        return max(0.0, min(1.0, authenticity))

    def _calculate_speaker_preservation(
        self, request: AgeTransformationRequest, characteristics: AgeCharacteristics
    ) -> float:
        """Calculate speaker identity preservation score."""
        intensity_map = {
            AgeIntensity.MINIMAL: 0.95,
            AgeIntensity.MODERATE: 0.8,
            AgeIntensity.STRONG: 0.6,
            AgeIntensity.EXTREME: 0.3,
        }
        distance = 0
        if request.source_age_group:
            if hasattr(self.characteristics_provider, "_calculate_age_distance"):
                distance = self.characteristics_provider._calculate_age_distance(  # pylint: disable=protected-access
                    request.source_age_group, request.target_age_group
                )
            else:
                distance = 1

        return calculate_speaker_preservation(
            request=request,
            characteristics=characteristics,
            intensity_map=intensity_map,
            distance=distance,
            final_factor_name="confidence",
        )

    def _calculate_compatibility_score(
        self,
        voice_parameters: Dict[str, Any],
        ideal_characteristics: AgeCharacteristics,
    ) -> float:
        """Calculate compatibility score between parameters and age characteristics."""
        return calculate_compatibility_score(voice_parameters, ideal_characteristics)


def create_age_voice_controller(
    validation_service: Optional[VoiceParameterValidationService] = None,
    preview_service: Optional[VoicePreviewService] = None,
) -> AgeVoiceController:
    """
    Factory function to create age voice controller with dependencies.

    Args:
        validation_service: Parameter validation service (optional)
        preview_service: Voice preview service (optional)

    Returns:
        AgeVoiceController: Configured age voice controller
    """
    # Create characteristics provider
    characteristics_provider = StandardAgeProvider()

    return AgeVoiceController(
        characteristics_provider=characteristics_provider,
        validation_service=validation_service,
        preview_service=preview_service,
    )
