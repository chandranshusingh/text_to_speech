#!/usr/bin/env python3
"""
🧰 Common Utilities - Shared Functions and Classes
"""

import logging
from typing import Dict, List, Optional, Any, Callable

# Optional dependencies removed - not used in this module

def setup_logger(name: str, component: str) -> logging.Logger:
    """
    Set up a logger with a standard format.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        f"%(asctime)s - %(name)s - [%(levelname)s] - [{component}] - %(message)s"
    )
    handler.setFormatter(formatter)
    if not logger.handlers:
        logger.addHandler(handler)
    return logger

def calculate_transformation_quality(
    base_parameters: Dict[str, Any],
    transformed_parameters: Dict[str, Any],
    base_quality: float,
) -> float:
    """
    Calculate transformation quality score based on a base quality and parameter changes.
    """
    quality = base_quality

    # Penalize extreme parameter changes
    parameter_penalties = 0.0
    parameter_count = 0

    for param in ["pitch", "speed", "volume"]:
        if param in base_parameters and param in transformed_parameters:
            if base_parameters[param] is not None and transformed_parameters[param] is not None:
                ratio = transformed_parameters[param] / max(
                    base_parameters[param], 0.001
                )
                if ratio > 2.5 or ratio < 0.4:
                    parameter_penalties += 0.2
                parameter_count += 1

    if parameter_count > 0:
        quality -= parameter_penalties / parameter_count

    return max(0.0, min(1.0, quality))

def scale_parameter(value: float, intensity: float, neutral_value: float) -> float:
    """
    Scale parameter value based on intensity.

    Args:
        value: The original parameter value.
        intensity: The intensity of the scaling (0.0 to 1.0).
        neutral_value: The neutral value of the parameter.

    Returns:
        The scaled parameter value.
    """
    delta = value - neutral_value
    scaled_delta = delta * intensity
    return neutral_value + scaled_delta

def calculate_safe_ratio(target: float, source: float) -> float:
    """
    Calculate a safe transformation ratio.

    Args:
        target: The target value.
        source: The source value.

    Returns:
        The calculated safe ratio.
    """
    if source == 0:
        return target

    ratio = target / source

    # Limit extreme ratios for safety
    return max(0.5, min(2.0, ratio))

def calculate_compatibility_score(
    voice_parameters: Dict[str, Any], ideal_characteristics: Any
) -> float:
    """
    Calculate compatibility score between parameters and ideal characteristics.

    Args:
        voice_parameters: The voice parameters.
        ideal_characteristics: The ideal voice characteristics.

    Returns:
        The compatibility score.
    """
    scores = []

    # Pitch compatibility
    if "pitch" in voice_parameters:
        pitch_ratio = (
            voice_parameters["pitch"] / ideal_characteristics.fundamental_frequency
        )
        pitch_score = 1.0 - abs(1.0 - pitch_ratio) * 0.4
        scores.append(max(0.0, min(1.0, pitch_score)))

    # Speed compatibility
    if "speed" in voice_parameters:
        speed_ratio = voice_parameters["speed"] / ideal_characteristics.speech_rate
        speed_score = 1.0 - abs(1.0 - speed_ratio) * 0.3
        scores.append(max(0.0, min(1.0, speed_score)))

    # Volume compatibility
    if "volume" in voice_parameters:
        volume_ratio = (
            voice_parameters["volume"] / ideal_characteristics.vocal_effort
        )
        volume_score = 1.0 - abs(1.0 - volume_ratio) * 0.25
        scores.append(max(0.0, min(1.0, volume_score)))

    # Average compatibility score
    if scores:
        return sum(scores) / len(scores)

    return 0.5  # Neutral score if no comparable parameters

def get_presets(
    intensity: Any,
    provider: Any,
    preset_enum: Any,
) -> Dict[str, Any]:
    """
    Get predefined characteristic presets.

    Args:
        intensity: The intensity of the presets.
        provider: The characteristics provider.
        preset_enum: The preset enumeration.

    Returns:
        A dictionary of presets.
    """
    presets = {}
    for preset in preset_enum:
        request = provider.get_preset_request(preset, intensity)
        if request:
            characteristics = provider.get_characteristics(request)
            if characteristics:
                presets[preset.value] = characteristics
    return presets

def compare_transformations(
    base_parameters: Dict[str, Any],
    requests: List[Any],
    transform_voice_func: Callable,
) -> List[Dict[str, Any]]:
    """
    Compare multiple transformations and return the results.

    Args:
        base_parameters: The base voice parameters.
        requests: A list of transformation requests.
        transform_voice_func: The function to use for transformation.

    Returns:
        A list of transformation results.
    """
    results = []
    for request in requests:
        result = transform_voice_func(base_parameters, request)
        results.append(result.to_dict())
    return results

async def preview_transformation(
    preview_service: Any,
    base_parameters: Dict[str, Any],
    request: Any,
    transform_voice_func: Callable,
    preview_text: Optional[str] = None,
) -> Any:
    """
    Generate a preview of a transformed voice.

    Args:
        preview_service: The service to use for generating the preview.
        base_parameters: The base voice parameters.
        request: The transformation request.
        transform_voice_func: The function to use for transformation.
        preview_text: The text to use for the preview.

    Returns:
        The result of the preview generation.
    """
    if not preview_service:
        raise ValueError("Preview service not available")

    # Apply transformation
    transformation_result = transform_voice_func(base_parameters, request)

    if not transformation_result.success:
        raise ValueError(
            f"Transformation failed: {transformation_result.warnings}"
        )

    # Generate preview with transformed parameters
    preview_result = await preview_service.generate_preview(
        text=preview_text,
        voice_parameters=transformation_result.transformed_parameters,
        validate_parameters=False,  # Already validated
        auto_text=preview_text is None,
    )

    # Add transformation metadata
    preview_result.metadata.update(
        {
            "transformation_request": request.to_dict(),
            "transformation_quality": transformation_result.transformation_quality,
            "speaker_preservation": transformation_result.speaker_preservation,
        }
    )

    return preview_result

def analyze_compatibility(
    voice_parameters: Dict[str, Any],
    provider: Any,
    preset_enum: Any,
    compatibility_score_func: Callable,
) -> Dict[str, float]:
    """
    Analyze voice parameter compatibility with different characteristics.

    Args:
        voice_parameters: The voice parameters to analyze.
        provider: The characteristics provider.
        preset_enum: The preset enumeration.
        compatibility_score_func: The function to use for calculating compatibility.

    Returns:
        A dictionary of compatibility scores.
    """
    compatibility_scores = {}
    for preset in preset_enum:
        characteristics = provider.get_characteristics(preset)
        if characteristics:
            score = compatibility_score_func(voice_parameters, characteristics)
            compatibility_scores[preset.value] = score
    return compatibility_scores

def get_transformation_characteristics(
    request: Any,
    provider: Any,
    cache: Dict[str, Any],
    logger: Any,
) -> Any:
    """
    Get transformation characteristics, using cache if available.

    Args:
        request: The transformation request.
        provider: The characteristics provider.
        cache: The cache to use.
        logger: The logger to use.

    Returns:
        The transformation characteristics.
    """
    # Create cache key
    cache_key = provider.get_cache_key(request)

    # Check cache
    if cache_key in cache:
        return cache[cache_key]

    # Get characteristics
    characteristics = provider.get_characteristics(request)
    logger.debug(
        "Generated characteristics for request: %s", request
    )

    # Cache result
    cache[cache_key] = characteristics

    return characteristics

def apply_transformation(
    base_parameters: Dict[str, Any],
    characteristics: Any,
) -> Dict[str, Any]:
    """
    Apply transformation to voice parameters.

    Args:
        base_parameters: The base voice parameters.
        characteristics: The voice characteristics to apply.

    Returns:
        The transformed voice parameters.
    """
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
            transformed["formant_shift"] * characteristics.formant_shift
        )

    return transformed


def calculate_speaker_preservation(
    request: Any,
    characteristics: Any,
    intensity_map: Dict[Any, float],
    distance: int,
    final_factor_name: str,
) -> float:
    """Calculate speaker identity preservation score."""
    if not request.preserve_speaker_identity:
        return 0.5

    intensity_factor = intensity_map.get(request.intensity, 0.8)

    if distance > 1:
        intensity_factor *= 0.8

    final_factor = getattr(characteristics, final_factor_name, 1.0)
    return intensity_factor * final_factor


def generate_common_recommendations(
    request: Any,
    characteristics: Any,
    result: Any,
    quality_metric_name: str,
) -> List[str]:
    """Generate common recommendations for transformations."""
    recommendations = []
    quality_metric = getattr(result, quality_metric_name)

    if quality_metric < 0.7:
        recommendations.append(
            "Consider reducing transformation intensity for better quality"
        )

    if (
        hasattr(request, "preserve_speaker_identity")
        and request.preserve_speaker_identity
        and result.speaker_preservation < 0.5
    ):
        recommendations.append(
            "Use MINIMAL/SUBTLE or MODERATE intensity to better preserve speaker identity"
        )

    if characteristics.naturalness < 0.6:
        recommendations.append(
            "Low naturalness detected - consider reducing transformation intensity"
        )
    return recommendations
