"""
Voice Characteristic Mapping System

Implements SF-027: Voice Characteristic Mapping with engine-specific parameter
generation and cross-engine compatibility. Maps parsed voice characteristics
to different TTS engine parameters following Strategy and Factory patterns.

References:
- SF-027: Voice Characteristic Mapping
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

import logging
from typing import Dict, Any, List, Optional, Type
from dataclasses import dataclass
from abc import ABC, abstractmethod
from enum import Enum

try:
    from src.tts_storytelling.core.voice_parser import (
        VoiceCharacteristics,
        Gender,
        AgeGroup,
        VoiceStyle,
    )
    from src.tts_storytelling.utils.logger import setup_logger
except ImportError:
    # Fallback for testing environment
    VoiceCharacteristics = None
    Gender = None
    AgeGroup = None
    VoiceStyle = None
    setup_logger = None


class TTSEngine(Enum):
    """Supported TTS engines for parameter mapping."""

    XTTS = "xtts"
    COQUI = "coqui"
    BARK = "bark"
    TORTOISE = "tortoise"
    GENERIC = "generic"


class ParameterType(Enum):
    """Types of voice parameters."""

    PITCH = "pitch"
    SPEED = "speed"
    VOLUME = "volume"
    EMOTION = "emotion"
    STYLE = "style"
    LANGUAGE = "language"
    SPEAKER_ID = "speaker_id"
    TEMPERATURE = "temperature"
    TOP_K = "top_k"
    TOP_P = "top_p"


@dataclass
class EngineParameter:
    """
    Represents a TTS engine-specific parameter.

    Follows Single Responsibility Principle (SRP) by encapsulating
    parameter information and validation logic.
    """

    name: str
    value: Any
    parameter_type: ParameterType
    valid_range: Optional[tuple] = None
    description: str = ""

    def __post_init__(self):
        """Validate parameter value after initialization."""
        if self.valid_range and isinstance(self.value, (int, float)):
            min_val, max_val = self.valid_range
            if min_val > self.value or self.value > max_val:
                raise ValueError(
                    f"Parameter {self.name} value {self.value} "
                    f"outside valid range {self.valid_range}"
                )

    def to_dict(self) -> Dict[str, Any]:
        """Convert parameter to dictionary format."""
        return {
            "name": self.name,
            "value": self.value,
            "type": self.parameter_type.value,
            "description": self.description,
        }


@dataclass
class EngineParameterSet:
    """
    Complete parameter set for a specific TTS engine.

    Implements Composite Pattern by grouping related parameters
    and providing unified interface for parameter management.
    """

    engine: TTSEngine
    parameters: Dict[str, EngineParameter]
    confidence: float = 1.0
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        """Initialize metadata if not provided."""
        if self.metadata is None:
            self.metadata = {}

    def add_parameter(self, parameter: EngineParameter) -> None:
        """Add parameter to the set."""
        self.parameters[parameter.name] = parameter

    def get_parameter(self, name: str) -> Optional[EngineParameter]:
        """Get parameter by name."""
        return self.parameters.get(name)

    def get_parameter_value(self, name: str, default: Any = None) -> Any:
        """Get parameter value by name with default fallback."""
        param = self.parameters.get(name)
        return param.value if param else default

    def to_dict(self) -> Dict[str, Any]:
        """Convert parameter set to dictionary format."""
        return {
            "engine": self.engine.value,
            "confidence": self.confidence,
            "parameters": {
                name: param.to_dict() for name, param in self.parameters.items()
            },
            "metadata": self.metadata,
        }

    def get_engine_config(self) -> Dict[str, Any]:
        """Get engine-specific configuration dictionary."""
        return {param.name: param.value for param in self.parameters.values()}


class VoiceCharacteristicMapper(ABC):
    """
    Abstract base class for voice characteristic mapping.

    Implements Strategy Pattern for different engine-specific
    mapping strategies with common interface.
    """

    @abstractmethod
    def map_characteristics(
        self, characteristics: VoiceCharacteristics
    ) -> EngineParameterSet:
        """Map voice characteristics to engine-specific parameters."""
        raise NotImplementedError

    @abstractmethod
    def get_supported_parameters(self) -> List[ParameterType]:
        """Get list of supported parameter types for this engine."""
        raise NotImplementedError

    @abstractmethod
    def validate_parameters(self, parameter_set: EngineParameterSet) -> bool:
        """Validate parameter set for this engine."""
        raise NotImplementedError


class XTTSMapper(VoiceCharacteristicMapper):
    """
    XTTS engine parameter mapper.

    Maps voice characteristics to XTTS-specific parameters including
    voice cloning, speaker selection, and neural synthesis parameters.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize XTTS mapper."""
        self.logger = logger or logging.getLogger(__name__)
        self.supported_parameters = [
            ParameterType.PITCH,
            ParameterType.SPEED,
            ParameterType.VOLUME,
            ParameterType.EMOTION,
            ParameterType.STYLE,
            ParameterType.LANGUAGE,
            ParameterType.SPEAKER_ID,
            ParameterType.TEMPERATURE,
        ]

        # XTTS-specific voice mappings
        self.speaker_mappings = self._initialize_speaker_mappings()
        self.emotion_mappings = self._initialize_emotion_mappings()

    def _initialize_speaker_mappings(self) -> Dict[str, Dict[str, str]]:
        """Initialize speaker ID mappings for different characteristics."""
        return {
            "male_adult": {
                "professional": "male_adult_professional",
                "narrator": "male_adult_narrator",
                "conversational": "male_adult_casual",
                "storyteller": "male_adult_storyteller",
            },
            "female_adult": {
                "professional": "female_adult_professional",
                "narrator": "female_adult_narrator",
                "conversational": "female_adult_casual",
                "storyteller": "female_adult_storyteller",
            },
            "male_young": {
                "conversational": "male_young_casual",
                "character": "male_young_character",
            },
            "female_young": {
                "conversational": "female_young_casual",
                "character": "female_young_character",
            },
            "male_elderly": {
                "storyteller": "male_elderly_wise",
                "narrator": "male_elderly_narrator",
            },
            "female_elderly": {
                "storyteller": "female_elderly_wise",
                "narrator": "female_elderly_narrator",
            },
        }

    def _initialize_emotion_mappings(self) -> Dict[str, float]:
        """Initialize emotion to temperature mappings."""
        return {
            "neutral": 0.7,
            "happy": 0.8,
            "excited": 0.9,
            "calm": 0.6,
            "sad": 0.5,
            "angry": 0.8,
            "confident": 0.7,
            "gentle": 0.6,
            "mysterious": 0.5,
            "dramatic": 0.9,
        }

    def map_characteristics(
        self, characteristics: VoiceCharacteristics
    ) -> EngineParameterSet:
        """
        Map voice characteristics to XTTS parameters.

        Implements SF-027 requirements for engine-specific parameter generation.

        Args:
            characteristics: Parsed voice characteristics

        Returns:
            EngineParameterSet: XTTS-specific parameters
        """
        parameters = {}

        # Map speaker ID based on gender, age, and style
        speaker_id = self._map_speaker_id(characteristics)
        if speaker_id:
            parameters["speaker_id"] = EngineParameter(
                name="speaker_id",
                value=speaker_id,
                parameter_type=ParameterType.SPEAKER_ID,
                description="XTTS speaker voice identity",
            )

        # Map prosodic parameters
        pitch = self._calculate_pitch(characteristics)
        parameters["pitch"] = EngineParameter(
            name="pitch",
            value=pitch,
            parameter_type=ParameterType.PITCH,
            valid_range=(0.5, 2.0),
            description="Voice pitch adjustment",
        )

        speed = self._calculate_speed(characteristics)
        parameters["speed"] = EngineParameter(
            name="speed",
            value=speed,
            parameter_type=ParameterType.SPEED,
            valid_range=(0.25, 4.0),
            description="Speech speed adjustment",
        )

        volume = self._calculate_volume(characteristics)
        parameters["volume"] = EngineParameter(
            name="volume",
            value=volume,
            parameter_type=ParameterType.VOLUME,
            valid_range=(0.1, 1.0),
            description="Audio volume level",
        )

        # Map emotion to temperature parameter
        temperature = self._map_emotion_to_temperature(
            characteristics.emotional_tone.value
        )
        parameters["temperature"] = EngineParameter(
            name="temperature",
            value=temperature,
            parameter_type=ParameterType.TEMPERATURE,
            valid_range=(0.1, 1.0),
            description="Neural synthesis creativity",
        )

        # Add language parameter
        parameters["language"] = EngineParameter(
            name="language",
            value="en",  # Default to English for XTTS
            parameter_type=ParameterType.LANGUAGE,
            description="Target language code",
        )

        return EngineParameterSet(
            engine=TTSEngine.XTTS,
            parameters=parameters,
            confidence=characteristics.overall_confidence,
            metadata={
                "source_description": characteristics.source_description,
                "mapping_strategy": "xtts_neural",
                "voice_cloning_enabled": True,
            },
        )

    def _map_speaker_id(self, characteristics: VoiceCharacteristics) -> Optional[str]:
        """Map characteristics to XTTS speaker ID."""
        gender_key = f"{characteristics.gender.value}_{characteristics.age_group.value}"
        style_key = characteristics.voice_style.value

        gender_mapping = self.speaker_mappings.get(gender_key, {})
        return gender_mapping.get(style_key, gender_mapping.get("conversational"))

    def _calculate_pitch(self, characteristics: VoiceCharacteristics) -> float:
        """Calculate pitch adjustment for XTTS."""
        pitch = 1.0

        # Gender adjustments
        if characteristics.gender == Gender.MALE:
            pitch *= 0.85
        elif characteristics.gender == Gender.FEMALE:
            pitch *= 1.15
        elif characteristics.gender == Gender.CHILD:
            pitch *= 1.4

        # Age adjustments
        if characteristics.age_group == AgeGroup.CHILD:
            pitch *= 1.3
        elif characteristics.age_group == AgeGroup.ELDERLY:
            pitch *= 0.9
        elif characteristics.age_group == AgeGroup.YOUNG:
            pitch *= 1.05

        # Emotion adjustments
        emotion_adjustments = {
            "happy": 1.1,
            "excited": 1.15,
            "angry": 0.9,
            "sad": 0.85,
            "calm": 0.95,
            "confident": 1.0,
            "gentle": 1.05,
        }
        pitch *= emotion_adjustments.get(characteristics.emotional_tone.value, 1.0)

        return max(0.5, min(2.0, pitch))

    def _calculate_speed(self, characteristics: VoiceCharacteristics) -> float:
        """Calculate speed adjustment for XTTS."""
        speed = 1.0

        # Style adjustments
        style_adjustments = {
            "narrator": 0.9,
            "storyteller": 0.85,
            "professional": 0.95,
            "conversational": 1.0,
            "character": 1.1,
        }
        speed *= style_adjustments.get(characteristics.voice_style.value, 1.0)

        # Emotion adjustments
        emotion_adjustments = {
            "excited": 1.2,
            "angry": 1.1,
            "calm": 0.85,
            "gentle": 0.9,
            "confident": 1.0,
            "sad": 0.8,
        }
        speed *= emotion_adjustments.get(characteristics.emotional_tone.value, 1.0)

        return max(0.25, min(4.0, speed))

    def _calculate_volume(self, characteristics: VoiceCharacteristics) -> float:
        """Calculate volume adjustment for XTTS."""
        volume = 0.8

        # Emotion adjustments
        emotion_adjustments = {
            "angry": 0.9,
            "excited": 0.85,
            "confident": 0.8,
            "gentle": 0.7,
            "calm": 0.75,
            "sad": 0.7,
        }
        volume *= emotion_adjustments.get(characteristics.emotional_tone.value, 1.0)

        # Style adjustments
        if characteristics.voice_style == VoiceStyle.PROFESSIONAL:
            volume *= 0.9
        elif characteristics.voice_style == VoiceStyle.CHARACTER:
            volume *= 0.85

        return max(0.1, min(1.0, volume))

    def _map_emotion_to_temperature(self, emotion: str) -> float:
        """Map emotional tone to XTTS temperature parameter."""
        return self.emotion_mappings.get(emotion, 0.7)

    def get_supported_parameters(self) -> List[ParameterType]:
        """Get supported parameter types for XTTS."""
        return self.supported_parameters.copy()

    def validate_parameters(self, parameter_set: EngineParameterSet) -> bool:
        """Validate XTTS parameter set."""
        if parameter_set.engine != TTSEngine.XTTS:
            return False

        required_params = ["speaker_id", "temperature"]
        for param_name in required_params:
            if param_name not in parameter_set.parameters:
                self.logger.warning(f"Missing required XTTS parameter: {param_name}")
                return False

        return True


class CoquiMapper(VoiceCharacteristicMapper):
    """
    Coqui TTS engine parameter mapper.

    Maps voice characteristics to Coqui TTS parameters for
    traditional TTS synthesis approaches.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize Coqui mapper."""
        self.logger = logger or logging.getLogger(__name__)
        self.supported_parameters = [
            ParameterType.PITCH,
            ParameterType.SPEED,
            ParameterType.VOLUME,
            ParameterType.LANGUAGE,
            ParameterType.SPEAKER_ID,
        ]

    def map_characteristics(
        self, characteristics: VoiceCharacteristics
    ) -> EngineParameterSet:
        """Map voice characteristics to Coqui TTS parameters."""
        parameters = {}

        # Basic prosodic parameters
        parameters["pitch"] = EngineParameter(
            name="pitch",
            value=self._calculate_basic_pitch(characteristics),
            parameter_type=ParameterType.PITCH,
            valid_range=(0.5, 2.0),
        )

        parameters["speed"] = EngineParameter(
            name="speed",
            value=self._calculate_basic_speed(characteristics),
            parameter_type=ParameterType.SPEED,
            valid_range=(0.5, 2.0),
        )

        parameters["volume"] = EngineParameter(
            name="volume",
            value=0.8,
            parameter_type=ParameterType.VOLUME,
            valid_range=(0.1, 1.0),
        )

        return EngineParameterSet(
            engine=TTSEngine.COQUI,
            parameters=parameters,
            confidence=characteristics.overall_confidence
            * 0.8,  # Slightly lower confidence
            metadata={"mapping_strategy": "coqui_traditional"},
        )

    def _calculate_basic_pitch(self, characteristics: VoiceCharacteristics) -> float:
        """Calculate basic pitch for Coqui TTS."""
        pitch = 1.0
        if characteristics.gender == Gender.MALE:
            pitch = 0.9
        elif characteristics.gender == Gender.FEMALE:
            pitch = 1.1
        return pitch

    def _calculate_basic_speed(self, characteristics: VoiceCharacteristics) -> float:
        """Calculate basic speed for Coqui TTS."""
        if characteristics.voice_style == VoiceStyle.NARRATOR:
            return 0.9
        if characteristics.voice_style == VoiceStyle.CONVERSATIONAL:
            return 1.0
        return 0.95

    def get_supported_parameters(self) -> List[ParameterType]:
        """Get supported parameter types for Coqui TTS."""
        return self.supported_parameters.copy()

    def validate_parameters(self, parameter_set: EngineParameterSet) -> bool:
        """Validate Coqui TTS parameter set."""
        return parameter_set.engine == TTSEngine.COQUI


class VoiceCharacteristicMappingFactory:
    """
    Factory for creating voice characteristic mappers.

    Implements Factory Pattern for creating appropriate mappers
    based on target TTS engine with extensibility support.
    """

    _mappers: Dict[TTSEngine, Type[VoiceCharacteristicMapper]] = {
        TTSEngine.XTTS: XTTSMapper,
        TTSEngine.COQUI: CoquiMapper,
    }

    @classmethod
    def create_mapper(
        cls, engine: TTSEngine, logger: Optional[logging.Logger] = None
    ) -> VoiceCharacteristicMapper:
        """
        Create appropriate mapper for target engine.

        Args:
            engine: Target TTS engine
            logger: Optional logger instance

        Returns:
            VoiceCharacteristicMapper: Engine-specific mapper

        Raises:
            ValueError: If engine is not supported
        """
        mapper_class = cls._mappers.get(engine)
        if not mapper_class:
            raise ValueError(f"Unsupported TTS engine: {engine}")

        return mapper_class(logger=logger)

    @classmethod
    def register_mapper(
        cls, engine: TTSEngine, mapper_class: Type[VoiceCharacteristicMapper]
    ) -> None:
        """Register new mapper for engine (for extensibility)."""
        cls._mappers[engine] = mapper_class

    @classmethod
    def get_supported_engines(cls) -> List[TTSEngine]:
        """Get list of supported engines."""
        return list(cls._mappers.keys())


class CrossEngineVoiceMappingService:
    """
    Cross-engine voice mapping service.

    Implements Facade Pattern providing unified interface for
    voice characteristic mapping across multiple TTS engines
    with cross-engine compatibility support.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize cross-engine mapping service."""
        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        self.factory = VoiceCharacteristicMappingFactory()
        self._cached_mappers: Dict[TTSEngine, VoiceCharacteristicMapper] = {}

        self.logger.info("Cross-Engine Voice Mapping Service initialized")

    def map_to_engine(
        self, characteristics: VoiceCharacteristics, target_engine: TTSEngine
    ) -> EngineParameterSet:
        """
        Map voice characteristics to specific engine parameters.

        Implements SF-027 core functionality for engine-specific mapping.

        Args:
            characteristics: Parsed voice characteristics
            target_engine: Target TTS engine

        Returns:
            EngineParameterSet: Engine-specific parameters
        """
        try:
            # Get or create mapper for target engine
            mapper = self._get_mapper(target_engine)

            # Map characteristics to engine parameters
            parameter_set = mapper.map_characteristics(characteristics)

            # Validate parameters
            if not mapper.validate_parameters(parameter_set):
                self.logger.warning("Parameter validation failed for %s", target_engine)

            self.logger.info(
                "Mapped voice characteristics to %s parameters (confidence: %.2f)",
                target_engine,
                parameter_set.confidence,
            )

            return parameter_set

        except (ValueError, KeyError, AttributeError) as e:
            self.logger.error(
                "Failed to map characteristics to %s: %s", target_engine, e
            )
            raise

    def map_to_multiple_engines(
        self, characteristics: VoiceCharacteristics, target_engines: List[TTSEngine]
    ) -> Dict[TTSEngine, EngineParameterSet]:
        """
        Map voice characteristics to multiple engines for cross-compatibility.

        Args:
            characteristics: Parsed voice characteristics
            target_engines: List of target TTS engines

        Returns:
            Dict mapping engines to their parameter sets
        """
        results = {}

        for engine in target_engines:
            try:
                parameter_set = self.map_to_engine(characteristics, engine)
                results[engine] = parameter_set
            except (ValueError, KeyError, AttributeError) as e:
                self.logger.error("Failed to map to %s: %s", engine, e)
                # Continue with other engines

        self.logger.info("Mapped characteristics to %d engines", len(results))
        return results

    def get_cross_engine_compatibility(
        self, characteristics: VoiceCharacteristics
    ) -> Dict[str, Any]:
        """
        Analyze cross-engine compatibility for voice characteristics.

        Returns:
            Dict with compatibility analysis across engines
        """
        supported_engines = self.factory.get_supported_engines()
        compatibility_info = {
            "supported_engines": [engine.value for engine in supported_engines],
            "engine_capabilities": {},
            "recommended_engine": None,
            "compatibility_score": 0.0,
        }

        # Analyze each engine's capabilities
        for engine in supported_engines:
            try:
                mapper = self._get_mapper(engine)
                supported_params = mapper.get_supported_parameters()

                compatibility_info["engine_capabilities"][engine.value] = {
                    "supported_parameters": [param.value for param in supported_params],
                    "parameter_count": len(supported_params),
                }

            except (ValueError, KeyError, AttributeError) as e:
                self.logger.warning("Failed to analyze %s capabilities: %s", engine, e)

        # Recommend best engine based on characteristics
        compatibility_info["recommended_engine"] = self._recommend_engine(
            characteristics
        )

        return compatibility_info

    def _get_mapper(self, engine: TTSEngine) -> VoiceCharacteristicMapper:
        """Get cached mapper or create new one."""
        if engine not in self._cached_mappers:
            self._cached_mappers[engine] = self.factory.create_mapper(
                engine, self.logger
            )
        return self._cached_mappers[engine]

    def _recommend_engine(self, characteristics: VoiceCharacteristics) -> str:
        """Recommend best engine based on characteristics."""
        # For high confidence and complex characteristics, recommend XTTS
        if characteristics.overall_confidence > 0.7:
            return TTSEngine.XTTS.value

        # For simpler characteristics, Coqui TTS might be sufficient
        return TTSEngine.COQUI.value

    def convert_between_engines(
        self, source_parameters: EngineParameterSet, target_engine: TTSEngine
    ) -> EngineParameterSet:
        """
        Convert parameters between different engines.

        Enables cross-engine parameter portability.

        Args:
            source_parameters: Parameters from source engine
            target_engine: Target engine for conversion

        Returns:
            EngineParameterSet: Converted parameters
        """
        # Create basic characteristics from source parameters
        # This is a simplified conversion - in practice, you might want
        # more sophisticated parameter translation

        target_params = {}

        # Map common parameters
        common_mappings = {
            ParameterType.PITCH: "pitch",
            ParameterType.SPEED: "speed",
            ParameterType.VOLUME: "volume",
        }

        for param_type, param_name in common_mappings.items():
            if param_type in [
                p.parameter_type for p in source_parameters.parameters.values()
            ]:
                source_param = next(
                    p
                    for p in source_parameters.parameters.values()
                    if p.parameter_type == param_type
                )

                target_params[param_name] = EngineParameter(
                    name=param_name,
                    value=source_param.value,
                    parameter_type=param_type,
                    description=f"Converted from {source_parameters.engine.value}",
                )

        return EngineParameterSet(
            engine=target_engine,
            parameters=target_params,
            confidence=source_parameters.confidence
            * 0.8,  # Reduced confidence for conversion
            metadata={
                "converted_from": source_parameters.engine.value,
                "conversion_strategy": "basic_mapping",
            },
        )
