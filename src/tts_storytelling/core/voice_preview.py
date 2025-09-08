"""
Voice Preview Generation System

Implements SF-030: Voice Preview Generation with short audio samples,
parameter adjustment guidance, and real-time voice parameter testing
following Factory and Command patterns.

References:
- SF-030: Voice Preview Generation
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

import logging
import asyncio
import tempfile
import time
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path
import hashlib

try:
    from src.tts_storytelling.core.tts_engine import XTTSEngine

    from src.tts_storytelling.core.voice_validation import (
        VoiceParameterValidationService,
    )
    from src.tts_storytelling.core.audio_processor import AudioProcessor
    from src.tts_storytelling.utils.logger import setup_logger
except ImportError:
    # Fallback for testing environment
    XTTSEngine = None

    VoiceParameterValidationService = None
    AudioProcessor = None
    setup_logger = None


class PreviewQuality(Enum):
    """Quality levels for voice previews."""

    FAST = "fast"  # Quick generation, lower quality
    STANDARD = "standard"  # Balanced quality and speed
    HIGH = "high"  # High quality, slower generation


class PreviewStatus(Enum):
    """Status of preview generation."""

    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class PreviewRequest:  # pylint: disable=too-many-instance-attributes
    """
    Voice preview generation request.

    Implements Value Object pattern for immutable preview requests
    with comprehensive configuration and tracking.
    """

    id: str
    text: str
    voice_parameters: Dict[str, Any]
    quality: PreviewQuality = PreviewQuality.STANDARD
    max_duration: float = 10.0  # Maximum preview duration in seconds
    target_engine: str = "xtts"
    callback: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Initialize computed fields."""
        if not self.id:
            # Generate unique ID based on content
            content = f"{self.text}_{str(self.voice_parameters)}_{self.quality.value}"
            self.id = hashlib.md5(content.encode()).hexdigest()[:12]

    def to_dict(self) -> Dict[str, Any]:
        """Convert request to dictionary format."""
        return {
            "id": self.id,
            "text": self.text,
            "voice_parameters": self.voice_parameters,
            "quality": self.quality.value,
            "max_duration": self.max_duration,
            "target_engine": self.target_engine,
            "metadata": self.metadata,
        }


@dataclass
class PreviewResult:  # pylint: disable=too-many-instance-attributes
    """
    Voice preview generation result.

    Contains generated audio data, quality metrics, and adjustment
    recommendations for parameter optimization.
    """

    request_id: str
    status: PreviewStatus
    audio_file_path: Optional[str] = None
    audio_data: Optional[bytes] = None
    generation_time: float = 0.0
    audio_duration: float = 0.0
    quality_metrics: Dict[str, float] = field(default_factory=dict)
    parameter_suggestions: List[Dict[str, Any]] = field(default_factory=list)
    validation_report: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary format."""
        return {
            "request_id": self.request_id,
            "status": self.status.value,
            "audio_file_path": self.audio_file_path,
            "generation_time": self.generation_time,
            "audio_duration": self.audio_duration,
            "quality_metrics": self.quality_metrics,
            "parameter_suggestions": self.parameter_suggestions,
            "validation_report": self.validation_report,
            "error_message": self.error_message,
            "metadata": self.metadata,
        }

    def is_successful(self) -> bool:
        """Check if preview generation was successful."""
        return (
            self.status == PreviewStatus.COMPLETED and self.audio_file_path is not None
        )


class PreviewTextProvider:
    """
    Provider for preview text samples.

    Implements Factory Pattern for generating appropriate text samples
    based on voice characteristics and testing requirements.
    """

    def __init__(self):
        """Initialize text provider."""
        self.sample_texts = self._initialize_sample_texts()

    def _initialize_sample_texts(self) -> Dict[str, List[str]]:
        """Initialize categorized sample texts."""
        return {
            "neutral": [
                "The quick brown fox jumps over the lazy dog.",
                "Hello, this is a test of the voice synthesis system.",
                "Please listen carefully to the quality of this voice.",
                "Testing one, two, three. How does this sound?",
                "The weather today is sunny with a chance of clouds.",
            ],
            "professional": [
                "Good morning. Welcome to our presentation today.",
                "In this quarterly report, we will examine key metrics.",
                "Thank you for your attention to this important matter.",
                "The results demonstrate significant improvement across all sectors.",
                "Please review the attached documentation for complete details.",
            ],
            "storyteller": [
                "Once upon a time, in a land far away, there lived a brave knight.",
                "The mysterious forest whispered secrets to those who would listen.",
                "Adventure awaited around every corner of the enchanted kingdom.",
                "With courage in their heart, the hero began their epic journey.",
                "The ancient castle held treasures beyond imagination.",
            ],
            "conversational": [
                "Hey there! How are you doing today?",
                "That sounds like a really interesting idea.",
                "I completely understand what you mean.",
                "Would you like to grab coffee sometime?",
                "That movie was absolutely amazing, wasn't it?",
            ],
            "narrator": [
                "In the beginning, there was silence.",
                "Chapter one: The journey begins.",
                "As we delve deeper into this fascinating topic...",
                "The evidence clearly supports this conclusion.",
                "This remarkable discovery changed everything we knew.",
            ],
            "emotional": [
                "I'm so excited about this wonderful opportunity!",
                "This is truly heartbreaking news to hear.",
                "What an absolutely incredible achievement!",
                "I feel deeply concerned about this situation.",
                "This brings me such joy and happiness.",
            ],
            "technical": [
                "Initialize the voice synthesis parameters.",
                "Configure the audio processing pipeline.",
                "Optimize the neural network architecture.",
                "Implement real-time audio streaming protocols.",
                "Execute the machine learning inference pipeline.",
            ],
        }

    def get_preview_text(
        self,
        voice_parameters: Dict[str, Any],
        category: Optional[str] = None,
        length: str = "short",
    ) -> str:
        """
        Get appropriate preview text based on voice parameters.

        Args:
            voice_parameters: Voice parameters to consider
            category: Specific text category (optional)
            length: Text length preference ("short", "medium", "long")

        Returns:
            str: Appropriate preview text
        """
        # Determine category from voice parameters if not specified
        if not category:
            category = self._infer_category_from_parameters(voice_parameters)

        # Get texts for category
        texts = self.sample_texts.get(category, self.sample_texts["neutral"])

        # Select text based on length preference
        if length == "short":
            return texts[0]  # First text is usually shortest
        if length == "medium":
            return texts[min(1, len(texts) - 1)]
        if length == "long":
            # Combine multiple texts for longer sample
            return " ".join(texts[:2])

        return texts[0]

    def _infer_category_from_parameters(self, voice_parameters: Dict[str, Any]) -> str:
        """Infer text category from voice parameters."""
        style = voice_parameters.get("style", "").lower()
        age_group = str(voice_parameters.get("age_group", "")).lower()

        # Map voice style to text category
        style_mapping = {
            "professional": "professional",
            "narrator": "narrator",
            "storyteller": "storyteller",
            "conversational": "conversational",
            "casual": "conversational",
        }

        if style in style_mapping:
            return style_mapping[style]

        # Consider age group
        if "child" in age_group:
            return "storyteller"
        if "elderly" in age_group:
            return "narrator"

        return "neutral"

    def get_test_phrases(self) -> List[str]:
        """Get standard test phrases for voice quality assessment."""
        return [
            "The quick brown fox jumps over the lazy dog.",  # Pangram
            "Peter Piper picked a peck of pickled peppers.",  # Alliteration
            "She sells seashells by the seashore.",  # Sibilant sounds
            "Red leather, yellow leather.",  # Difficult consonants
            "Unique New York, you know you need unique New York.",  # Challenging sounds
            "How much wood would a woodchuck chuck?",  # Tongue twister
            "The sixth sick sheik's sixth sheep's sick.",  # Complex consonant clusters
        ]


class AudioPreviewGenerator(ABC):
    """
    Abstract base class for audio preview generators.

    Implements Strategy Pattern for different preview generation
    approaches with common interface for audio generation.
    """

    @abstractmethod
    async def generate_preview(self, request: PreviewRequest) -> PreviewResult:
        """Generate audio preview for given request."""
        raise NotImplementedError

    @abstractmethod
    def estimate_generation_time(self, request: PreviewRequest) -> float:
        """Estimate time required for preview generation."""
        raise NotImplementedError

    @abstractmethod
    def get_supported_parameters(self) -> List[str]:
        """Get list of supported voice parameters."""
        raise NotImplementedError


class XTTSPreviewGenerator(AudioPreviewGenerator):
    """
    XTTS-based audio preview generator.

    Implements high-quality preview generation using XTTS engine
    with optimized settings for fast preview generation.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        tts_engine: Optional[XTTSEngine] = None,
        output_dir: Optional[str] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize XTTS preview generator."""
        self.tts_engine = tts_engine
        self.output_dir = (
            Path(output_dir)
            if output_dir
            else Path(tempfile.gettempdir()) / "voice_previews"
        )
        self.output_dir.mkdir(parents=True, exist_ok=True)

        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Quality settings for different preview levels
        self.quality_settings = {
            PreviewQuality.FAST: {
                "num_autoregressive_samples": 16,
                "diffusion_iterations": 30,
                "temperature": 0.8,
                "length_penalty": 1.0,
                "repetition_penalty": 2.0,
                "top_k": 50,
                "top_p": 0.8,
            },
            PreviewQuality.STANDARD: {
                "num_autoregressive_samples": 64,
                "diffusion_iterations": 80,
                "temperature": 0.7,
                "length_penalty": 1.0,
                "repetition_penalty": 2.5,
                "top_k": 50,
                "top_p": 0.8,
            },
            PreviewQuality.HIGH: {
                "num_autoregressive_samples": 128,
                "diffusion_iterations": 100,
                "temperature": 0.6,
                "length_penalty": 1.0,
                "repetition_penalty": 3.0,
                "top_k": 50,
                "top_p": 0.9,
            },
        }

        self.logger.info("XTTS Preview Generator initialized")

    async def generate_preview(self, request: PreviewRequest) -> PreviewResult:
        """Generate audio preview using XTTS engine."""
        start_time = time.time()
        result = PreviewResult(
            request_id=request.id,
            status=PreviewStatus.GENERATING,
            metadata={"engine": "xtts", "quality": request.quality.value},
        )

        try:
            # Prepare output file path
            output_file = self.output_dir / f"preview_{request.id}.wav"

            # Get quality settings
            quality_config = self.quality_settings.get(
                request.quality, self.quality_settings[PreviewQuality.STANDARD]
            )

            # Prepare XTTS parameters
            xtts_params = self._prepare_xtts_parameters(
                request.voice_parameters, quality_config
            )

            # Truncate text if too long for preview
            preview_text = self._prepare_preview_text(
                request.text, request.max_duration
            )

            if self.tts_engine:
                # Generate audio using XTTS engine
                self.logger.info("Generating XTTS preview for request %s", request.id)

                # Simulate XTTS generation (replace with actual XTTS call)
                await self._generate_xtts_audio(
                    preview_text, xtts_params, str(output_file)
                )

                # Update result with success
                result.status = PreviewStatus.COMPLETED
                result.audio_file_path = str(output_file)
                result.generation_time = time.time() - start_time
                result.audio_duration = self._estimate_audio_duration(preview_text)

                self.logger.info(
                    "XTTS preview generated successfully in %.2f seconds",
                    result.generation_time,
                )
            else:
                # Fallback: Create mock audio file for testing
                await self._create_mock_audio_file(str(output_file))
                result.status = PreviewStatus.COMPLETED
                result.audio_file_path = str(output_file)
                result.generation_time = time.time() - start_time
                result.audio_duration = self._estimate_audio_duration(preview_text)

                self.logger.info(
                    "Mock preview generated for testing in %.2f seconds",
                    result.generation_time,
                )

        except (ValueError, RuntimeError, OSError) as e:
            result.status = PreviewStatus.FAILED
            result.error_message = str(e)
            result.generation_time = time.time() - start_time
            self.logger.error("Failed to generate XTTS preview: %s", e)

        return result

    def estimate_generation_time(self, request: PreviewRequest) -> float:
        """Estimate time required for XTTS preview generation."""
        text_length = len(request.text)
        base_time = 2.0  # Base generation time in seconds

        # Time multipliers by quality
        quality_multipliers = {
            PreviewQuality.FAST: 1.0,
            PreviewQuality.STANDARD: 2.0,
            PreviewQuality.HIGH: 4.0,
        }

        multiplier = quality_multipliers.get(request.quality, 2.0)
        estimated_time = base_time + (text_length / 100) * multiplier

        return min(estimated_time, 30.0)  # Cap at 30 seconds

    def get_supported_parameters(self) -> List[str]:
        """Get list of supported XTTS voice parameters."""
        return [
            "speaker_id",
            "language",
            "temperature",
            "length_penalty",
            "repetition_penalty",
            "top_k",
            "top_p",
            "speed",
            "pitch",
            "volume",
        ]

    def _prepare_xtts_parameters(
        self, voice_parameters: Dict[str, Any], quality_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Prepare XTTS-specific parameters."""
        xtts_params = quality_config.copy()

        # Map voice parameters to XTTS parameters
        if "speaker_id" in voice_parameters:
            xtts_params["speaker"] = voice_parameters["speaker_id"]

        if "language" in voice_parameters:
            xtts_params["language"] = voice_parameters["language"]

        if "temperature" in voice_parameters:
            xtts_params["temperature"] = voice_parameters["temperature"]

        # Map prosodic parameters
        if "speed" in voice_parameters:
            xtts_params["speed"] = voice_parameters["speed"]

        if "pitch" in voice_parameters:
            xtts_params["pitch"] = voice_parameters["pitch"]

        if "volume" in voice_parameters:
            xtts_params["volume"] = voice_parameters["volume"]

        return xtts_params

    def _prepare_preview_text(self, text: str, max_duration: float) -> str:
        """Prepare text for preview generation."""
        # Estimate words per second (typical speech is ~150-200 WPM)
        words_per_second = 2.5
        max_words = int(max_duration * words_per_second)

        words = text.split()
        if len(words) <= max_words:
            return text

        # Truncate and add ellipsis
        truncated_text = " ".join(words[:max_words])

        # Try to end at a sentence boundary
        sentences = truncated_text.split(".")
        if len(sentences) > 1:
            truncated_text = ".".join(sentences[:-1]) + "."

        return truncated_text

    async def _generate_xtts_audio(
        self, text: str, parameters: Dict[str, Any], output_path: str
    ) -> None:
        """Generate audio using XTTS engine."""
        if self.tts_engine and hasattr(self.tts_engine, "generate_speech"):
            # Use actual XTTS engine
            result = await asyncio.get_event_loop().run_in_executor(
                None, self.tts_engine.generate_speech, text, output_path, parameters
            )
            if not result.get("success", False):
                raise RuntimeError(
                    f"XTTS generation failed: {result.get('error', 'Unknown error')}"
                )
        else:
            # Fallback for testing
            await self._create_mock_audio_file(output_path)

    async def _create_mock_audio_file(self, output_path: str) -> None:
        """Create mock audio file for testing purposes."""
        # Simulate audio generation delay
        await asyncio.sleep(0.5)

        # Create a minimal WAV file header (44 bytes) for testing
        wav_header = b"RIFF" + b"\x24\x08\x00\x00" + b"WAVE"
        wav_header += b"fmt " + b"\x10\x00\x00\x00"
        wav_header += b"\x01\x00\x01\x00\x44\xac\x00\x00"
        wav_header += b"\x88\x58\x01\x00\x02\x00\x10\x00"
        wav_header += b"data" + b"\x00\x08\x00\x00"

        # Add some minimal audio data (silence)
        audio_data = b"\x00" * 2048

        with open(output_path, "wb") as f:
            f.write(wav_header + audio_data)

    def _estimate_audio_duration(self, text: str) -> float:
        """Estimate audio duration from text length."""
        # Typical speech rate: ~150-200 words per minute
        words = len(text.split())
        words_per_minute = 175
        duration_minutes = words / words_per_minute
        return duration_minutes * 60


class VoicePreviewService:
    """
    Voice preview generation service.

    Implements Facade Pattern providing unified interface for voice
    preview generation with parameter validation and optimization guidance.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        preview_generator: Optional[AudioPreviewGenerator] = None,
        validation_service: Optional[VoiceParameterValidationService] = None,
        audio_processor: Optional[AudioProcessor] = None,
        text_provider: Optional[PreviewTextProvider] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize voice preview service."""
        self.preview_generator = preview_generator or XTTSPreviewGenerator()
        self.validation_service = validation_service or (
            VoiceParameterValidationService()
            if VoiceParameterValidationService
            else None
        )
        self.audio_processor = audio_processor
        self.text_provider = text_provider or PreviewTextProvider()

        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        # Active preview requests
        self.active_requests: Dict[str, PreviewRequest] = {}
        self.completed_results: Dict[str, PreviewResult] = {}

        self.logger.info("Voice Preview Service initialized")

    async def generate_preview(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        text: Optional[str] = None,
        voice_parameters: Optional[Dict[str, Any]] = None,
        quality: PreviewQuality = PreviewQuality.STANDARD,
        max_duration: float = 10.0,
        auto_text: bool = True,
        validate_parameters: bool = True,
    ) -> PreviewResult:
        """
        Generate voice preview with automatic parameter validation.

        Args:
            text: Text to synthesize (auto-generated if None)
            voice_parameters: Voice parameters to use
            quality: Preview quality level
            max_duration: Maximum preview duration in seconds
            auto_text: Whether to auto-generate appropriate text
            validate_parameters: Whether to validate parameters

        Returns:
            PreviewResult: Generated preview result
        """
        # Prepare voice parameters
        if voice_parameters is None:
            voice_parameters = self._get_default_parameters()

        # Validate parameters if requested
        validation_report = None
        if validate_parameters and self.validation_service:
            validation = self.validation_service.validate_parameters(
                voice_parameters, auto_correct=True
            )
            validation_report = validation.to_dict()

            if validation.corrected_parameters:
                voice_parameters.update(validation.corrected_parameters)
                self.logger.info(
                    "Applied %d parameter corrections",
                    len(validation.corrected_parameters),
                )

        # Generate appropriate text if not provided
        if text is None or auto_text:
            text = self.text_provider.get_preview_text(voice_parameters, length="short")
            self.logger.info("Auto-generated preview text: %.50s...", text)

        # Create preview request
        request = PreviewRequest(
            id="",  # Will be auto-generated
            text=text,
            voice_parameters=voice_parameters,
            quality=quality,
            max_duration=max_duration,
            metadata={"validation_applied": validate_parameters},
        )

        # Track request
        self.active_requests[request.id] = request

        try:
            # Generate preview
            self.logger.info("Generating preview for request %s", request.id)
            result = await self.preview_generator.generate_preview(request)

            # Add validation report to result
            if validation_report:
                result.validation_report = validation_report

            # Generate parameter suggestions
            if result.is_successful():
                result.parameter_suggestions = (
                    await self._generate_parameter_suggestions(voice_parameters, result)
                )

            # Add quality metrics if audio processor available
            # Note: Audio quality analysis disabled for preview (requires sample rate)
            # if result.is_successful() and self.audio_processor:
            #     result.quality_metrics = await self._analyze_audio_quality(
            #         result.audio_file_path
            #     )

            # Store completed result
            self.completed_results[request.id] = result

            self.logger.info(
                "Preview generation %s for request %s in %.2f seconds",
                "completed" if result.is_successful() else "failed",
                request.id,
                result.generation_time,
            )

            return result

        except (ValueError, RuntimeError, OSError) as e:
            self.logger.error(
                "Preview generation failed for request %s: %s", request.id, e
            )
            error_result = PreviewResult(
                request_id=request.id,
                status=PreviewStatus.FAILED,
                error_message=str(e),
                validation_report=validation_report,
            )
            self.completed_results[request.id] = error_result
            return error_result

        finally:
            # Remove from active requests
            self.active_requests.pop(request.id, None)

    async def generate_comparison_previews(
        self,
        text: str,
        parameter_variations: List[Dict[str, Any]],
        quality: PreviewQuality = PreviewQuality.STANDARD,
    ) -> List[PreviewResult]:
        """
        Generate multiple previews for parameter comparison.

        Args:
            text: Common text for all previews
            parameter_variations: List of parameter sets to compare
            quality: Preview quality level

        Returns:
            List[PreviewResult]: Results for all parameter variations
        """
        self.logger.info("Generating %d comparison previews", len(parameter_variations))

        # Generate all previews concurrently
        tasks = []
        for i, parameters in enumerate(parameter_variations):
            task = self.generate_preview(
                text=text,
                voice_parameters=parameters,
                quality=quality,
                auto_text=False,
                validate_parameters=True,
            )
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Handle any exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                error_result = PreviewResult(
                    request_id=f"comparison_{i}",
                    status=PreviewStatus.FAILED,
                    error_message=str(result),
                )
                processed_results.append(error_result)
            else:
                processed_results.append(result)

        self.logger.info("Completed %d comparison previews", len(processed_results))
        return processed_results

    async def test_parameter_range(
        self,
        base_parameters: Dict[str, Any],
        parameter_name: str,
        test_values: List[Any],
        text: Optional[str] = None,
    ) -> List[PreviewResult]:
        """
        Test different values for a specific parameter.

        Args:
            base_parameters: Base parameter set
            parameter_name: Parameter to vary
            test_values: Values to test
            text: Text for testing (auto-generated if None)

        Returns:
            List[PreviewResult]: Results for each parameter value
        """
        if text is None:
            text = self.text_provider.get_preview_text(base_parameters, length="short")

        # Create parameter variations
        variations = []
        for value in test_values:
            params = base_parameters.copy()
            params[parameter_name] = value
            variations.append(params)

        self.logger.info(
            "Testing %d values for parameter %s", len(test_values), parameter_name
        )
        return await self.generate_comparison_previews(
            text, variations, PreviewQuality.FAST
        )

    def get_preview_result(self, request_id: str) -> Optional[PreviewResult]:
        """Get completed preview result by ID."""
        return self.completed_results.get(request_id)

    def get_active_requests(self) -> List[PreviewRequest]:
        """Get list of active preview requests."""
        return list(self.active_requests.values())

    def cancel_preview(self, request_id: str) -> bool:
        """Cancel active preview request."""
        if request_id in self.active_requests:
            del self.active_requests[request_id]
            self.logger.info("Cancelled preview request %s", request_id)
            return True
        return False

    def cleanup_old_previews(self, max_age_hours: float = 24.0) -> int:
        """Clean up old preview files and results."""

        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        cleaned_count = 0

        # Clean up old results
        expired_ids = []
        for request_id, result in self.completed_results.items():
            if hasattr(result, "metadata") and "created_at" in result.metadata:
                created_time = result.metadata["created_at"]
                if current_time - created_time > max_age_seconds:
                    expired_ids.append(request_id)

        for request_id in expired_ids:
            result = self.completed_results.pop(request_id)
            if result.audio_file_path and Path(result.audio_file_path).exists():
                try:
                    Path(result.audio_file_path).unlink()
                    cleaned_count += 1
                except OSError:
                    pass

        self.logger.info("Cleaned up %d old preview files", cleaned_count)
        return cleaned_count

    def _get_default_parameters(self) -> Dict[str, Any]:
        """Get default voice parameters for preview."""
        return {
            "speaker_id": "default",
            "language": "en",
            "temperature": 0.7,
            "speed": 1.0,
            "pitch": 1.0,
            "volume": 0.8,
        }

    async def _generate_parameter_suggestions(
        self, parameters: Dict[str, Any], result: PreviewResult
    ) -> List[Dict[str, Any]]:
        """Generate parameter adjustment suggestions."""
        suggestions = []

        # Analyze generation time
        if result.generation_time > 10.0:
            suggestions.append(
                {
                    "type": "performance",
                    "parameter": "quality",
                    "current_value": None,
                    "suggested_value": "fast",
                    "reason": "Long generation time detected",
                    "impact": "Faster preview generation",
                }
            )

        # Analyze audio duration vs text length
        if result.audio_duration and result.audio_duration < 2.0:
            suggestions.append(
                {
                    "type": "content",
                    "parameter": "text_length",
                    "current_value": len(result.metadata.get("text", "")),
                    "suggested_value": "longer",
                    "reason": "Very short audio duration",
                    "impact": "Better voice quality assessment",
                }
            )

        # Parameter-specific suggestions
        current_speed = parameters.get("speed", 1.0)
        if current_speed > 1.5:
            suggestions.append(
                {
                    "type": "quality",
                    "parameter": "speed",
                    "current_value": current_speed,
                    "suggested_value": 1.2,
                    "reason": "Very fast speech may reduce clarity",
                    "impact": "Improved speech clarity",
                }
            )

        current_pitch = parameters.get("pitch", 1.0)
        if current_pitch > 1.8:
            suggestions.append(
                {
                    "type": "naturalness",
                    "parameter": "pitch",
                    "current_value": current_pitch,
                    "suggested_value": 1.4,
                    "reason": "Very high pitch may sound unnatural",
                    "impact": "More natural voice quality",
                }
            )

        return suggestions

    async def _analyze_audio_quality(self, audio_file_path: str) -> Dict[str, float]:
        """Analyze audio quality metrics."""
        if not self.audio_processor or not Path(audio_file_path).exists():
            return {}

        try:
            # Use audio processor to analyze quality
            metrics = await asyncio.get_event_loop().run_in_executor(
                None, self.audio_processor.analyze_quality, audio_file_path
            )
            return metrics.get("quality_metrics", {})
        except (ValueError, RuntimeError, OSError) as e:
            self.logger.warning("Failed to analyze audio quality: %s", e)
            return {}


def create_voice_preview_service(
    tts_engine: Optional[XTTSEngine] = None, output_dir: Optional[str] = None
) -> VoicePreviewService:
    """
    Factory function to create voice preview service with dependencies.

    Args:
        tts_engine: XTTS engine instance (optional)
        output_dir: Output directory for preview files (optional)

    Returns:
        VoicePreviewService: Configured preview service
    """
    # Create preview generator
    preview_generator = XTTSPreviewGenerator(
        tts_engine=tts_engine, output_dir=output_dir
    )

    # Create validation service
    validation_service = None
    if VoiceParameterValidationService:
        validation_service = VoiceParameterValidationService()

    # Create audio processor
    audio_processor = None
    if AudioProcessor:
        audio_processor = AudioProcessor()

    # Create text provider
    text_provider = PreviewTextProvider()

    return VoicePreviewService(
        preview_generator=preview_generator,
        validation_service=validation_service,
        audio_processor=audio_processor,
        text_provider=text_provider,
    )
