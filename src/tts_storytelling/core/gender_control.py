"""
Gender Voice Control System

Implements SF-031: Gender Voice Control with gender specification,
cross-gender transformation support, and natural gender-appropriate
voice characteristics following Strategy and Factory patterns.

References:
- SF-031: Gender Voice Control
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""
# pylint: disable=too-many-lines
# Complex gender control system with comprehensive characteristics

import logging
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

from src.tts_storytelling.utils.common import (
    setup_logger,
    scale_parameter,
    calculate_safe_ratio,
    calculate_transformation_quality,
    calculate_compatibility_score,
)
from src.tts_storytelling.core.voice_customizer import Gender
from src.tts_storytelling.core.voice_validation import (
    VoiceParameterValidationService,
)
from src.tts_storytelling.core.voice_preview import VoicePreviewService


class GenderTransformationType(Enum):
    """Types of gender voice transformations."""

    NATURAL = "natural"  # Natural gender-appropriate characteristics
    ENHANCED = "enhanced"  # Enhanced gender features
    NEUTRAL = "neutral"  # Gender-neutral voice
    CROSSOVER = "crossover"  # Cross-gender transformation
    SUBTLE = "subtle"  # Subtle gender hints


class GenderIntensity(Enum):
    """Intensity levels for gender transformation."""

    MINIMAL = "minimal"  # 10-30% transformation
    MODERATE = "moderate"  # 30-60% transformation
    STRONG = "strong"  # 60-85% transformation
    EXTREME = "extreme"  # 85-100% transformation


@dataclass
class GenderCharacteristics:  # pylint: disable=too-many-instance-attributes
    """
    Gender-specific voice characteristics.

    Defines the acoustic properties and parameters that contribute
    to gender perception in synthesized speech.
    """

    # Core gender parameters
    fundamental_frequency: float = 1.0  # F0 scaling (pitch)
    formant_shift: float = 1.0  # Formant frequency shift
    voice_quality: str = "modal"  # modal, breathy, creaky

    # Prosodic features
    intonation_range: float = 1.0  # Pitch variation range
    speech_rate: float = 1.0  # Speaking speed
    pause_patterns: float = 1.0  # Pause frequency/duration

    # Articulation features
    consonant_precision: float = 1.0  # Consonant clarity
    vowel_space: float = 1.0  # Vowel articulation space
    coarticulation: float = 1.0  # Sound blending

    # Vocal effort and dynamics
    vocal_effort: float = 1.0  # Overall vocal intensity
    dynamic_range: float = 1.0  # Volume variation
    breathiness: float = 0.0  # Breathy voice quality (0-1)

    # Metadata
    confidence: float = 1.0  # Transformation confidence
    naturalness: float = 1.0  # Perceived naturalness
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert characteristics to dictionary."""
        return {
            "fundamental_frequency": self.fundamental_frequency,
            "formant_shift": self.formant_shift,
            "voice_quality": self.voice_quality,
            "intonation_range": self.intonation_range,
            "speech_rate": self.speech_rate,
            "pause_patterns": self.pause_patterns,
            "consonant_precision": self.consonant_precision,
            "vowel_space": self.vowel_space,
            "coarticulation": self.coarticulation,
            "vocal_effort": self.vocal_effort,
            "dynamic_range": self.dynamic_range,
            "breathiness": self.breathiness,
            "confidence": self.confidence,
            "naturalness": self.naturalness,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GenderCharacteristics":
        """Create characteristics from dictionary."""
        return cls(**data)


@dataclass
class GenderTransformationRequest:  # pylint: disable=too-many-instance-attributes
    """
    Request for gender voice transformation.

    Encapsulates all parameters needed for gender-based voice
    transformation with validation and metadata tracking.
    """

    target_gender: Union[Gender, str]
    source_gender: Optional[Union[Gender, str]] = None
    transformation_type: GenderTransformationType = GenderTransformationType.NATURAL
    intensity: GenderIntensity = GenderIntensity.MODERATE
    preserve_speaker_identity: bool = True
    custom_characteristics: Optional[GenderCharacteristics] = None
    reference_voice: Optional[str] = None  # Reference voice ID
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validate and normalize request parameters."""
        # Normalize gender inputs
        if isinstance(self.target_gender, str):
            self.target_gender = self._normalize_gender_string(self.target_gender)

        if isinstance(self.source_gender, str):
            self.source_gender = self._normalize_gender_string(self.source_gender)

    def _normalize_gender_string(self, gender_str: str) -> Union[Gender, str]:
        """Normalize gender string to Gender enum or standardized string."""
        if not Gender:
            return gender_str.lower()

        gender_mapping = {
            "male": Gender.MALE,
            "female": Gender.FEMALE,
            "neutral": Gender.NEUTRAL,
            "man": Gender.MALE,
            "woman": Gender.FEMALE,
            "masculine": Gender.MALE,
            "feminine": Gender.FEMALE,
            "androgynous": Gender.NEUTRAL,
            "nonbinary": Gender.NEUTRAL,
            "nb": Gender.NEUTRAL,
        }

        normalized = gender_str.lower().strip()
        return gender_mapping.get(normalized, Gender.NEUTRAL)


@dataclass
class GenderTransformationResult:  # pylint: disable=too-many-instance-attributes
    """
    Result of gender voice transformation.

    Contains transformed voice parameters, quality metrics,
    and transformation metadata for analysis and refinement.
    """

    request: GenderTransformationRequest
    success: bool = False
    transformed_parameters: Optional[Dict[str, Any]] = None
    applied_characteristics: Optional[GenderCharacteristics] = None
    transformation_quality: float = 0.0  # 0-1 quality score
    naturalness_score: float = 0.0  # 0-1 naturalness score
    speaker_preservation: float = 0.0  # 0-1 identity preservation
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    processing_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "transformed_parameters": self.transformed_parameters,
            "applied_characteristics": (
                self.applied_characteristics.to_dict()
                if self.applied_characteristics
                else None
            ),
            "transformation_quality": self.transformation_quality,
            "naturalness_score": self.naturalness_score,
            "speaker_preservation": self.speaker_preservation,
            "warnings": self.warnings,
            "recommendations": self.recommendations,
            "processing_time": self.processing_time,
            "metadata": self.metadata,
        }


class GenderCharacteristicsProvider(ABC):
    """
    Abstract provider for gender-specific voice characteristics.

    Implements Strategy Pattern for different approaches to defining
    gender-appropriate voice characteristics and transformations.
    """

    @abstractmethod
    def get_characteristics(
        self, gender: Union[Gender, str], intensity: GenderIntensity
    ) -> GenderCharacteristics:
        """Get gender-specific voice characteristics."""
        raise NotImplementedError

    @abstractmethod
    def get_transformation_matrix(
        self,
        source_gender: Union[Gender, str],
        target_gender: Union[Gender, str],
        intensity: GenderIntensity,
    ) -> GenderCharacteristics:
        """Get transformation characteristics between genders."""
        raise NotImplementedError

    @abstractmethod
    def validate_transformation(
        self, request: GenderTransformationRequest
    ) -> Tuple[bool, List[str]]:
        """Validate if transformation is feasible and safe."""
        raise NotImplementedError


class StandardGenderProvider(GenderCharacteristicsProvider):
    """
    Standard provider for gender voice characteristics.

    Implements research-based gender voice characteristics with
    configurable intensity levels and natural transformation curves.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize standard gender provider."""
        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Research-based gender characteristics
        self.base_characteristics = self._initialize_base_characteristics()
        self.intensity_curves = self._initialize_intensity_curves()

        self.logger.info("Standard Gender Provider initialized")

    def _initialize_base_characteristics(self) -> Dict[str, GenderCharacteristics]:
        """Initialize research-based gender characteristics."""
        return {
            "male": GenderCharacteristics(
                fundamental_frequency=0.85,  # Lower F0 (~85-180 Hz)
                formant_shift=0.95,  # Slightly lower formants
                voice_quality="modal",
                intonation_range=0.9,  # Less pitch variation
                speech_rate=1.05,  # Slightly faster
                pause_patterns=0.95,  # Fewer, shorter pauses
                consonant_precision=0.95,  # Less precise articulation
                vowel_space=0.9,  # More central vowels
                coarticulation=1.1,  # More sound blending
                vocal_effort=1.1,  # Higher vocal effort
                dynamic_range=1.05,  # More volume variation
                breathiness=0.1,  # Minimal breathiness
                confidence=1.0,
                naturalness=1.0,
            ),
            "female": GenderCharacteristics(
                fundamental_frequency=1.2,  # Higher F0 (~165-265 Hz)
                formant_shift=1.05,  # Slightly higher formants
                voice_quality="modal",
                intonation_range=1.15,  # More pitch variation
                speech_rate=0.98,  # Slightly slower
                pause_patterns=1.05,  # More frequent pauses
                consonant_precision=1.05,  # More precise articulation
                vowel_space=1.1,  # More peripheral vowels
                coarticulation=0.95,  # Less sound blending
                vocal_effort=0.95,  # Lower vocal effort
                dynamic_range=1.1,  # More dynamic expression
                breathiness=0.15,  # Slight breathiness
                confidence=1.0,
                naturalness=1.0,
            ),
            "neutral": GenderCharacteristics(
                fundamental_frequency=1.0,  # Neutral F0 (~150-200 Hz)
                formant_shift=1.0,  # Neutral formants
                voice_quality="modal",
                intonation_range=1.0,  # Moderate pitch variation
                speech_rate=1.0,  # Standard speech rate
                pause_patterns=1.0,  # Standard pausing
                consonant_precision=1.0,  # Standard articulation
                vowel_space=1.0,  # Standard vowel space
                coarticulation=1.0,  # Standard coarticulation
                vocal_effort=1.0,  # Standard vocal effort
                dynamic_range=1.0,  # Standard dynamics
                breathiness=0.05,  # Minimal breathiness
                confidence=1.0,
                naturalness=1.0,
            ),
        }

    def _initialize_intensity_curves(self) -> Dict[str, float]:
        """Initialize intensity scaling curves."""
        return {
            GenderIntensity.MINIMAL.value: 0.2,
            GenderIntensity.MODERATE.value: 0.5,
            GenderIntensity.STRONG.value: 0.75,
            GenderIntensity.EXTREME.value: 0.95,
        }

    def get_characteristics(
        self, gender: Union[Gender, str], intensity: GenderIntensity
    ) -> GenderCharacteristics:
        """Get gender-specific voice characteristics with intensity scaling."""
        # Normalize gender
        if hasattr(gender, "value"):
            gender_key = gender.value.lower()
        else:
            gender_key = str(gender).lower()

        # Get base characteristics
        base_chars = self.base_characteristics.get(
            gender_key, self.base_characteristics["neutral"]
        )

        # Apply intensity scaling
        intensity_factor = self.intensity_curves.get(intensity.value, 0.5)
        scaled_chars = self._apply_intensity_scaling(base_chars, intensity_factor)

        self.logger.debug(
            "Generated %s characteristics with %s intensity",
            gender_key,
            intensity.value,
        )

        return scaled_chars

    def get_transformation_matrix(
        self,
        source_gender: Union[Gender, str],
        target_gender: Union[Gender, str],
        intensity: GenderIntensity,
    ) -> GenderCharacteristics:
        """Calculate transformation between genders."""
        # Get source and target characteristics
        source_chars = self.get_characteristics(source_gender, GenderIntensity.MODERATE)
        target_chars = self.get_characteristics(target_gender, intensity)

        # Calculate transformation delta
        transformation = GenderCharacteristics(
            fundamental_frequency=self._calculate_safe_ratio(
                target_chars.fundamental_frequency, source_chars.fundamental_frequency
            ),
            formant_shift=self._calculate_safe_ratio(
                target_chars.formant_shift, source_chars.formant_shift
            ),
            voice_quality=target_chars.voice_quality,
            intonation_range=self._calculate_safe_ratio(
                target_chars.intonation_range, source_chars.intonation_range
            ),
            speech_rate=self._calculate_safe_ratio(
                target_chars.speech_rate, source_chars.speech_rate
            ),
            pause_patterns=self._calculate_safe_ratio(
                target_chars.pause_patterns, source_chars.pause_patterns
            ),
            consonant_precision=self._calculate_safe_ratio(
                target_chars.consonant_precision, source_chars.consonant_precision
            ),
            vowel_space=self._calculate_safe_ratio(
                target_chars.vowel_space, source_chars.vowel_space
            ),
            coarticulation=self._calculate_safe_ratio(
                target_chars.coarticulation, source_chars.coarticulation
            ),
            vocal_effort=self._calculate_safe_ratio(
                target_chars.vocal_effort, source_chars.vocal_effort
            ),
            dynamic_range=self._calculate_safe_ratio(
                target_chars.dynamic_range, source_chars.dynamic_range
            ),
            breathiness=target_chars.breathiness,
            confidence=min(source_chars.confidence, target_chars.confidence),
            naturalness=self._calculate_transformation_naturalness(
                source_gender, target_gender, intensity
            ),
            metadata={
                "source_gender": str(source_gender),
                "target_gender": str(target_gender),
                "transformation_type": "cross_gender",
            },
        )

        self.logger.info(
            "Calculated transformation from %s to %s with %s intensity",
            source_gender,
            target_gender,
            intensity.value,
        )

        return transformation

    def validate_transformation(
        self, request: GenderTransformationRequest
    ) -> Tuple[bool, List[str]]:
        """Validate transformation request for safety and feasibility."""
        warnings = []

        # Check for extreme transformations
        if request.intensity == GenderIntensity.EXTREME:
            warnings.append(
                "Extreme gender transformation may reduce voice naturalness"
            )

        # Check for cross-gender with identity preservation
        if (
            request.source_gender
            and request.target_gender != request.source_gender
            and request.preserve_speaker_identity
        ):
            warnings.append(
                "Cross-gender transformation with speaker identity preservation "
                "may limit transformation effectiveness"
            )

        # Check for conflicting parameters
        if (
            request.transformation_type == GenderTransformationType.NEUTRAL
            and request.intensity == GenderIntensity.EXTREME
        ):
            warnings.append(
                "Extreme intensity with neutral transformation type may be contradictory"
            )

        # Always valid (warnings don't prevent transformation)
        is_valid = True

        return is_valid, warnings

    def _apply_intensity_scaling(
        self, base_chars: GenderCharacteristics, intensity_factor: float
    ) -> GenderCharacteristics:
        """Apply intensity scaling to characteristics."""
        # Create new characteristics with intensity scaling
        scaled = GenderCharacteristics(
            fundamental_frequency=self._scale_parameter(
                base_chars.fundamental_frequency, intensity_factor, 1.0
            ),
            formant_shift=self._scale_parameter(
                base_chars.formant_shift, intensity_factor, 1.0
            ),
            voice_quality=base_chars.voice_quality,
            intonation_range=self._scale_parameter(
                base_chars.intonation_range, intensity_factor, 1.0
            ),
            speech_rate=self._scale_parameter(
                base_chars.speech_rate, intensity_factor, 1.0
            ),
            pause_patterns=self._scale_parameter(
                base_chars.pause_patterns, intensity_factor, 1.0
            ),
            consonant_precision=self._scale_parameter(
                base_chars.consonant_precision, intensity_factor, 1.0
            ),
            vowel_space=self._scale_parameter(
                base_chars.vowel_space, intensity_factor, 1.0
            ),
            coarticulation=self._scale_parameter(
                base_chars.coarticulation, intensity_factor, 1.0
            ),
            vocal_effort=self._scale_parameter(
                base_chars.vocal_effort, intensity_factor, 1.0
            ),
            dynamic_range=self._scale_parameter(
                base_chars.dynamic_range, intensity_factor, 1.0
            ),
            breathiness=base_chars.breathiness * intensity_factor,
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
        if source == 0:
            return target

        ratio = target / source

        # Limit extreme ratios for safety
        min_ratio, max_ratio = 0.5, 2.0
        return max(min_ratio, min(max_ratio, ratio))

    def _calculate_transformation_naturalness(
        self,
        source_gender: Union[Gender, str],
        target_gender: Union[Gender, str],
        intensity: GenderIntensity,
    ) -> float:
        """Calculate expected naturalness for transformation."""
        # Same gender transformation
        if source_gender == target_gender:
            # Handle enum or string intensity values
            if hasattr(intensity, "value"):
                intensity_val = 0.5 if intensity.value == "moderate" else 0.2
            else:
                intensity_val = 0.5
            return 1.0 - intensity_val * 0.1

        # Cross-gender transformation
        intensity_penalty = {
            GenderIntensity.MINIMAL: 0.1,
            GenderIntensity.MODERATE: 0.25,
            GenderIntensity.STRONG: 0.4,
            GenderIntensity.EXTREME: 0.6,
        }

        base_naturalness = 0.9  # Cross-gender base penalty
        penalty = intensity_penalty.get(intensity, 0.25)

        return max(0.2, base_naturalness - penalty)


class GenderVoiceController:
    """
    Main controller for gender-based voice transformations.

    Implements Facade Pattern providing unified interface for gender
    voice control with validation, transformation, and quality assessment.
    """

    def __init__(
        self,
        characteristics_provider: Optional[GenderCharacteristicsProvider] = None,
        validation_service: Optional[VoiceParameterValidationService] = None,
        preview_service: Optional[VoicePreviewService] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize gender voice controller."""
        self.characteristics_provider = (
            characteristics_provider or StandardGenderProvider()
        )
        self.validation_service = validation_service
        self.preview_service = preview_service

        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Transformation cache for performance
        self._transformation_cache: Dict[str, GenderCharacteristics] = {}

        self.logger.info("Gender Voice Controller initialized")

    def transform_voice(
        self,
        base_parameters: Dict[str, Any],
        request: GenderTransformationRequest,
        validate_result: bool = True,
    ) -> GenderTransformationResult:
        """
        Transform voice parameters for gender characteristics.

        Args:
            base_parameters: Original voice parameters
            request: Gender transformation request
            validate_result: Whether to validate transformed parameters

        Returns:
            GenderTransformationResult: Transformation result with metrics
        """
        import time  # pylint: disable=import-outside-toplevel

        start_time = time.time()
        result = GenderTransformationResult(request=request)

        try:
            # Validate transformation request
            is_valid, warnings = self.characteristics_provider.validate_transformation(
                request
            )
            result.warnings.extend(warnings)

            if not is_valid:
                result.success = False
                result.warnings.append("Transformation request validation failed")
                return result

            # Get transformation characteristics
            if request.custom_characteristics:
                transformation_chars = request.custom_characteristics
            else:
                transformation_chars = self._get_transformation_characteristics(request)

            # Apply transformation to voice parameters
            transformed_params = self._apply_transformation(
                base_parameters, transformation_chars, request
            )

            # Validate transformed parameters if requested
            if validate_result and self.validation_service:
                validation = self.validation_service.validate_parameters(
                    transformed_params, auto_correct=True
                )
                if validation.corrected_parameters:
                    transformed_params.update(validation.corrected_parameters)
                    result.warnings.append(
                        f"Applied {len(validation.corrected_parameters)} parameter corrections"
                    )

            # Calculate quality metrics
            result.transformation_quality = self._calculate_transformation_quality(
                base_parameters, transformed_params, transformation_chars
            )
            result.naturalness_score = transformation_chars.naturalness
            result.speaker_preservation = self._calculate_speaker_preservation(
                request, transformation_chars
            )

            # Generate recommendations
            result.recommendations = self._generate_recommendations(
                request, transformation_chars, result
            )

            # Set successful result
            result.success = True
            result.transformed_parameters = transformed_params
            result.applied_characteristics = transformation_chars
            result.processing_time = time.time() - start_time

            self.logger.info(
                "Gender transformation completed: %s -> %s (quality: %.2f, naturalness: %.2f)",
                request.source_gender or "unknown",
                request.target_gender,
                result.transformation_quality,
                result.naturalness_score,
            )

        except Exception as e:  # pylint: disable=broad-exception-caught
            # Broad exception needed for various transformation issues
            result.success = False
            result.warnings.append(f"Transformation failed: {str(e)}")
            result.processing_time = time.time() - start_time
            self.logger.error("Gender transformation failed: %s", e)

        return result

    def get_gender_presets(
        self, intensity: GenderIntensity = GenderIntensity.MODERATE
    ) -> Dict[str, GenderCharacteristics]:
        """Get predefined gender characteristic presets."""
        presets = {}

        if Gender:
            genders = [Gender.MALE, Gender.FEMALE, Gender.NEUTRAL]
        else:
            genders = ["male", "female", "neutral"]

        for gender in genders:
            characteristics = self.characteristics_provider.get_characteristics(
                gender, intensity
            )
            gender_key = gender.value if hasattr(gender, "value") else str(gender)
            presets[gender_key] = characteristics

        self.logger.debug("Generated %d gender presets", len(presets))
        return presets

    def compare_gender_transformations(
        self,
        base_parameters: Dict[str, Any],
        target_genders: List[Union[Gender, str]],
        intensity: GenderIntensity = GenderIntensity.MODERATE,
    ) -> Dict[str, GenderTransformationResult]:
        """Compare transformations to multiple target genders."""
        results = {}

        for target_gender in target_genders:
            request = GenderTransformationRequest(
                target_gender=target_gender,
                intensity=intensity,
                transformation_type=GenderTransformationType.NATURAL,
            )

            result = self.transform_voice(
                base_parameters, request, validate_result=False
            )
            gender_key = (
                target_gender.value
                if hasattr(target_gender, "value")
                else str(target_gender)
            )
            results[gender_key] = result

        self.logger.info("Compared transformations for %d genders", len(target_genders))
        return results

    async def preview_gender_transformation(
        self,
        base_parameters: Dict[str, Any],
        request: GenderTransformationRequest,
        preview_text: Optional[str] = None,
    ):
        """Generate preview of gender-transformed voice."""
        if not self.preview_service:
            raise ValueError("Preview service not available")

        # Apply gender transformation
        transformation_result = self.transform_voice(base_parameters, request)

        if not transformation_result.success:
            raise ValueError(
                f"Gender transformation failed: {transformation_result.warnings}"
            )

        # Generate preview with transformed parameters
        preview_result = await self.preview_service.generate_preview(
            text=preview_text,
            voice_parameters=transformation_result.transformed_parameters,
            validate_parameters=False,  # Already validated
            auto_text=preview_text is None,
        )

        # Add gender transformation metadata
        preview_result.metadata.update(
            {
                "gender_transformation": transformation_result.to_dict(),
                "target_gender": str(request.target_gender),
                "transformation_type": request.transformation_type.value,
                "intensity": request.intensity.value,
            }
        )

        self.logger.info(
            "Generated gender transformation preview for %s", request.target_gender
        )

        return preview_result

    def analyze_gender_compatibility(
        self, voice_parameters: Dict[str, Any]
    ) -> Dict[str, float]:
        """Analyze voice parameter compatibility with different genders."""
        compatibility_scores = {}

        if Gender:
            genders = [Gender.MALE, Gender.FEMALE, Gender.NEUTRAL]
        else:
            genders = ["male", "female", "neutral"]

        for gender in genders:
            # Get ideal characteristics for gender
            ideal_chars = self.characteristics_provider.get_characteristics(
                gender, GenderIntensity.MODERATE
            )

            # Calculate compatibility score
            score = self._calculate_compatibility_score(voice_parameters, ideal_chars)

            gender_key = gender.value if hasattr(gender, "value") else str(gender)
            compatibility_scores[gender_key] = score

        self.logger.debug("Analyzed gender compatibility for voice parameters")
        return compatibility_scores

    def _get_transformation_characteristics(
        self, request: GenderTransformationRequest
    ) -> GenderCharacteristics:
        """Get transformation characteristics for request."""
        # Create cache key
        cache_key = (
            f"{request.source_gender}_{request.target_gender}_"
            f"{request.transformation_type.value}_{request.intensity.value}"
        )

        # Check cache
        if cache_key in self._transformation_cache:
            return self._transformation_cache[cache_key]

        # Calculate characteristics based on transformation type
        if request.transformation_type == GenderTransformationType.NATURAL:
            chars = self.characteristics_provider.get_characteristics(
                request.target_gender, request.intensity
            )
        elif request.transformation_type == GenderTransformationType.CROSSOVER:
            if not request.source_gender:
                raise ValueError("Source gender required for crossover transformation")
            chars = self.characteristics_provider.get_transformation_matrix(
                request.source_gender, request.target_gender, request.intensity
            )
        elif request.transformation_type == GenderTransformationType.NEUTRAL:
            chars = self.characteristics_provider.get_characteristics(
                "neutral", request.intensity
            )
        else:
            # Default to natural transformation
            chars = self.characteristics_provider.get_characteristics(
                request.target_gender, request.intensity
            )

        # Cache result
        self._transformation_cache[cache_key] = chars

        return chars

    def _apply_transformation(
        self,
        base_parameters: Dict[str, Any],
        characteristics: GenderCharacteristics,
        request: GenderTransformationRequest,
    ) -> Dict[str, Any]:
        """Apply gender transformation to voice parameters."""
        transformed = base_parameters.copy()

        # Apply fundamental frequency transformation
        if "pitch" in transformed:
            transformed["pitch"] = float(
                transformed["pitch"] * characteristics.fundamental_frequency
            )
        elif "fundamental_frequency" in transformed:
            transformed["fundamental_frequency"] = float(
                transformed["fundamental_frequency"]
                * characteristics.fundamental_frequency
            )

        # Apply speech rate transformation
        if "speed" in transformed:
            transformed["speed"] = float(
                transformed["speed"] * characteristics.speech_rate
            )
        elif "speech_rate" in transformed:
            transformed["speech_rate"] = float(
                transformed["speech_rate"] * characteristics.speech_rate
            )

        # Apply vocal effort (volume) transformation
        if "volume" in transformed:
            transformed["volume"] = float(
                transformed["volume"] * characteristics.vocal_effort
            )
        elif "vocal_effort" in transformed:
            transformed["vocal_effort"] = float(
                transformed["vocal_effort"] * characteristics.vocal_effort
            )

        # Apply formant transformation
        if "formant_shift" in transformed:
            transformed["formant_shift"] = float(
                transformed.get("formant_shift", 1.0) * characteristics.formant_shift
            )
        else:
            transformed["formant_shift"] = characteristics.formant_shift

        # Apply breathiness
        if characteristics.breathiness > 0:
            transformed["breathiness"] = characteristics.breathiness

        # Apply voice quality
        transformed["voice_quality"] = characteristics.voice_quality

        # Add gender metadata
        transformed["gender"] = str(request.target_gender)
        transformed["gender_intensity"] = request.intensity.value
        transformed["transformation_type"] = request.transformation_type.value

        return transformed

    def _calculate_transformation_quality(
        self,
        base_parameters: Dict[str, Any],
        transformed_parameters: Dict[str, Any],
        characteristics: GenderCharacteristics,  # pylint: disable=unused-argument
    ) -> float:
        """Calculate transformation quality score."""
        return calculate_transformation_quality(
            base_parameters, transformed_parameters, characteristics
        )

    def _calculate_speaker_preservation(
        self,
        request: GenderTransformationRequest,
        characteristics: GenderCharacteristics,
    ) -> float:
        """Calculate speaker identity preservation score."""
        if not request.preserve_speaker_identity:
            return 0.5  # Neutral score when not preserving

        # Higher preservation for less intense transformations
        intensity_factor = {
            GenderIntensity.MINIMAL: 0.95,
            GenderIntensity.MODERATE: 0.8,
            GenderIntensity.STRONG: 0.6,
            GenderIntensity.EXTREME: 0.3,
        }.get(request.intensity, 0.8)

        # Cross-gender transformations preserve less identity
        if request.source_gender and request.target_gender != request.source_gender:
            intensity_factor *= 0.7

        # Use characteristics confidence if available
        confidence_factor = getattr(characteristics, "confidence", 1.0)
        return intensity_factor * confidence_factor

    def _generate_recommendations(
        self,
        request: GenderTransformationRequest,
        characteristics: GenderCharacteristics,
        result: GenderTransformationResult,
    ) -> List[str]:
        """Generate recommendations for improving transformation."""
        recommendations = []

        # Quality-based recommendations
        if result.transformation_quality < 0.7:
            recommendations.append(
                "Consider reducing transformation intensity for better quality"
            )

        # Naturalness-based recommendations
        if result.naturalness_score < 0.6:
            recommendations.append(
                "Try NATURAL transformation type for more natural results"
            )

        # Speaker preservation recommendations
        if request.preserve_speaker_identity and result.speaker_preservation < 0.5:
            recommendations.append(
                "Use MINIMAL or MODERATE intensity to better preserve speaker identity"
            )

        # Cross-gender transformation recommendations
        if request.source_gender and request.target_gender != request.source_gender:
            recommendations.append(
                "Cross-gender transformation may benefit from gradual intensity increase"
            )

        # Intensity-specific recommendations
        if request.intensity == GenderIntensity.EXTREME:
            recommendations.append(
                "EXTREME intensity may reduce naturalness - consider STRONG intensity"
            )

        # Characteristics-based recommendations
        if characteristics.naturalness < 0.6:
            recommendations.append(
                "Low naturalness detected - consider reducing transformation intensity"
            )

        return recommendations

    def _calculate_compatibility_score(
        self,
        voice_parameters: Dict[str, Any],
        ideal_characteristics: GenderCharacteristics,
    ) -> float:
        """Calculate compatibility score between parameters and gender characteristics."""
        return calculate_compatibility_score(voice_parameters, ideal_characteristics)


def create_gender_voice_controller(
    validation_service: Optional[VoiceParameterValidationService] = None,
    preview_service: Optional[VoicePreviewService] = None,
) -> GenderVoiceController:
    """
    Factory function to create gender voice controller with dependencies.

    Args:
        validation_service: Parameter validation service (optional)
        preview_service: Voice preview service (optional)

    Returns:
        GenderVoiceController: Configured gender voice controller
    """
    # Create characteristics provider
    characteristics_provider = StandardGenderProvider()

    return GenderVoiceController(
        characteristics_provider=characteristics_provider,
        validation_service=validation_service,
        preview_service=preview_service,
    )
