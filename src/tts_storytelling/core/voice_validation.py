"""
Voice Parameter Validation System

Implements SF-029: Parameter Validation with voice parameter range enforcement,
invalid combination prevention, and comprehensive validation rules following
Strategy and Specification patterns.

References:
- SF-029: Parameter Validation
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

import logging
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass
from abc import ABC, abstractmethod
from enum import Enum


try:
    from src.tts_storytelling.core.voice_customizer import (
        Gender,
        AgeGroup,
        VoiceStyle,
        VoiceParameters,
    )
    from src.tts_storytelling.utils.logger import setup_logger
except ImportError:
    # Fallback for testing environment
    Gender = None
    AgeGroup = None
    VoiceStyle = None
    VoiceParameters = None
    setup_logger = None


class ValidationSeverity(Enum):
    """Severity levels for validation issues."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ValidationType(Enum):
    """Types of validation checks."""

    RANGE = "range"
    COMBINATION = "combination"
    COMPATIBILITY = "compatibility"
    LOGICAL = "logical"
    ENGINE_SPECIFIC = "engine_specific"


@dataclass
class ValidationResult:  # pylint: disable=too-many-instance-attributes
    """
    Result of parameter validation.

    Implements Value Object pattern for immutable validation outcomes
    with detailed error reporting and suggestion generation.
    """

    is_valid: bool
    severity: ValidationSeverity
    validation_type: ValidationType
    parameter_name: str
    current_value: Any
    expected_range: Optional[Tuple[Any, Any]] = None
    error_message: str = ""
    suggestion: str = ""
    corrected_value: Optional[Any] = None
    related_parameters: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert validation result to dictionary format."""
        return {
            "is_valid": self.is_valid,
            "severity": self.severity.value,
            "validation_type": self.validation_type.value,
            "parameter_name": self.parameter_name,
            "current_value": self.current_value,
            "expected_range": self.expected_range,
            "error_message": self.error_message,
            "suggestion": self.suggestion,
            "corrected_value": self.corrected_value,
            "related_parameters": self.related_parameters or [],
        }


@dataclass
class ValidationReport:
    """
    Comprehensive validation report.

    Contains all validation results with summary statistics
    and overall validation status.
    """

    is_valid: bool
    results: List[ValidationResult]
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    suggestions: List[str] = None
    corrected_parameters: Dict[str, Any] = None

    def __post_init__(self):
        """Initialize computed fields."""
        if self.suggestions is None:
            self.suggestions = []
        if self.corrected_parameters is None:
            self.corrected_parameters = {}

        # Count issues by severity
        for result in self.results:
            if result.severity in (
                ValidationSeverity.ERROR,
                ValidationSeverity.CRITICAL,
            ):
                self.error_count += 1
            elif result.severity == ValidationSeverity.WARNING:
                self.warning_count += 1
            elif result.severity == ValidationSeverity.INFO:
                self.info_count += 1

            # Collect suggestions
            if result.suggestion and result.suggestion not in self.suggestions:
                self.suggestions.append(result.suggestion)

            # Collect corrections
            if result.corrected_value is not None:
                self.corrected_parameters[
                    result.parameter_name
                ] = result.corrected_value

    def get_errors(self) -> List[ValidationResult]:
        """Get all error-level validation results."""
        return [
            r
            for r in self.results
            if r.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]
        ]

    def get_warnings(self) -> List[ValidationResult]:
        """Get all warning-level validation results."""
        return [r for r in self.results if r.severity == ValidationSeverity.WARNING]

    def has_critical_errors(self) -> bool:
        """Check if there are any critical validation errors."""
        return any(r.severity == ValidationSeverity.CRITICAL for r in self.results)

    def to_dict(self) -> Dict[str, Any]:
        """Convert validation report to dictionary format."""
        return {
            "is_valid": self.is_valid,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "info_count": self.info_count,
            "suggestions": self.suggestions,
            "corrected_parameters": self.corrected_parameters,
            "results": [result.to_dict() for result in self.results],
        }


class ParameterValidator(ABC):
    """
    Abstract base class for parameter validators.

    Implements Strategy Pattern for different validation strategies
    with common interface for parameter checking.
    """

    @abstractmethod
    def validate(self, value: Any, context: Dict[str, Any] = None) -> ValidationResult:
        """Validate parameter value with optional context."""
        raise NotImplementedError

    @abstractmethod
    def get_valid_range(self) -> Optional[Tuple[Any, Any]]:
        """Get valid range for this parameter."""
        raise NotImplementedError

    @abstractmethod
    def suggest_correction(
        self, invalid_value: Any, context: Dict[str, Any] = None
    ) -> Optional[Any]:
        """Suggest corrected value for invalid input."""
        raise NotImplementedError


class NumericRangeValidator(ParameterValidator):
    """
    Validator for numeric parameters with range constraints.

    Validates pitch, speed, volume, and other numeric voice parameters
    with configurable range checking and automatic correction.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        parameter_name: str,
        min_value: float,
        max_value: float,
        optimal_range: Optional[Tuple[float, float]] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize numeric range validator."""
        self.parameter_name = parameter_name
        self.min_value = min_value
        self.max_value = max_value
        self.optimal_range = optimal_range or (min_value, max_value)
        self.logger = logger or logging.getLogger(__name__)

    def validate(self, value: Any, context: Dict[str, Any] = None) -> ValidationResult:
        """Validate numeric parameter value."""
        try:
            numeric_value = float(value)
        except (ValueError, TypeError):
            return ValidationResult(
                is_valid=False,
                severity=ValidationSeverity.ERROR,
                validation_type=ValidationType.RANGE,
                parameter_name=self.parameter_name,
                current_value=value,
                expected_range=(self.min_value, self.max_value),
                error_message=f"Parameter '{self.parameter_name}' must be numeric, got {type(value).__name__}",
                suggestion=f"Use a number between {self.min_value} and {self.max_value}",
                corrected_value=self._clamp_value(1.0),  # Default to 1.0
            )

        # Check range bounds
        if numeric_value < self.min_value or numeric_value > self.max_value:
            corrected_value = self._clamp_value(numeric_value)
            severity = (
                ValidationSeverity.ERROR
                if abs(numeric_value - corrected_value) > 0.2
                else ValidationSeverity.WARNING
            )

            return ValidationResult(
                is_valid=False,
                severity=severity,
                validation_type=ValidationType.RANGE,
                parameter_name=self.parameter_name,
                current_value=numeric_value,
                expected_range=(self.min_value, self.max_value),
                error_message=f"Parameter '{self.parameter_name}' value {numeric_value} outside valid range [{self.min_value}, {self.max_value}]",
                suggestion=f"Use value between {self.min_value} and {self.max_value}",
                corrected_value=corrected_value,
            )

        # Check optimal range
        if not self.optimal_range[0] <= numeric_value <= self.optimal_range[1]:
            return ValidationResult(
                is_valid=True,
                severity=ValidationSeverity.INFO,
                validation_type=ValidationType.RANGE,
                parameter_name=self.parameter_name,
                current_value=numeric_value,
                expected_range=self.optimal_range,
                error_message="",
                suggestion=f"For optimal results, consider using values between {self.optimal_range[0]} and {self.optimal_range[1]}",
            )

        return ValidationResult(
            is_valid=True,
            severity=ValidationSeverity.INFO,
            validation_type=ValidationType.RANGE,
            parameter_name=self.parameter_name,
            current_value=numeric_value,
        )

    def get_valid_range(self) -> Tuple[float, float]:
        """Get valid range for this parameter."""
        return (self.min_value, self.max_value)

    def suggest_correction(
        self, invalid_value: Any, context: Dict[str, Any] = None
    ) -> float:
        """Suggest corrected value for invalid input."""
        try:
            numeric_value = float(invalid_value)
            return self._clamp_value(numeric_value)
        except (ValueError, TypeError):
            return 1.0  # Default neutral value

    def _clamp_value(self, value: float) -> float:
        """Clamp value to valid range."""
        return max(self.min_value, min(self.max_value, value))


class EnumValidator(ParameterValidator):
    """
    Validator for enumerated parameters.

    Validates gender, age group, voice style, and other categorical
    voice parameters with fuzzy matching and suggestion generation.
    """

    def __init__(
        self,
        parameter_name: str,
        valid_values: Set[Any],
        fuzzy_mappings: Optional[Dict[str, Any]] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize enum validator."""
        self.parameter_name = parameter_name
        self.valid_values = valid_values
        self.fuzzy_mappings = fuzzy_mappings or {}
        self.logger = logger or logging.getLogger(__name__)

    def validate(self, value: Any, context: Dict[str, Any] = None) -> ValidationResult:
        """Validate enumerated parameter value."""
        if value in self.valid_values:
            return ValidationResult(
                is_valid=True,
                severity=ValidationSeverity.INFO,
                validation_type=ValidationType.RANGE,
                parameter_name=self.parameter_name,
                current_value=value,
            )

        # Try fuzzy matching
        corrected_value = self._fuzzy_match(value)
        if corrected_value:
            return ValidationResult(
                is_valid=False,
                severity=ValidationSeverity.WARNING,
                validation_type=ValidationType.RANGE,
                parameter_name=self.parameter_name,
                current_value=value,
                error_message=f"Parameter '{self.parameter_name}' has invalid value '{value}'",
                suggestion=f"Did you mean '{corrected_value}'?",
                corrected_value=corrected_value,
            )

        return ValidationResult(
            is_valid=False,
            severity=ValidationSeverity.ERROR,
            validation_type=ValidationType.RANGE,
            parameter_name=self.parameter_name,
            current_value=value,
            error_message=f"Parameter '{self.parameter_name}' has invalid value '{value}'",
            suggestion=f"Valid values are: {', '.join(str(v) for v in self.valid_values)}",
            corrected_value=list(self.valid_values)[0] if self.valid_values else None,
        )

    def get_valid_range(self) -> Set[Any]:
        """Get valid values for this parameter."""
        return self.valid_values

    def suggest_correction(
        self, invalid_value: Any, context: Dict[str, Any] = None
    ) -> Optional[Any]:
        """Suggest corrected value for invalid input."""
        return self._fuzzy_match(invalid_value)

    def _fuzzy_match(self, value: Any) -> Optional[Any]:
        """Attempt fuzzy matching for invalid values."""
        value_str = str(value).lower()

        # Check fuzzy mappings first
        if value_str in self.fuzzy_mappings:
            return self.fuzzy_mappings[value_str]

        # Try partial matching
        for valid_value in self.valid_values:
            valid_str = str(valid_value).lower()
            if value_str in valid_str or valid_str in value_str:
                return valid_value

        return None


class CombinationValidator:  # pylint: disable=too-few-public-methods
    """
    Validator for parameter combinations.

    Implements Specification Pattern for complex validation rules
    that check relationships between multiple parameters.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize combination validator."""
        self.logger = logger or logging.getLogger(__name__)
        self.rules = self._initialize_combination_rules()

    def _initialize_combination_rules(self) -> List[Dict[str, Any]]:
        """Initialize parameter combination rules."""
        return [
            # Rule: Child voices should have higher pitch
            {
                "name": "child_voice_pitch",
                "description": "Child voices should have higher pitch (>1.2)",
                "condition": lambda params: (
                    params.get("age_group") == AgeGroup.CHILD if AgeGroup else False
                ),
                "check": lambda params: params.get("pitch", 1.0) > 1.2,
                "severity": ValidationSeverity.WARNING,
                "message": "Child voices typically have higher pitch",
                "suggestion": "Consider increasing pitch to 1.3 or higher for child voices",
                "correction": lambda params: {
                    "pitch": max(1.3, params.get("pitch", 1.0))
                },
            },
            # Rule: Elderly voices should have slower speed
            {
                "name": "elderly_voice_speed",
                "description": "Elderly voices should have slower speaking speed (<0.9)",
                "condition": lambda params: (
                    params.get("age_group") == AgeGroup.ELDERLY if AgeGroup else False
                ),
                "check": lambda params: params.get("speed", 1.0) < 0.9,
                "severity": ValidationSeverity.WARNING,
                "message": "Elderly voices typically speak slower",
                "suggestion": "Consider reducing speed to 0.8 or lower for elderly voices",
                "correction": lambda params: {
                    "speed": min(0.8, params.get("speed", 1.0))
                },
            },
            # Rule: Professional style should have moderate parameters
            {
                "name": "professional_voice_moderation",
                "description": "Professional voices should use moderate parameters",
                "condition": lambda params: (
                    params.get("style") == VoiceStyle.PROFESSIONAL
                    if VoiceStyle
                    else False
                ),
                "check": lambda params: (
                    0.8 <= params.get("pitch", 1.0) <= 1.2
                    and 0.9 <= params.get("speed", 1.0) <= 1.1
                    and 0.7 <= params.get("volume", 1.0) <= 0.9
                ),
                "severity": ValidationSeverity.INFO,
                "message": "Professional voices work best with moderate parameters",
                "suggestion": "Use moderate pitch (0.8-1.2), speed (0.9-1.1), and volume (0.7-0.9)",
                "correction": lambda params: {
                    "pitch": max(0.8, min(1.2, params.get("pitch", 1.0))),
                    "speed": max(0.9, min(1.1, params.get("speed", 1.0))),
                    "volume": max(0.7, min(0.9, params.get("volume", 1.0))),
                },
            },
            # Rule: Narrator style should prioritize clarity
            {
                "name": "narrator_voice_clarity",
                "description": "Narrator voices should prioritize clarity",
                "condition": lambda params: (
                    params.get("style") == VoiceStyle.NARRATOR if VoiceStyle else False
                ),
                "check": lambda params: (
                    params.get("speed", 1.0) <= 1.0 and params.get("volume", 1.0) >= 0.7
                ),
                "severity": ValidationSeverity.INFO,
                "message": "Narrator voices should be clear and well-paced",
                "suggestion": "Use slower speed (≤1.0) and adequate volume (≥0.7) for narration",
                "correction": lambda params: {
                    "speed": min(1.0, params.get("speed", 1.0)),
                    "volume": max(0.7, params.get("volume", 1.0)),
                },
            },
            # Rule: Extreme parameter combinations
            {
                "name": "extreme_combination_check",
                "description": "Avoid extreme parameter combinations",
                "condition": lambda params: True,  # Always check
                "check": lambda params: not (
                    (params.get("pitch", 1.0) > 1.8 and params.get("speed", 1.0) > 1.5)
                    or (
                        params.get("pitch", 1.0) < 0.6
                        and params.get("speed", 1.0) < 0.6
                    )
                    or (
                        params.get("volume", 1.0) < 0.3
                        and params.get("speed", 1.0) > 1.5
                    )
                ),
                "severity": ValidationSeverity.WARNING,
                "message": "Extreme parameter combinations may sound unnatural",
                "suggestion": "Avoid very high pitch with very fast speed, or very low volume with very fast speed",
                "correction": self._moderate_extreme_combinations,
            },
        ]

    def validate_combinations(
        self, parameters: Dict[str, Any]
    ) -> List[ValidationResult]:
        """Validate parameter combinations against rules."""
        results = []

        for rule in self.rules:
            try:
                # Check if rule condition applies
                if not rule["condition"](parameters):
                    continue

                # Check if rule passes
                if rule["check"](parameters):
                    continue

                # Rule failed, create validation result
                if "correction" in rule:
                    if callable(rule["correction"]):
                        correction = rule["correction"](parameters)
                    else:
                        correction = rule["correction"]
                else:
                    correction = None

                result = ValidationResult(
                    is_valid=False,
                    severity=rule["severity"],
                    validation_type=ValidationType.COMBINATION,
                    parameter_name="combination",
                    current_value=parameters,
                    error_message=rule["message"],
                    suggestion=rule["suggestion"],
                    corrected_value=correction,
                    related_parameters=list(correction.keys()) if correction else None,
                )

                results.append(result)

            except (ValueError, KeyError, TypeError) as e:
                self.logger.warning(
                    "Failed to evaluate combination rule %s: %s", rule["name"], e
                )

        return results

    def _moderate_extreme_combinations(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Moderate extreme parameter combinations."""
        corrections = {}

        pitch = params.get("pitch", 1.0)
        speed = params.get("speed", 1.0)
        volume = params.get("volume", 1.0)

        # High pitch + high speed -> reduce one
        if pitch > 1.8 and speed > 1.5:
            corrections["pitch"] = min(1.5, pitch)
            corrections["speed"] = min(1.2, speed)

        # Low pitch + low speed -> increase one
        elif pitch < 0.6 and speed < 0.6:
            corrections["pitch"] = max(0.7, pitch)
            corrections["speed"] = max(0.8, speed)

        # Low volume + high speed -> adjust
        elif volume < 0.3 and speed > 1.5:
            corrections["volume"] = 0.5
            corrections["speed"] = min(1.2, speed)

        return corrections


class EngineCompatibilityValidator:  # pylint: disable=too-few-public-methods
    """
    Validator for engine-specific compatibility.

    Validates parameters against specific TTS engine capabilities
    and limitations with engine-specific correction suggestions.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize engine compatibility validator."""
        self.logger = logger or logging.getLogger(__name__)
        self.engine_specs = self._initialize_engine_specifications()

    def _initialize_engine_specifications(self) -> Dict[str, Dict[str, Any]]:
        """Initialize engine-specific parameter specifications."""
        return {
            "xtts": {
                "supported_parameters": [
                    "pitch",
                    "speed",
                    "volume",
                    "speaker_id",
                    "temperature",
                    "language",
                ],
                "parameter_ranges": {
                    "pitch": (0.5, 2.0),
                    "speed": (0.25, 4.0),
                    "volume": (0.1, 1.0),
                    "temperature": (0.1, 1.0),
                },
                "optimal_ranges": {
                    "pitch": (0.8, 1.5),
                    "speed": (0.7, 1.3),
                    "volume": (0.6, 0.9),
                    "temperature": (0.5, 0.8),
                },
                "required_parameters": ["speaker_id"],
                "limitations": {
                    "max_concurrent_voices": 5,
                    "supported_languages": [
                        "en",
                        "es",
                        "fr",
                        "de",
                        "it",
                        "pt",
                        "pl",
                        "tr",
                        "ru",
                        "nl",
                        "cs",
                        "ar",
                        "zh",
                        "ja",
                        "hi",
                    ],
                },
            },
            "coqui": {
                "supported_parameters": ["pitch", "speed", "volume", "language"],
                "parameter_ranges": {
                    "pitch": (0.5, 2.0),
                    "speed": (0.5, 2.0),
                    "volume": (0.1, 1.0),
                },
                "optimal_ranges": {
                    "pitch": (0.8, 1.2),
                    "speed": (0.8, 1.2),
                    "volume": (0.7, 0.9),
                },
                "required_parameters": [],
                "limitations": {
                    "max_concurrent_voices": 3,
                    "supported_languages": ["en", "es", "fr", "de"],
                },
            },
        }

    def validate_engine_compatibility(
        self, parameters: Dict[str, Any], engine: str
    ) -> List[ValidationResult]:
        """Validate parameters for specific engine compatibility."""
        results = []

        if engine not in self.engine_specs:
            results.append(
                ValidationResult(
                    is_valid=False,
                    severity=ValidationSeverity.ERROR,
                    validation_type=ValidationType.ENGINE_SPECIFIC,
                    parameter_name="engine",
                    current_value=engine,
                    error_message=f"Unsupported TTS engine: {engine}",
                    suggestion=f"Supported engines: {', '.join(self.engine_specs.keys())}",
                )
            )
            return results

        engine_spec = self.engine_specs[engine]

        # Check supported parameters
        for param_name in parameters:
            if param_name not in engine_spec["supported_parameters"]:
                results.append(
                    ValidationResult(
                        is_valid=False,
                        severity=ValidationSeverity.WARNING,
                        validation_type=ValidationType.ENGINE_SPECIFIC,
                        parameter_name=param_name,
                        current_value=parameters[param_name],
                        error_message=f"Parameter '{param_name}' not supported by {engine} engine",
                        suggestion=f"Supported parameters: {', '.join(engine_spec['supported_parameters'])}",
                    )
                )

        # Check required parameters
        for required_param in engine_spec.get("required_parameters", []):
            if required_param not in parameters:
                results.append(
                    ValidationResult(
                        is_valid=False,
                        severity=ValidationSeverity.ERROR,
                        validation_type=ValidationType.ENGINE_SPECIFIC,
                        parameter_name=required_param,
                        current_value=None,
                        error_message=f"Required parameter '{required_param}' missing for {engine} engine",
                        suggestion=f"Add required parameter '{required_param}'",
                    )
                )

        # Check parameter ranges
        for param_name, param_value in parameters.items():
            if param_name in engine_spec.get("parameter_ranges", {}):
                min_val, max_val = engine_spec["parameter_ranges"][param_name]
                try:
                    numeric_value = float(param_value)
                    if not min_val <= numeric_value <= max_val:
                        corrected_value = max(min_val, min(max_val, numeric_value))
                        results.append(
                            ValidationResult(
                                is_valid=False,
                                severity=ValidationSeverity.WARNING,
                                validation_type=ValidationType.ENGINE_SPECIFIC,
                                parameter_name=param_name,
                                current_value=param_value,
                                expected_range=(min_val, max_val),
                                error_message=f"Parameter '{param_name}' outside {engine} engine range [{min_val}, {max_val}]",
                                suggestion=f"Use value between {min_val} and {max_val}",
                                corrected_value=corrected_value,
                            )
                        )
                except (ValueError, TypeError):
                    results.append(
                        ValidationResult(
                            is_valid=False,
                            severity=ValidationSeverity.ERROR,
                            validation_type=ValidationType.ENGINE_SPECIFIC,
                            parameter_name=param_name,
                            current_value=param_value,
                            error_message=f"Parameter '{param_name}' must be numeric for {engine} engine",
                            suggestion=f"Use numeric value between {min_val} and {max_val}",
                            corrected_value=1.0,
                        )
                    )

        return results


class VoiceParameterValidationService:
    """
    Comprehensive voice parameter validation service.

    Implements Facade Pattern providing unified interface for all
    validation operations with automatic correction and reporting.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize validation service."""
        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        self.individual_validators = self._initialize_individual_validators()
        self.combination_validator = CombinationValidator(logger=self.logger)
        self.engine_validator = EngineCompatibilityValidator(logger=self.logger)

        self.logger.info("Voice Parameter Validation Service initialized")

    def _initialize_individual_validators(self) -> Dict[str, ParameterValidator]:
        """Initialize individual parameter validators."""
        validators = {}

        # Numeric parameter validators
        validators["pitch"] = NumericRangeValidator(
            "pitch", 0.5, 2.0, optimal_range=(0.8, 1.5), logger=self.logger
        )
        validators["speed"] = NumericRangeValidator(
            "speed", 0.25, 4.0, optimal_range=(0.7, 1.3), logger=self.logger
        )
        validators["volume"] = NumericRangeValidator(
            "volume", 0.1, 1.0, optimal_range=(0.6, 0.9), logger=self.logger
        )
        validators["temperature"] = NumericRangeValidator(
            "temperature", 0.1, 1.0, optimal_range=(0.5, 0.8), logger=self.logger
        )

        # Enum parameter validators (with fallback for testing)
        if Gender and AgeGroup and VoiceStyle:
            validators["gender"] = EnumValidator(
                "gender",
                {Gender.MALE, Gender.FEMALE, Gender.NEUTRAL},
                fuzzy_mappings={
                    "m": Gender.MALE,
                    "f": Gender.FEMALE,
                    "boy": Gender.MALE,
                    "girl": Gender.FEMALE,
                    "man": Gender.MALE,
                    "woman": Gender.FEMALE,
                    "child": Gender.NEUTRAL,  # Map child to neutral
                },
                logger=self.logger,
            )
            validators["age_group"] = EnumValidator(
                "age_group",
                {AgeGroup.CHILD, AgeGroup.YOUNG, AgeGroup.ADULT, AgeGroup.ELDERLY},
                fuzzy_mappings={
                    "kid": AgeGroup.CHILD,
                    "teen": AgeGroup.YOUNG,
                    "teenager": AgeGroup.YOUNG,
                    "old": AgeGroup.ELDERLY,
                    "senior": AgeGroup.ELDERLY,
                },
                logger=self.logger,
            )
            validators["style"] = EnumValidator(
                "style",
                {
                    VoiceStyle.NARRATOR,
                    VoiceStyle.STORYTELLER,
                    VoiceStyle.PROFESSIONAL,
                    VoiceStyle.CONVERSATIONAL,
                    VoiceStyle.CASUAL,
                },
                fuzzy_mappings={
                    "story": VoiceStyle.STORYTELLER,
                    "business": VoiceStyle.PROFESSIONAL,
                    "casual": VoiceStyle.CONVERSATIONAL,
                    "informal": VoiceStyle.CASUAL,
                },
                logger=self.logger,
            )

        return validators

    def validate_parameters(  # pylint: disable=too-many-locals
        self,
        parameters: Dict[str, Any],
        engine: Optional[str] = None,
        auto_correct: bool = False,
    ) -> ValidationReport:
        """
        Comprehensive parameter validation.

        Args:
            parameters: Voice parameters to validate
            engine: Target TTS engine for compatibility checking
            auto_correct: Whether to automatically apply corrections

        Returns:
            ValidationReport: Comprehensive validation results
        """
        all_results = []

        # Individual parameter validation
        for param_name, param_value in parameters.items():
            if param_name in self.individual_validators:
                validator = self.individual_validators[param_name]
                result = validator.validate(param_value, context=parameters)
                all_results.append(result)

        # Combination validation
        combination_results = self.combination_validator.validate_combinations(
            parameters
        )
        all_results.extend(combination_results)

        # Engine compatibility validation
        if engine:
            engine_results = self.engine_validator.validate_engine_compatibility(
                parameters, engine
            )
            all_results.extend(engine_results)

        # Determine overall validity
        has_errors = any(
            result.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]
            for result in all_results
        )
        is_valid = not has_errors

        # Create validation report
        report = ValidationReport(is_valid=is_valid, results=all_results)

        # Auto-correct if requested and possible
        if auto_correct and report.corrected_parameters:
            corrected_params = parameters.copy()
            corrected_params.update(report.corrected_parameters)

            # Re-validate corrected parameters
            corrected_report = self.validate_parameters(
                corrected_params, engine, auto_correct=False
            )
            if corrected_report.is_valid or len(corrected_report.get_errors()) < len(
                report.get_errors()
            ):
                report.corrected_parameters = corrected_params
                self.logger.info(
                    "Applied %d parameter corrections", len(report.corrected_parameters)
                )

        self.logger.info(
            "Validation completed: %s (errors: %d, warnings: %d)",
            "PASSED" if is_valid else "FAILED",
            report.error_count,
            report.warning_count,
        )

        return report

    def validate_voice_parameters(
        self, voice_params: VoiceParameters
    ) -> ValidationReport:
        """Validate VoiceParameters object."""
        if not VoiceParameters:
            # Fallback for testing environment
            return ValidationReport(is_valid=True, results=[])

        # Extract parameters from VoiceParameters object
        parameters = {
            "gender": voice_params.gender,
            "age_group": voice_params.age_group,
            "style": voice_params.style,
            "pitch": voice_params.pitch,
            "speed": voice_params.speed,
            "volume": voice_params.volume,
            "emotion": voice_params.emotion,
        }

        return self.validate_parameters(parameters)

    def get_parameter_constraints(
        self, parameter_name: str
    ) -> Optional[Dict[str, Any]]:
        """Get constraints for specific parameter."""
        if parameter_name not in self.individual_validators:
            return None

        validator = self.individual_validators[parameter_name]
        valid_range = validator.get_valid_range()

        return {
            "parameter_name": parameter_name,
            "valid_range": valid_range,
            "validator_type": type(validator).__name__,
        }

    def suggest_parameter_correction(
        self, parameter_name: str, invalid_value: Any, context: Dict[str, Any] = None
    ) -> Optional[Any]:
        """Suggest correction for specific parameter."""
        if parameter_name not in self.individual_validators:
            return None

        validator = self.individual_validators[parameter_name]
        return validator.suggest_correction(invalid_value, context)

    def get_engine_specifications(self, engine: str) -> Optional[Dict[str, Any]]:
        """Get specifications for specific TTS engine."""
        return self.engine_validator.engine_specs.get(engine)

    def validate_parameter_combination(
        self, parameters: Dict[str, Any]
    ) -> List[ValidationResult]:
        """Validate only parameter combinations."""
        return self.combination_validator.validate_combinations(parameters)

    def get_validation_summary(self, report: ValidationReport) -> str:
        """Get human-readable validation summary."""
        if report.is_valid:
            return f"✅ Validation passed with {report.warning_count} warnings and {report.info_count} info messages"

        error_msg = f"❌ Validation failed with {report.error_count} errors"
        if report.warning_count > 0:
            error_msg += f" and {report.warning_count} warnings"

        if report.suggestions:
            error_msg += f"\nSuggestions: {'; '.join(report.suggestions[:3])}"

        return error_msg
