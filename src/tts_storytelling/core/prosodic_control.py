"""
Prosodic Parameter Control System

Implements SF-034: Prosodic Parameter Control with comprehensive speed, pitch,
volume control and natural speech flow optimization following Strategy and
Observer patterns.

References:
- SF-034: Prosodic Parameter Control
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""
# pylint: disable=too-many-lines
# Complex prosodic control system with comprehensive parameters

import logging
import math
from typing import Dict, Any, List, Optional, Tuple, Union, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

from src.tts_storytelling.utils.common import setup_logger
from src.tts_storytelling.core.voice_validation import (
    VoiceParameterValidationService,
)
from src.tts_storytelling.core.voice_preview import VoicePreviewService


class SpeedControl(Enum):
    """Speed control levels for speech rate."""

    VERY_SLOW = "very_slow"  # 0.5x - 0.7x normal speed
    SLOW = "slow"  # 0.7x - 0.9x normal speed
    NORMAL = "normal"  # 0.9x - 1.1x normal speed
    FAST = "fast"  # 1.1x - 1.4x normal speed
    VERY_FAST = "very_fast"  # 1.4x - 1.8x normal speed


class PitchControl(Enum):
    """Pitch control levels for fundamental frequency."""

    VERY_LOW = "very_low"  # 0.6x - 0.8x normal pitch
    LOW = "low"  # 0.8x - 0.9x normal pitch
    NORMAL = "normal"  # 0.9x - 1.1x normal pitch
    HIGH = "high"  # 1.1x - 1.3x normal pitch
    VERY_HIGH = "very_high"  # 1.3x - 1.6x normal pitch


class VolumeControl(Enum):
    """Volume control levels for speech amplitude."""

    VERY_QUIET = "very_quiet"  # 0.3x - 0.5x normal volume
    QUIET = "quiet"  # 0.5x - 0.7x normal volume
    NORMAL = "normal"  # 0.7x - 1.0x normal volume
    LOUD = "loud"  # 1.0x - 1.3x normal volume
    VERY_LOUD = "very_loud"  # 1.3x - 1.6x normal volume


class FlowPattern(Enum):
    """Natural speech flow patterns."""

    MONOTONE = "monotone"  # Flat, consistent delivery
    NATURAL = "natural"  # Natural speech variation
    EXPRESSIVE = "expressive"  # Enhanced prosodic variation
    DRAMATIC = "dramatic"  # Theatrical, exaggerated prosody


class ProsodicCoherence(Enum):
    """Prosodic coherence levels for speech flow."""

    CHOPPY = "choppy"  # Disconnected, unnatural breaks
    SMOOTH = "smooth"  # Natural speech flow
    FLOWING = "flowing"  # Enhanced fluidity
    SEAMLESS = "seamless"  # Perfect prosodic integration


class RhythmPattern(Enum):
    """Speech rhythm patterns."""

    IRREGULAR = "irregular"  # Variable rhythm
    REGULAR = "regular"  # Consistent rhythm
    METRICAL = "metrical"  # Poetry-like rhythm
    CONVERSATIONAL = "conversational"  # Natural conversation rhythm


@dataclass
class ProsodicParameters:  # pylint: disable=too-many-instance-attributes
    """
    Comprehensive prosodic parameters.

    Defines all aspects of prosodic control including speed, pitch, volume,
    timing, and natural speech flow characteristics.
    """

    # Core prosodic parameters
    speech_rate: float = 1.0  # Overall speech speed multiplier
    fundamental_frequency: float = 1.0  # Base pitch level
    volume_level: float = 1.0  # Base volume level

    # Advanced prosodic control
    pitch_range: float = 1.0  # Pitch variation range
    pitch_dynamics: float = 1.0  # Pitch movement patterns
    volume_dynamics: float = 1.0  # Volume variation patterns
    tempo_variation: float = 1.0  # Speed variation within speech

    # Timing and rhythm
    pause_frequency: float = 1.0  # Frequency of pauses
    pause_duration: float = 1.0  # Length of pauses
    rhythm_regularity: float = 1.0  # Rhythmic consistency
    syllable_timing: float = 1.0  # Syllable duration patterns

    # Stress and emphasis
    word_stress: float = 1.0  # Word-level stress patterns
    sentence_stress: float = 1.0  # Sentence-level stress
    emphasis_strength: float = 1.0  # Emphasis intensity
    stress_timing: float = 1.0  # Stress-timed rhythm

    # Intonation patterns
    intonation_range: float = 1.0  # Intonation variation range
    contour_complexity: float = 1.0  # Pitch contour complexity
    boundary_tones: float = 1.0  # Phrase boundary markers
    declination: float = 1.0  # Pitch declination patterns

    # Flow and coherence
    flow_pattern: FlowPattern = FlowPattern.NATURAL
    coherence_level: ProsodicCoherence = ProsodicCoherence.SMOOTH
    rhythm_pattern: RhythmPattern = RhythmPattern.CONVERSATIONAL

    # Quality metrics
    naturalness: float = 1.0  # Perceived naturalness
    intelligibility: float = 1.0  # Speech clarity
    expressiveness: float = 1.0  # Expressive quality
    consistency: float = 1.0  # Parameter consistency
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert parameters to dictionary."""
        return {
            "speech_rate": self.speech_rate,
            "fundamental_frequency": self.fundamental_frequency,
            "volume_level": self.volume_level,
            "pitch_range": self.pitch_range,
            "pitch_dynamics": self.pitch_dynamics,
            "volume_dynamics": self.volume_dynamics,
            "tempo_variation": self.tempo_variation,
            "pause_frequency": self.pause_frequency,
            "pause_duration": self.pause_duration,
            "rhythm_regularity": self.rhythm_regularity,
            "syllable_timing": self.syllable_timing,
            "word_stress": self.word_stress,
            "sentence_stress": self.sentence_stress,
            "emphasis_strength": self.emphasis_strength,
            "stress_timing": self.stress_timing,
            "intonation_range": self.intonation_range,
            "contour_complexity": self.contour_complexity,
            "boundary_tones": self.boundary_tones,
            "declination": self.declination,
            "flow_pattern": self.flow_pattern.value,
            "coherence_level": self.coherence_level.value,
            "rhythm_pattern": self.rhythm_pattern.value,
            "naturalness": self.naturalness,
            "intelligibility": self.intelligibility,
            "expressiveness": self.expressiveness,
            "consistency": self.consistency,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProsodicParameters":
        """Create parameters from dictionary."""
        # Convert enum strings back to enums
        if "flow_pattern" in data and isinstance(data["flow_pattern"], str):
            data["flow_pattern"] = FlowPattern(data["flow_pattern"])

        if "coherence_level" in data and isinstance(data["coherence_level"], str):
            data["coherence_level"] = ProsodicCoherence(data["coherence_level"])

        if "rhythm_pattern" in data and isinstance(data["rhythm_pattern"], str):
            data["rhythm_pattern"] = RhythmPattern(data["rhythm_pattern"])

        return cls(**data)


@dataclass
class ProsodicControlRequest:  # pylint: disable=too-many-instance-attributes
    """
    Request for prosodic parameter control.

    Encapsulates all parameters needed for comprehensive prosodic
    control with natural speech flow optimization.
    """

    # Core control parameters
    speed_control: Optional[Union[SpeedControl, str, float]] = None
    pitch_control: Optional[Union[PitchControl, str, float]] = None
    volume_control: Optional[Union[VolumeControl, str, float]] = None

    # Advanced prosodic settings
    flow_pattern: FlowPattern = FlowPattern.NATURAL
    coherence_level: ProsodicCoherence = ProsodicCoherence.SMOOTH
    rhythm_pattern: RhythmPattern = RhythmPattern.CONVERSATIONAL

    # Fine-tuning parameters
    pitch_range_adjustment: float = 1.0
    volume_dynamics_adjustment: float = 1.0
    tempo_variation_adjustment: float = 1.0
    emphasis_adjustment: float = 1.0

    # Context and constraints
    preserve_naturalness: bool = True
    optimize_intelligibility: bool = True
    enhance_expressiveness: bool = False
    target_duration_ms: Optional[int] = None
    speaking_context: Optional[str] = None

    # Custom parameters
    custom_parameters: Optional[ProsodicParameters] = None
    parameter_constraints: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validate and normalize request parameters."""
        # Normalize control parameters
        if isinstance(self.speed_control, str):
            try:
                self.speed_control = SpeedControl(self.speed_control.lower())
            except ValueError:
                try:
                    self.speed_control = float(self.speed_control)
                except ValueError:
                    self.speed_control = None

        if isinstance(self.pitch_control, str):
            try:
                self.pitch_control = PitchControl(self.pitch_control.lower())
            except ValueError:
                try:
                    self.pitch_control = float(self.pitch_control)
                except ValueError:
                    self.pitch_control = None

        if isinstance(self.volume_control, str):
            try:
                self.volume_control = VolumeControl(self.volume_control.lower())
            except ValueError:
                try:
                    self.volume_control = float(self.volume_control)
                except ValueError:
                    self.volume_control = None


@dataclass
class ProsodicControlResult:  # pylint: disable=too-many-instance-attributes
    """
    Result of prosodic parameter control.

    Contains transformed voice parameters, quality metrics,
    and speech flow assessment data.
    """

    request: ProsodicControlRequest
    success: bool = False
    transformed_parameters: Optional[Dict[str, Any]] = None
    applied_prosodic_params: Optional[ProsodicParameters] = None

    # Quality metrics
    naturalness_score: float = 0.0  # 0-1 naturalness assessment
    intelligibility_score: float = 0.0  # 0-1 intelligibility assessment
    expressiveness_score: float = 0.0  # 0-1 expressiveness assessment
    flow_quality: float = 0.0  # 0-1 speech flow quality
    coherence_score: float = 0.0  # 0-1 prosodic coherence

    # Analysis data
    parameter_changes: Dict[str, float] = field(default_factory=dict)
    optimization_applied: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    processing_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "transformed_parameters": self.transformed_parameters,
            "applied_prosodic_params": (
                self.applied_prosodic_params.to_dict()
                if self.applied_prosodic_params
                else None
            ),
            "naturalness_score": self.naturalness_score,
            "intelligibility_score": self.intelligibility_score,
            "expressiveness_score": self.expressiveness_score,
            "flow_quality": self.flow_quality,
            "coherence_score": self.coherence_score,
            "parameter_changes": self.parameter_changes,
            "optimization_applied": self.optimization_applied,
            "warnings": self.warnings,
            "recommendations": self.recommendations,
            "processing_time": self.processing_time,
            "metadata": self.metadata,
        }


class ProsodicParameterProvider(ABC):
    """
    Abstract provider for prosodic parameters.

    Implements Strategy Pattern for different approaches to generating
    prosodic parameters and optimizing speech flow.
    """

    @abstractmethod
    def get_parameters(
        self,
        speed: Optional[Union[SpeedControl, float]],
        pitch: Optional[Union[PitchControl, float]],
        volume: Optional[Union[VolumeControl, float]],
        flow_pattern: FlowPattern,
    ) -> ProsodicParameters:
        """Get prosodic parameters for given controls."""
        raise NotImplementedError

    @abstractmethod
    def optimize_speech_flow(
        self, parameters: ProsodicParameters, context: Optional[str] = None
    ) -> ProsodicParameters:
        """Optimize parameters for natural speech flow."""
        raise NotImplementedError

    @abstractmethod
    def validate_parameters(
        self, parameters: ProsodicParameters
    ) -> Tuple[bool, List[str]]:
        """Validate prosodic parameters for feasibility."""
        raise NotImplementedError


class NaturalProsodicProvider(ProsodicParameterProvider):
    """
    Natural speech prosody provider.

    Implements research-based prosodic parameters with natural speech
    flow optimization and intelligibility preservation.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize natural prosodic provider."""
        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Research-based prosodic mappings
        self.speed_mappings = self._initialize_speed_mappings()
        self.pitch_mappings = self._initialize_pitch_mappings()
        self.volume_mappings = self._initialize_volume_mappings()
        self.flow_patterns = self._initialize_flow_patterns()
        self.optimization_rules = self._initialize_optimization_rules()

        self.logger.info("Natural Prosodic Provider initialized")

    def _initialize_speed_mappings(self) -> Dict[str, Dict[str, float]]:
        """Initialize speed control mappings."""
        return {
            SpeedControl.VERY_SLOW.value: {
                "speech_rate": 0.6,
                "pause_duration": 1.4,
                "syllable_timing": 1.3,
                "rhythm_regularity": 1.2,
                "tempo_variation": 0.8,
            },
            SpeedControl.SLOW.value: {
                "speech_rate": 0.8,
                "pause_duration": 1.2,
                "syllable_timing": 1.1,
                "rhythm_regularity": 1.1,
                "tempo_variation": 0.9,
            },
            SpeedControl.NORMAL.value: {
                "speech_rate": 1.0,
                "pause_duration": 1.0,
                "syllable_timing": 1.0,
                "rhythm_regularity": 1.0,
                "tempo_variation": 1.0,
            },
            SpeedControl.FAST.value: {
                "speech_rate": 1.25,
                "pause_duration": 0.8,
                "syllable_timing": 0.9,
                "rhythm_regularity": 0.95,
                "tempo_variation": 1.1,
            },
            SpeedControl.VERY_FAST.value: {
                "speech_rate": 1.6,
                "pause_duration": 0.6,
                "syllable_timing": 0.8,
                "rhythm_regularity": 0.9,
                "tempo_variation": 1.2,
            },
        }

    def _initialize_pitch_mappings(self) -> Dict[str, Dict[str, float]]:
        """Initialize pitch control mappings."""
        return {
            PitchControl.VERY_LOW.value: {
                "fundamental_frequency": 0.7,
                "pitch_range": 0.8,
                "pitch_dynamics": 0.9,
                "intonation_range": 0.9,
                "contour_complexity": 0.8,
            },
            PitchControl.LOW.value: {
                "fundamental_frequency": 0.85,
                "pitch_range": 0.9,
                "pitch_dynamics": 0.95,
                "intonation_range": 0.95,
                "contour_complexity": 0.9,
            },
            PitchControl.NORMAL.value: {
                "fundamental_frequency": 1.0,
                "pitch_range": 1.0,
                "pitch_dynamics": 1.0,
                "intonation_range": 1.0,
                "contour_complexity": 1.0,
            },
            PitchControl.HIGH.value: {
                "fundamental_frequency": 1.2,
                "pitch_range": 1.1,
                "pitch_dynamics": 1.05,
                "intonation_range": 1.1,
                "contour_complexity": 1.1,
            },
            PitchControl.VERY_HIGH.value: {
                "fundamental_frequency": 1.45,
                "pitch_range": 1.2,
                "pitch_dynamics": 1.1,
                "intonation_range": 1.2,
                "contour_complexity": 1.2,
            },
        }

    def _initialize_volume_mappings(self) -> Dict[str, Dict[str, float]]:
        """Initialize volume control mappings."""
        return {
            VolumeControl.VERY_QUIET.value: {
                "volume_level": 0.4,
                "volume_dynamics": 0.7,
                "emphasis_strength": 0.8,
                "word_stress": 0.9,
                "sentence_stress": 0.9,
            },
            VolumeControl.QUIET.value: {
                "volume_level": 0.6,
                "volume_dynamics": 0.85,
                "emphasis_strength": 0.9,
                "word_stress": 0.95,
                "sentence_stress": 0.95,
            },
            VolumeControl.NORMAL.value: {
                "volume_level": 0.85,
                "volume_dynamics": 1.0,
                "emphasis_strength": 1.0,
                "word_stress": 1.0,
                "sentence_stress": 1.0,
            },
            VolumeControl.LOUD.value: {
                "volume_level": 1.15,
                "volume_dynamics": 1.1,
                "emphasis_strength": 1.1,
                "word_stress": 1.05,
                "sentence_stress": 1.1,
            },
            VolumeControl.VERY_LOUD.value: {
                "volume_level": 1.45,
                "volume_dynamics": 1.2,
                "emphasis_strength": 1.2,
                "word_stress": 1.1,
                "sentence_stress": 1.2,
            },
        }

    def _initialize_flow_patterns(self) -> Dict[str, Dict[str, float]]:
        """Initialize speech flow patterns."""
        return {
            FlowPattern.MONOTONE.value: {
                "pitch_dynamics": 0.5,
                "volume_dynamics": 0.6,
                "tempo_variation": 0.7,
                "rhythm_regularity": 1.3,
                "expressiveness": 0.3,
            },
            FlowPattern.NATURAL.value: {
                "pitch_dynamics": 1.0,
                "volume_dynamics": 1.0,
                "tempo_variation": 1.0,
                "rhythm_regularity": 1.0,
                "expressiveness": 1.0,
            },
            FlowPattern.EXPRESSIVE.value: {
                "pitch_dynamics": 1.3,
                "volume_dynamics": 1.2,
                "tempo_variation": 1.2,
                "rhythm_regularity": 0.9,
                "expressiveness": 1.4,
            },
            FlowPattern.DRAMATIC.value: {
                "pitch_dynamics": 1.6,
                "volume_dynamics": 1.4,
                "tempo_variation": 1.4,
                "rhythm_regularity": 0.8,
                "expressiveness": 1.8,
            },
        }

    def _initialize_optimization_rules(self) -> List[Callable]:
        """Initialize speech flow optimization rules."""
        return [
            self._optimize_pitch_volume_balance,
            self._optimize_speed_clarity_balance,
            self._optimize_rhythm_consistency,
            self._optimize_stress_patterns,
            self._optimize_intonation_naturalness,
        ]

    def get_parameters(
        self,
        speed: Optional[Union[SpeedControl, float]],
        pitch: Optional[Union[PitchControl, float]],
        volume: Optional[Union[VolumeControl, float]],
        flow_pattern: FlowPattern,
    ) -> ProsodicParameters:
        """Get prosodic parameters for given controls."""
        # Start with baseline parameters
        params = ProsodicParameters(flow_pattern=flow_pattern)

        # Apply speed control
        if speed is not None:
            speed_params = self._get_speed_parameters(speed)
            params = self._merge_parameters(params, speed_params)

        # Apply pitch control
        if pitch is not None:
            pitch_params = self._get_pitch_parameters(pitch)
            params = self._merge_parameters(params, pitch_params)

        # Apply volume control
        if volume is not None:
            volume_params = self._get_volume_parameters(volume)
            params = self._merge_parameters(params, volume_params)

        # Apply flow pattern
        flow_params = self._get_flow_parameters(flow_pattern)
        params = self._merge_parameters(params, flow_params)

        # Calculate quality metrics
        params.naturalness = self._calculate_naturalness(params)
        params.intelligibility = self._calculate_intelligibility(params)
        params.expressiveness = self._calculate_expressiveness(params)
        params.consistency = self._calculate_consistency(params)

        self.logger.debug(
            "Generated prosodic parameters: speed=%s, pitch=%s, volume=%s, flow=%s",
            speed,
            pitch,
            volume,
            flow_pattern.value,
        )

        return params

    def optimize_speech_flow(
        self, parameters: ProsodicParameters, context: Optional[str] = None
    ) -> ProsodicParameters:
        """Optimize parameters for natural speech flow."""
        optimized = ProsodicParameters(**parameters.to_dict())

        # Apply optimization rules
        optimizations_applied = []
        for rule in self.optimization_rules:
            rule_applied = rule(optimized, context)
            if rule_applied:
                optimizations_applied.append(rule.__name__)

        # Update quality metrics after optimization
        optimized.naturalness = self._calculate_naturalness(optimized)
        optimized.intelligibility = self._calculate_intelligibility(optimized)
        optimized.expressiveness = self._calculate_expressiveness(optimized)
        optimized.consistency = self._calculate_consistency(optimized)

        # Store optimization metadata
        optimized.metadata["optimizations_applied"] = optimizations_applied
        optimized.metadata["optimization_context"] = context

        self.logger.info(
            "Applied %d speech flow optimizations: %s",
            len(optimizations_applied),
            ", ".join(optimizations_applied),
        )

        return optimized

    def validate_parameters(
        self, parameters: ProsodicParameters
    ) -> Tuple[bool, List[str]]:
        """Validate prosodic parameters for feasibility."""
        warnings = []

        # Check for extreme values
        if parameters.speech_rate < 0.4 or parameters.speech_rate > 2.0:
            warnings.append(
                f"Extreme speech rate ({parameters.speech_rate:.2f}) may affect intelligibility"
            )

        if (
            parameters.fundamental_frequency < 0.5
            or parameters.fundamental_frequency > 2.0
        ):
            warnings.append(
                f"Extreme pitch ({parameters.fundamental_frequency:.2f}) may sound unnatural"
            )

        if parameters.volume_level < 0.2 or parameters.volume_level > 2.0:
            warnings.append(
                f"Extreme volume ({parameters.volume_level:.2f}) may cause audio issues"
            )

        # Check for conflicting parameters
        if parameters.speech_rate > 1.5 and parameters.pause_duration > 1.3:
            warnings.append("Fast speech with long pauses may sound inconsistent")

        if parameters.pitch_range < 0.7 and parameters.expressiveness > 1.3:
            warnings.append("Limited pitch range conflicts with high expressiveness")

        # Check naturalness threshold
        if parameters.naturalness < 0.5:
            warnings.append("Low naturalness detected - consider parameter adjustment")

        # Check intelligibility threshold
        if parameters.intelligibility < 0.6:
            warnings.append("Low intelligibility - may affect speech clarity")

        # Always valid (warnings don't prevent use)
        is_valid = True

        return is_valid, warnings

    def _get_speed_parameters(
        self, speed: Union[SpeedControl, float]
    ) -> Dict[str, float]:
        """Get speed-related parameters."""
        if isinstance(speed, (int, float)):
            # Direct numeric value
            return {
                "speech_rate": float(speed),
                "pause_duration": 1.0 / max(0.5, float(speed)),
                "syllable_timing": 1.0 / max(0.5, float(speed)),
                "tempo_variation": min(1.0 + (abs(float(speed) - 1.0) * 0.2), 1.4),
            }

        # Enum-based control
        speed_key = speed.value if hasattr(speed, "value") else str(speed)
        return self.speed_mappings.get(speed_key, self.speed_mappings["normal"])

    def _get_pitch_parameters(
        self, pitch: Union[PitchControl, float]
    ) -> Dict[str, float]:
        """Get pitch-related parameters."""
        if isinstance(pitch, (int, float)):
            # Direct numeric value
            pitch_val = float(pitch)
            return {
                "fundamental_frequency": pitch_val,
                "pitch_range": 1.0 + (abs(pitch_val - 1.0) * 0.2),
                "pitch_dynamics": 1.0 + (abs(pitch_val - 1.0) * 0.1),
                "intonation_range": 1.0 + (abs(pitch_val - 1.0) * 0.15),
            }

        # Enum-based control
        pitch_key = pitch.value if hasattr(pitch, "value") else str(pitch)
        return self.pitch_mappings.get(pitch_key, self.pitch_mappings["normal"])

    def _get_volume_parameters(
        self, volume: Union[VolumeControl, float]
    ) -> Dict[str, float]:
        """Get volume-related parameters."""
        if isinstance(volume, (int, float)):
            # Direct numeric value
            volume_val = float(volume)
            return {
                "volume_level": volume_val,
                "volume_dynamics": 1.0 + (abs(volume_val - 1.0) * 0.1),
                "emphasis_strength": min(volume_val * 1.1, 1.5),
            }

        # Enum-based control
        volume_key = volume.value if hasattr(volume, "value") else str(volume)
        return self.volume_mappings.get(volume_key, self.volume_mappings["normal"])

    def _get_flow_parameters(self, flow_pattern: FlowPattern) -> Dict[str, float]:
        """Get flow pattern parameters."""
        return self.flow_patterns.get(flow_pattern.value, self.flow_patterns["natural"])

    def _merge_parameters(
        self, base_params: ProsodicParameters, new_params: Dict[str, float]
    ) -> ProsodicParameters:
        """Merge new parameters into base parameters."""
        merged_dict = base_params.to_dict()

        for key, value in new_params.items():
            if key in merged_dict and isinstance(merged_dict[key], (int, float)):
                # Multiply for relative adjustments
                if key in ["speech_rate", "fundamental_frequency", "volume_level"]:
                    merged_dict[key] = value
                else:
                    merged_dict[key] = merged_dict[key] * value

        return ProsodicParameters.from_dict(merged_dict)

    def _calculate_naturalness(self, parameters: ProsodicParameters) -> float:
        """Calculate naturalness score for parameters."""
        # Base naturalness from parameter ranges
        naturalness = 1.0

        # Penalize extreme values
        extreme_penalties = [
            abs(parameters.speech_rate - 1.0) * 0.3,
            abs(parameters.fundamental_frequency - 1.0) * 0.2,
            abs(parameters.volume_level - 1.0) * 0.15,
            max(0, parameters.pitch_range - 1.5) * 0.2,
            max(0, parameters.tempo_variation - 1.3) * 0.1,
        ]

        naturalness -= sum(extreme_penalties)

        # Flow pattern influence
        flow_bonuses = {
            FlowPattern.MONOTONE: -0.2,
            FlowPattern.NATURAL: 0.0,
            FlowPattern.EXPRESSIVE: -0.05,
            FlowPattern.DRAMATIC: -0.15,
        }

        naturalness += flow_bonuses.get(parameters.flow_pattern, 0.0)

        return max(0.0, min(1.0, naturalness))

    def _calculate_intelligibility(self, parameters: ProsodicParameters) -> float:
        """Calculate intelligibility score for parameters."""
        # Base intelligibility
        intelligibility = 1.0

        # Speed affects intelligibility
        if parameters.speech_rate > 1.5:
            intelligibility -= (parameters.speech_rate - 1.5) * 0.4
        elif parameters.speech_rate < 0.6:
            intelligibility -= (0.6 - parameters.speech_rate) * 0.3

        # Volume affects intelligibility
        if parameters.volume_level < 0.5:
            intelligibility -= (0.5 - parameters.volume_level) * 0.5

        # Pause patterns affect clarity
        if parameters.pause_frequency < 0.7:
            intelligibility -= (0.7 - parameters.pause_frequency) * 0.2

        return max(0.0, min(1.0, intelligibility))

    def _calculate_expressiveness(self, parameters: ProsodicParameters) -> float:
        """Calculate expressiveness score for parameters."""
        # Base expressiveness from dynamics
        expressiveness = (
            parameters.pitch_dynamics
            + parameters.volume_dynamics
            + parameters.tempo_variation
        ) / 3.0

        # Flow pattern bonus
        flow_expressiveness = {
            FlowPattern.MONOTONE: 0.2,
            FlowPattern.NATURAL: 1.0,
            FlowPattern.EXPRESSIVE: 1.4,
            FlowPattern.DRAMATIC: 1.8,
        }

        base_expressiveness = flow_expressiveness.get(parameters.flow_pattern, 1.0)
        expressiveness = expressiveness * base_expressiveness

        return max(0.0, min(2.0, expressiveness))

    def _calculate_consistency(self, parameters: ProsodicParameters) -> float:
        """Calculate parameter consistency score."""
        # Check for parameter consistency
        consistency = 1.0

        # Speed-timing consistency
        expected_pause = 1.0 / max(0.5, parameters.speech_rate)
        pause_consistency = 1.0 - abs(parameters.pause_duration - expected_pause) * 0.3
        consistency *= pause_consistency

        # Pitch range consistency
        if parameters.pitch_range > parameters.pitch_dynamics * 1.5:
            consistency *= 0.9

        # Volume dynamics consistency
        if parameters.volume_dynamics > parameters.emphasis_strength:
            consistency *= 0.95

        return max(0.0, min(1.0, consistency))

    # Optimization rule methods
    def _optimize_pitch_volume_balance(
        self, parameters: ProsodicParameters, context: Optional[str]
    ) -> bool:
        """Optimize pitch-volume balance for natural sound."""
        applied = False

        # High pitch with low volume sounds weak
        if parameters.fundamental_frequency > 1.3 and parameters.volume_level < 0.7:
            parameters.volume_level = min(parameters.volume_level * 1.2, 1.0)
            applied = True

        # Very low pitch with high volume can be overwhelming
        if parameters.fundamental_frequency < 0.7 and parameters.volume_level > 1.2:
            parameters.volume_level = max(parameters.volume_level * 0.9, 0.8)
            applied = True

        return applied

    def _optimize_speed_clarity_balance(
        self, parameters: ProsodicParameters, context: Optional[str]
    ) -> bool:
        """Optimize speed-clarity balance for intelligibility."""
        applied = False

        # Very fast speech needs clearer articulation
        if parameters.speech_rate > 1.4:
            parameters.syllable_timing = max(parameters.syllable_timing, 0.9)
            parameters.word_stress = min(parameters.word_stress * 1.1, 1.3)
            applied = True

        # Very slow speech can reduce pause duration
        if parameters.speech_rate < 0.7:
            parameters.pause_duration = max(parameters.pause_duration * 0.9, 0.8)
            applied = True

        return applied

    def _optimize_rhythm_consistency(
        self, parameters: ProsodicParameters, context: Optional[str]
    ) -> bool:
        """Optimize rhythm consistency for natural flow."""
        applied = False

        # Highly variable tempo needs more regular rhythm
        if parameters.tempo_variation > 1.3:
            parameters.rhythm_regularity = min(parameters.rhythm_regularity * 1.1, 1.2)
            applied = True

        # Very regular rhythm can benefit from slight tempo variation
        if parameters.rhythm_regularity > 1.2 and parameters.tempo_variation < 0.9:
            parameters.tempo_variation = min(parameters.tempo_variation * 1.1, 1.0)
            applied = True

        return applied

    def _optimize_stress_patterns(
        self, parameters: ProsodicParameters, context: Optional[str]
    ) -> bool:
        """Optimize stress patterns for natural emphasis."""
        applied = False

        # High expressiveness needs balanced stress
        if parameters.expressiveness > 1.5:
            stress_target = min(parameters.word_stress * 1.05, 1.2)
            if parameters.word_stress != stress_target:
                parameters.word_stress = stress_target
                applied = True

        # Low volume needs stronger stress for clarity
        if parameters.volume_level < 0.6:
            parameters.emphasis_strength = min(parameters.emphasis_strength * 1.15, 1.3)
            applied = True

        return applied

    def _optimize_intonation_naturalness(
        self, parameters: ProsodicParameters, context: Optional[str]
    ) -> bool:
        """Optimize intonation for natural speech patterns."""
        applied = False

        # Context-based intonation adjustment
        if context:
            context_lower = context.lower()
            if any(
                word in context_lower
                for word in ["question", "query", "ask", "wondering"]
            ):
                # Question-like context
                parameters.boundary_tones = min(parameters.boundary_tones * 1.2, 1.4)
                parameters.intonation_range = min(
                    parameters.intonation_range * 1.1, 1.3
                )
                applied = True

            elif any(
                word in context_lower
                for word in ["statement", "declare", "announce", "inform"]
            ):
                # Statement-like context
                parameters.declination = min(parameters.declination * 1.1, 1.2)
                applied = True

        return applied


class ProsodicController:
    """
    Main controller for prosodic parameter control.

    Implements Facade Pattern providing unified interface for prosodic
    control with natural speech flow optimization and quality assessment.
    """

    def __init__(
        self,
        parameter_provider: Optional[ProsodicParameterProvider] = None,
        validation_service: Optional[VoiceParameterValidationService] = None,
        preview_service: Optional[VoicePreviewService] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize prosodic controller."""
        self.parameter_provider = parameter_provider or NaturalProsodicProvider()
        self.validation_service = validation_service
        self.preview_service = preview_service

        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Parameter cache for performance
        self._parameter_cache: Dict[str, ProsodicParameters] = {}

        self.logger.info("Prosodic Controller initialized")

    def control_prosody(
        self,
        base_parameters: Dict[str, Any],
        request: ProsodicControlRequest,
        validate_result: bool = True,
    ) -> ProsodicControlResult:
        """
        Control prosodic parameters for natural speech flow.

        Args:
            base_parameters: Original voice parameters
            request: Prosodic control request
            validate_result: Whether to validate result parameters

        Returns:
            ProsodicControlResult: Control result with metrics
        """
        import time  # pylint: disable=import-outside-toplevel

        start_time = time.time()
        result = ProsodicControlResult(request=request)

        try:
            # Get prosodic parameters
            if request.custom_parameters:
                prosodic_params = request.custom_parameters
            else:
                prosodic_params = self._get_prosodic_parameters(request)

            # Optimize speech flow
            if request.preserve_naturalness or request.optimize_intelligibility:
                optimized_params = self.parameter_provider.optimize_speech_flow(
                    prosodic_params, request.speaking_context
                )
                result.optimization_applied.extend(
                    optimized_params.metadata.get("optimizations_applied", [])
                )
            else:
                optimized_params = prosodic_params

            # Validate parameters
            is_valid, warnings = self.parameter_provider.validate_parameters(
                optimized_params
            )
            result.warnings.extend(warnings)

            if not is_valid:
                result.success = False
                result.warnings.append("Prosodic parameter validation failed")
                return result

            # Apply prosodic transformation
            transformed_params = self._apply_prosodic_transformation(
                base_parameters, optimized_params, request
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
            result.naturalness_score = optimized_params.naturalness
            result.intelligibility_score = optimized_params.intelligibility
            result.expressiveness_score = optimized_params.expressiveness
            result.flow_quality = self._calculate_flow_quality(optimized_params)
            result.coherence_score = self._calculate_coherence_score(optimized_params)

            # Calculate parameter changes
            result.parameter_changes = self._calculate_parameter_changes(
                base_parameters, transformed_params
            )

            # Generate recommendations
            result.recommendations = self._generate_recommendations(
                request, optimized_params, result
            )

            # Set successful result
            result.success = True
            result.transformed_parameters = transformed_params
            result.applied_prosodic_params = optimized_params
            result.processing_time = time.time() - start_time

            self.logger.info(
                "Prosodic control completed: naturalness=%.2f, intelligibility=%.2f, flow=%.2f",
                result.naturalness_score,
                result.intelligibility_score,
                result.flow_quality,
            )

        except Exception as e:  # pylint: disable=broad-exception-caught
            # Broad exception needed for various prosodic control issues
            result.success = False
            result.warnings.append(f"Prosodic control failed: {str(e)}")
            result.processing_time = time.time() - start_time
            self.logger.error("Prosodic control failed: %s", e)

        return result

    def get_prosodic_presets(
        self, flow_pattern: FlowPattern = FlowPattern.NATURAL
    ) -> Dict[str, ProsodicParameters]:
        """Get predefined prosodic parameter presets."""
        presets = {}

        # Speed presets
        for speed in SpeedControl:
            params = self.parameter_provider.get_parameters(
                speed, None, None, flow_pattern
            )
            presets[f"speed_{speed.value}"] = params

        # Pitch presets
        for pitch in PitchControl:
            params = self.parameter_provider.get_parameters(
                None, pitch, None, flow_pattern
            )
            presets[f"pitch_{pitch.value}"] = params

        # Volume presets
        for volume in VolumeControl:
            params = self.parameter_provider.get_parameters(
                None, None, volume, flow_pattern
            )
            presets[f"volume_{volume.value}"] = params

        # Flow pattern presets
        for flow in FlowPattern:
            params = self.parameter_provider.get_parameters(None, None, None, flow)
            presets[f"flow_{flow.value}"] = params

        self.logger.debug("Generated %d prosodic presets", len(presets))
        return presets

    def compare_prosodic_settings(
        self,
        base_parameters: Dict[str, Any],
        settings_list: List[Dict[str, Any]],
    ) -> Dict[str, ProsodicControlResult]:
        """Compare multiple prosodic settings."""
        results = {}

        for i, settings in enumerate(settings_list):
            request = ProsodicControlRequest(**settings)
            result = self.control_prosody(
                base_parameters, request, validate_result=False
            )
            results[f"setting_{i+1}"] = result

        self.logger.info("Compared %d prosodic settings", len(settings_list))
        return results

    async def preview_prosodic_control(
        self,
        base_parameters: Dict[str, Any],
        request: ProsodicControlRequest,
        preview_text: Optional[str] = None,
    ):
        """Generate preview of prosodically-controlled voice."""
        if not self.preview_service:
            raise ValueError("Preview service not available")

        # Apply prosodic control
        control_result = self.control_prosody(base_parameters, request)

        if not control_result.success:
            raise ValueError(f"Prosodic control failed: {control_result.warnings}")

        # Generate preview with controlled parameters
        preview_result = await self.preview_service.generate_preview(
            text=preview_text,
            voice_parameters=control_result.transformed_parameters,
            validate_parameters=False,  # Already validated
            auto_text=preview_text is None,
        )

        # Add prosodic control metadata
        preview_result.metadata.update(
            {
                "prosodic_control": control_result.to_dict(),
                "speed_control": str(request.speed_control),
                "pitch_control": str(request.pitch_control),
                "volume_control": str(request.volume_control),
                "flow_pattern": request.flow_pattern.value,
            }
        )

        self.logger.info("Generated prosodic control preview")

        return preview_result

    def analyze_prosodic_quality(
        self, voice_parameters: Dict[str, Any]
    ) -> Dict[str, float]:
        """Analyze prosodic quality of voice parameters."""
        # Create prosodic parameters from voice parameters
        prosodic_params = ProsodicParameters(
            speech_rate=voice_parameters.get("speed", 1.0),
            fundamental_frequency=voice_parameters.get("pitch", 1.0),
            volume_level=voice_parameters.get("volume", 1.0),
            pitch_range=voice_parameters.get("pitch_range", 1.0),
            volume_dynamics=voice_parameters.get("volume_dynamics", 1.0),
        )

        # Calculate quality metrics
        quality_metrics = {
            "naturalness": self.parameter_provider._calculate_naturalness(
                prosodic_params
            ),
            "intelligibility": self.parameter_provider._calculate_intelligibility(
                prosodic_params
            ),
            "expressiveness": self.parameter_provider._calculate_expressiveness(
                prosodic_params
            ),
            "consistency": self.parameter_provider._calculate_consistency(
                prosodic_params
            ),
        }

        # Calculate overall quality
        quality_metrics["overall_quality"] = sum(quality_metrics.values()) / len(
            quality_metrics
        )

        self.logger.debug("Analyzed prosodic quality for voice parameters")
        return quality_metrics

    def _get_prosodic_parameters(
        self, request: ProsodicControlRequest
    ) -> ProsodicParameters:
        """Get prosodic parameters for request."""
        # Create cache key with safe enum value access
        speed_val = getattr(request.speed_control, "value", str(request.speed_control))
        pitch_val = getattr(request.pitch_control, "value", str(request.pitch_control))
        volume_val = getattr(
            request.volume_control, "value", str(request.volume_control)
        )
        flow_val = getattr(request.flow_pattern, "value", str(request.flow_pattern))
        coherence_val = getattr(
            request.coherence_level, "value", str(request.coherence_level)
        )

        cache_key = f"{speed_val}_{pitch_val}_{volume_val}_{flow_val}_{coherence_val}"

        # Check cache
        if cache_key in self._parameter_cache:
            return self._parameter_cache[cache_key]

        # Get base parameters
        params = self.parameter_provider.get_parameters(
            request.speed_control,
            request.pitch_control,
            request.volume_control,
            request.flow_pattern,
        )

        # Apply fine-tuning adjustments
        if request.pitch_range_adjustment != 1.0:
            params.pitch_range *= request.pitch_range_adjustment

        if request.volume_dynamics_adjustment != 1.0:
            params.volume_dynamics *= request.volume_dynamics_adjustment

        if request.tempo_variation_adjustment != 1.0:
            params.tempo_variation *= request.tempo_variation_adjustment

        if request.emphasis_adjustment != 1.0:
            params.emphasis_strength *= request.emphasis_adjustment

        # Set coherence level
        params.coherence_level = request.coherence_level

        # Cache result
        self._parameter_cache[cache_key] = params

        return params

    def _apply_prosodic_transformation(
        self,
        base_parameters: Dict[str, Any],
        prosodic_params: ProsodicParameters,
        request: ProsodicControlRequest,
    ) -> Dict[str, Any]:
        """Apply prosodic transformation to voice parameters."""
        transformed = base_parameters.copy()

        # Apply core prosodic parameters
        if "speed" in transformed:
            transformed["speed"] = float(
                transformed["speed"] * prosodic_params.speech_rate
            )
        else:
            transformed["speed"] = prosodic_params.speech_rate

        if "pitch" in transformed:
            transformed["pitch"] = float(
                transformed["pitch"] * prosodic_params.fundamental_frequency
            )
        else:
            transformed["pitch"] = prosodic_params.fundamental_frequency

        if "volume" in transformed:
            transformed["volume"] = float(
                transformed["volume"] * prosodic_params.volume_level
            )
        else:
            transformed["volume"] = prosodic_params.volume_level

        # Apply advanced prosodic parameters
        transformed["pitch_range"] = prosodic_params.pitch_range
        transformed["pitch_dynamics"] = prosodic_params.pitch_dynamics
        transformed["volume_dynamics"] = prosodic_params.volume_dynamics
        transformed["tempo_variation"] = prosodic_params.tempo_variation

        # Apply timing parameters
        transformed["pause_frequency"] = prosodic_params.pause_frequency
        transformed["pause_duration"] = prosodic_params.pause_duration
        transformed["rhythm_regularity"] = prosodic_params.rhythm_regularity
        transformed["syllable_timing"] = prosodic_params.syllable_timing

        # Apply stress and emphasis
        transformed["word_stress"] = prosodic_params.word_stress
        transformed["sentence_stress"] = prosodic_params.sentence_stress
        transformed["emphasis_strength"] = prosodic_params.emphasis_strength

        # Apply intonation parameters
        transformed["intonation_range"] = prosodic_params.intonation_range
        transformed["contour_complexity"] = prosodic_params.contour_complexity
        transformed["boundary_tones"] = prosodic_params.boundary_tones
        transformed["declination"] = prosodic_params.declination

        # Add prosodic metadata
        transformed["flow_pattern"] = prosodic_params.flow_pattern.value
        transformed["coherence_level"] = prosodic_params.coherence_level.value
        transformed["rhythm_pattern"] = prosodic_params.rhythm_pattern.value

        # Add quality metrics
        transformed["prosodic_naturalness"] = prosodic_params.naturalness
        transformed["prosodic_intelligibility"] = prosodic_params.intelligibility
        transformed["prosodic_expressiveness"] = prosodic_params.expressiveness

        return transformed

    def _calculate_flow_quality(self, parameters: ProsodicParameters) -> float:
        """Calculate speech flow quality score."""
        # Flow quality based on parameter harmony
        flow_components = [
            parameters.naturalness,
            parameters.consistency,
            1.0 - abs(parameters.tempo_variation - 1.0) * 0.5,  # Balanced variation
            1.0 - abs(parameters.rhythm_regularity - 1.0) * 0.3,  # Natural rhythm
        ]

        # Coherence level bonus
        coherence_bonuses = {
            ProsodicCoherence.CHOPPY: -0.3,
            ProsodicCoherence.SMOOTH: 0.0,
            ProsodicCoherence.FLOWING: 0.1,
            ProsodicCoherence.SEAMLESS: 0.2,
        }

        base_flow = sum(flow_components) / len(flow_components)
        coherence_bonus = coherence_bonuses.get(parameters.coherence_level, 0.0)

        return max(0.0, min(1.0, base_flow + coherence_bonus))

    def _calculate_coherence_score(self, parameters: ProsodicParameters) -> float:
        """Calculate prosodic coherence score."""
        # Coherence based on parameter consistency and flow
        coherence_factors = [
            parameters.consistency,
            1.0 - abs(parameters.pitch_dynamics - parameters.volume_dynamics) * 0.2,
            1.0 - abs(parameters.speech_rate - parameters.syllable_timing) * 0.3,
            parameters.naturalness,
        ]

        return sum(coherence_factors) / len(coherence_factors)

    def _calculate_parameter_changes(
        self, base_parameters: Dict[str, Any], transformed_parameters: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate parameter changes from base to transformed."""
        changes = {}

        for param in ["speed", "pitch", "volume"]:
            if param in base_parameters and param in transformed_parameters:
                base_val = base_parameters[param]
                transformed_val = transformed_parameters[param]
                change_ratio = transformed_val / max(base_val, 0.001)
                changes[param] = change_ratio

        return changes

    def _generate_recommendations(
        self,
        request: ProsodicControlRequest,
        parameters: ProsodicParameters,
        result: ProsodicControlResult,
    ) -> List[str]:
        """Generate recommendations for improving prosodic control."""
        recommendations = []

        # Naturalness recommendations
        if result.naturalness_score < 0.7:
            recommendations.append(
                "Consider reducing extreme parameter values for better naturalness"
            )

        # Intelligibility recommendations
        if result.intelligibility_score < 0.7:
            recommendations.append(
                "Adjust speech rate or volume for better intelligibility"
            )

        # Flow quality recommendations
        if result.flow_quality < 0.6:
            recommendations.append(
                "Try SMOOTH or FLOWING coherence level for better speech flow"
            )

        # Speed-specific recommendations
        if isinstance(request.speed_control, (int, float)):
            if request.speed_control > 1.5:
                recommendations.append(
                    "Very fast speech may benefit from enhanced word stress"
                )
            elif request.speed_control < 0.7:
                recommendations.append(
                    "Slow speech can be improved with reduced pause duration"
                )

        # Pitch-specific recommendations
        if isinstance(request.pitch_control, (int, float)):
            if request.pitch_control > 1.4:
                recommendations.append(
                    "High pitch may sound more natural with increased volume"
                )
            elif request.pitch_control < 0.7:
                recommendations.append(
                    "Low pitch may benefit from enhanced emphasis strength"
                )

        # Flow pattern recommendations
        if request.flow_pattern == FlowPattern.DRAMATIC:
            recommendations.append(
                "Dramatic flow pattern may benefit from enhanced expressiveness settings"
            )

        # Context recommendations
        if request.speaking_context:
            context_lower = request.speaking_context.lower()
            if "presentation" in context_lower:
                recommendations.append(
                    "For presentations, consider EXPRESSIVE flow with clear word stress"
                )
            elif "conversation" in context_lower:
                recommendations.append(
                    "For conversations, NATURAL flow with CONVERSATIONAL rhythm works best"
                )

        return recommendations


def create_prosodic_controller(
    validation_service: Optional[VoiceParameterValidationService] = None,
    preview_service: Optional[VoicePreviewService] = None,
) -> ProsodicController:
    """
    Factory function to create prosodic controller with dependencies.

    Args:
        validation_service: Parameter validation service (optional)
        preview_service: Voice preview service (optional)

    Returns:
        ProsodicController: Configured prosodic controller
    """
    # Create parameter provider
    parameter_provider = NaturalProsodicProvider()

    return ProsodicController(
        parameter_provider=parameter_provider,
        validation_service=validation_service,
        preview_service=preview_service,
    )
