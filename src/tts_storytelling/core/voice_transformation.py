"""
Voice Transformation Base Classes

This module defines the base classes for voice transformations,
including the transformation result and the voice transformation
controller.
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from src.tts_storytelling.utils.common import (
    preview_transformation,
    analyze_compatibility,
)


@dataclass
class TransformationResult(ABC):
    """Base class for transformation results."""

    request: Any
    success: bool = False
    transformed_parameters: Optional[Dict[str, Any]] = None
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    processing_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    speaker_preservation: float = 0.0  # 0-1 identity preservation

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "transformed_parameters": self.transformed_parameters,
            "speaker_preservation": self.speaker_preservation,
            "warnings": self.warnings,
            "recommendations": self.recommendations,
            "processing_time": self.processing_time,
            "metadata": self.metadata,
        }


class VoiceTransformationController(ABC):
    """Base class for voice transformation controllers."""

    def __init__(
        self,
        characteristics_provider,
        validation_service,
        preview_service,
        logger,
    ):
        self.characteristics_provider = characteristics_provider
        self.validation_service = validation_service
        self.preview_service = preview_service
        self.logger = logger
        self._transformation_cache: Dict[str, Any] = {}

    @abstractmethod
    def _create_result(self, request: Any) -> TransformationResult:
        """Create a transformation result object."""
        raise NotImplementedError

    @abstractmethod
    def _get_transformation_characteristics(self, request: Any) -> Any:
        """Get transformation characteristics."""
        raise NotImplementedError

    @abstractmethod
    def _apply_transformation(
        self,
        base_parameters: Dict[str, Any],
        characteristics: Any,
        request: Any,
    ) -> Dict[str, Any]:
        """Apply transformation to voice parameters."""
        raise NotImplementedError

    @abstractmethod
    def _calculate_quality_metrics(
        self,
        result: TransformationResult,
        base_parameters: Dict[str, Any],
        transformed_parameters: Dict[str, Any],
        characteristics: Any,
    ) -> TransformationResult:
        """Calculate quality metrics."""
        raise NotImplementedError

    @abstractmethod
    def _generate_recommendations(
        self, request: Any, characteristics: Any, result: TransformationResult
    ) -> List[str]:
        """Generate recommendations."""
        raise NotImplementedError

    @abstractmethod
    def _log_transformation_success(
        self, request: Any, result: TransformationResult
    ) -> None:
        """Log transformation success."""
        raise NotImplementedError

    @abstractmethod
    def _calculate_compatibility_score(
        self, voice_parameters: Dict[str, Any], ideal_characteristics: Any
    ) -> float:
        """Calculate compatibility score."""
        raise NotImplementedError

    async def preview_transformation(
        self,
        base_parameters: Dict[str, Any],
        request: Any,
        preview_text: Optional[str] = None,
    ):
        """Generate preview of transformed voice."""
        return await preview_transformation(
            self.preview_service,
            base_parameters,
            request,
            self.transform_voice,
            preview_text,
        )

    def analyze_compatibility(
        self, voice_parameters: Dict[str, Any], preset_enum: Any
    ) -> Dict[str, float]:
        """Analyze voice parameter compatibility with different characteristics."""
        return analyze_compatibility(
            voice_parameters,
            self.characteristics_provider,
            preset_enum,
            self._calculate_compatibility_score,
        )

    def transform_voice(
        self,
        base_parameters: Dict[str, Any],
        request: Any,
        validate_result: bool = True,
    ) -> TransformationResult:
        """
        Transform voice parameters based on characteristics.

        Args:
            base_parameters: Base voice parameters to transform
            request: Transformation request
            validate_result: Whether to validate the transformed parameters

        Returns:
            TransformationResult: Result of the transformation
        """
        import time  # pylint: disable=import-outside-toplevel

        start_time = time.time()
        result = self._create_result(request)

        try:
            # Validate transformation request
            is_valid, warnings = self.characteristics_provider.validate_transformation(
                request
            )
            result.warnings.extend(warnings)

            if not is_valid:
                result.success = False
                return result

            # Get transformation characteristics
            if request.custom_characteristics:
                transformation_chars = request.custom_characteristics
            else:
                transformation_chars = self._get_transformation_characteristics(
                    request
                )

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
            result = self._calculate_quality_metrics(
                result, base_parameters, transformed_params, transformation_chars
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

            self._log_transformation_success(request, result)

        except ValueError as error:
            self.logger.error(
                "Error in transformation: %s", error, exc_info=True
            )
            result.success = False
            result.warnings.append(f"Internal error: {error}")
            return result
        return result
