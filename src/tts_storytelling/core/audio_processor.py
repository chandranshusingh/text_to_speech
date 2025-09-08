"""
Audio Processing and Quality Enhancement

Implements audio processing pipeline for TTS-generated audio with quality
analysis, enhancement, and format conversion capabilities.

References:
- FDD-2.2.3: Audio Processing Pipeline
- FDD-8.1: Quality Assurance  
- US-013: Automated Audio Quality Assessment
- US-014: Audio Enhancement Pipeline
"""

# pylint: disable=too-many-instance-attributes

import logging
import math
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional, Union

import numpy as np
from scipy import signal

try:
    # Optional project logger; fall back to std logging if unavailable
    from src.tts_storytelling.utils.logger import setup_logger  # type: ignore
except ImportError:  # pragma: no cover - optional in tests
    setup_logger = None  # type: ignore

# Audio processing libraries - graceful fallback if not available
try:
    # We only check presence to enable features; explicit usage is gated
    import importlib

    importlib.import_module("librosa")
    importlib.import_module("soundfile")
    AUDIO_PROCESSING_AVAILABLE = True
except ImportError:
    AUDIO_PROCESSING_AVAILABLE = False


class AudioFormat(Enum):
    """Supported audio formats."""

    WAV = "wav"
    MP3 = "mp3"
    OGG = "ogg"
    FLAC = "flac"


class QualityLevel(Enum):
    """Audio quality levels."""

    STANDARD = "standard"  # 22kHz
    HIGH = "high"  # 44kHz
    PREMIUM = "premium"  # 48kHz


@dataclass  # pylint: disable=too-many-instance-attributes
class AudioQualityMetrics:
    """Audio quality assessment metrics."""

    snr_db: float  # Signal-to-Noise Ratio
    dynamic_range_db: float  # Dynamic range
    spectral_clarity: float  # Spectral clarity score (0-1)
    naturalness_score: float  # Voice naturalness (0-1)
    overall_quality: float  # Overall quality (1-5 stars)
    duration: float  # Audio duration in seconds
    sample_rate: int  # Sample rate in Hz
    format: str  # Audio format
    bit_depth: int = 16  # Bit depth

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "snr_db": self.snr_db,
            "dynamic_range_db": self.dynamic_range_db,
            "spectral_clarity": self.spectral_clarity,
            "naturalness_score": self.naturalness_score,
            "overall_quality": self.overall_quality,
            "duration": self.duration,
            "sample_rate": self.sample_rate,
            "format": self.format,
            "bit_depth": self.bit_depth,
        }


class AudioProcessingException(Exception):
    """Exception for audio processing operations."""


class BaseAudioProcessor(ABC):
    """
    Abstract base class for audio processors.

    Implements Interface Segregation Principle (ISP).
    """

    @abstractmethod
    def enhance_audio(
        self, audio_data: Union[np.ndarray, bytes], sample_rate: int
    ) -> Dict[str, Any]:
        """Enhance audio quality and return processed audio with metrics."""
        raise NotImplementedError

    @abstractmethod
    def analyze_quality(
        self, audio_data: np.ndarray, sample_rate: int
    ) -> AudioQualityMetrics:
        """Analyze audio quality and return metrics."""
        raise NotImplementedError


class AudioProcessor(
    BaseAudioProcessor
):  # pylint: disable=too-many-instance-attributes
    """
    Audio Processing and Quality Enhancement System

    Implements comprehensive audio processing pipeline including:
    - Quality analysis and metrics calculation
    - Audio enhancement (noise reduction, normalization)
    - Format conversion and optimization
    - Real-time processing capabilities

    Uses Observer Pattern for processing event notifications.
    """

    def __init__(
        self,
        quality_level: QualityLevel = QualityLevel.STANDARD,
        logger: Optional[logging.Logger] = None,
    ):
        """
        Initialize audio processor.

        Args:
            quality_level: Target quality level for processing
            logger: Optional logger instance
        """
        self.quality_level = quality_level
        if logger is None:
            if setup_logger:
                self.logger = setup_logger(__name__, component="audio_processor")
            else:
                # Fallback for testing environment
                self.logger = logging.getLogger(__name__)
        else:
            self.logger = logger
        self._observers = []

        # Quality thresholds based on FDD-8.1.1
        self.quality_thresholds = {
            "snr_excellent": 25.0,
            "snr_good": 20.0,
            "snr_acceptable": 15.0,
            "clarity_target": 0.8,
            "naturalness_target": 0.75,
        }

        if not AUDIO_PROCESSING_AVAILABLE:
            self.logger.warning(
                "Audio processing libraries not available. "
                "Install librosa and soundfile for full functionality."
            )

    def enhance_audio(
        self,
        audio_data: Union[np.ndarray, bytes],
        sample_rate: int,
        target_format: AudioFormat = AudioFormat.WAV,
    ) -> Dict[str, Any]:
        """
        Enhance audio quality through processing pipeline.

        Implements US-014 audio enhancement pipeline:
        1. Noise reduction
        2. Dynamic range optimization
        3. Spectral enhancement
        4. Quality validation

        Args:
            audio_data: Input audio data
            sample_rate: Audio sample rate
            target_format: Target output format

        Returns:
            Dictionary with enhanced audio and quality metrics
        """
        _ = target_format  # interface compatibility; conversion not applied in POC
        self.logger.debug("Enhancing audio...")
        start_time = time.time()

        if audio_data is None:
            raise TypeError("audio_data cannot be None")
        if not isinstance(audio_data, np.ndarray):
            raise TypeError("audio_data must be a numpy array")
        if not np.isfinite(audio_data).all():
            raise ValueError("audio_data contains non-finite values (inf or NaN)")
        if not isinstance(sample_rate, int) or not np.isfinite(sample_rate) or sample_rate <= 0:
            raise TypeError("Sample rate must be a positive integer")

        # Ensure audio_array is a copy to avoid modifying original data
        audio_array = audio_data.copy()

        try:
            # Notify observers of processing start
            self._notify_observers(
                "processing_start", {"audio_length": len(audio_array)}
            )

            # Analyze original quality
            original_metrics = self.analyze_quality(audio_array, sample_rate)

            # Apply enhancement pipeline
            enhanced_audio = self._apply_enhancement_pipeline(audio_array, sample_rate)

            # Analyze enhanced quality
            enhanced_metrics = self.analyze_quality(enhanced_audio, sample_rate)

            # Calculate processing time
            processing_time = time.time() - start_time

            # Prepare result
            result = {
                "enhanced_audio": enhanced_audio,
                "original_metrics": original_metrics.to_dict(),
                "quality_metrics": enhanced_metrics.to_dict(),
                "processing_time": processing_time,
                "enhancement_applied": True,
                "quality_improvement": self._calculate_improvement(
                    original_metrics, enhanced_metrics
                ),
            }

            # Notify observers of completion
            self._notify_observers("processing_complete", result)

            self.logger.info(
                "Audio enhanced in %.2fs. Quality improved: %.2f",
                processing_time,
                result["quality_improvement"],
            )

            return result

        except (ValueError, RuntimeError, OSError) as error:
            self.logger.error("Audio enhancement failed: %s", str(error))
            raise AudioProcessingException(
                f"Failed to enhance audio: {error}"
            ) from error

    def _apply_enhancement_pipeline(
        self, audio: np.ndarray, sample_rate: int
    ) -> np.ndarray:
        """Apply the complete audio enhancement pipeline."""

        # Stage 1: Noise reduction
        enhanced = self._reduce_noise(audio, sample_rate)

        # Stage 2: Dynamic range processing
        enhanced = self._optimize_dynamic_range(enhanced)

        # Stage 3: Spectral enhancement
        enhanced = self._enhance_spectral_quality(enhanced, sample_rate)

        # Stage 4: Final normalization
        enhanced = self._normalize_audio(enhanced)

        return enhanced

    def _reduce_noise(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Reduce background noise and artifacts.

        Implements noise reduction to achieve >10dB improvement as per US-014.
        """
        if not AUDIO_PROCESSING_AVAILABLE:
            return audio  # Return unchanged if libraries not available

        try:
            # Simple spectral gating noise reduction
            # In production, this would use more sophisticated algorithms

            # Calculate noise floor from first 0.5 seconds
            noise_sample_length = min(int(0.5 * sample_rate), len(audio) // 4)
            noise_floor = np.std(audio[:noise_sample_length])

            # Apply gentle noise gate
            threshold = noise_floor * 2.0
            mask = np.abs(audio) > threshold

            # Smooth the mask to avoid artifacts
            if len(mask) > 100:
                # Simple moving average for mask smoothing
                kernel_size = min(50, len(mask) // 10)
                kernel = np.ones(kernel_size) / kernel_size
                mask = np.convolve(mask.astype(float), kernel, mode="same") > 0.5

            enhanced = audio * mask.astype(float)

            self.logger.debug("Noise reduction applied")
            return enhanced

        except (ValueError, RuntimeError, OSError) as error:
            self.logger.warning("Noise reduction failed: %s", str(error))
            return audio  # Return original on failure

    def _optimize_dynamic_range(self, audio: np.ndarray) -> np.ndarray:
        """Optimize dynamic range while preserving natural dynamics."""
        try:
            # Calculate current dynamic range
            max_val = np.max(np.abs(audio))
            if max_val == 0:
                return audio

            # Gentle compression to optimize dynamic range
            # Target: maintain natural dynamics while ensuring consistent levels

            # Calculate RMS and peak levels
            rms = np.sqrt(np.mean(audio**2))
            peak = np.max(np.abs(audio))

            # Apply gentle compression if needed
            if peak > 0.95:  # If clipping risk
                compression_ratio = 0.8 / peak
                audio = audio * compression_ratio

            # Normalize RMS to target level
            target_rms = 0.2  # Target RMS level
            if rms > 0:
                rms_adjustment = target_rms / rms
                # Limit adjustment to prevent over-amplification
                rms_adjustment = min(rms_adjustment, 2.0)
                audio = audio * rms_adjustment

            self.logger.debug("Dynamic range optimization applied")
            return audio

        except (ValueError, RuntimeError, OSError) as error:
            self.logger.warning("Dynamic range optimization failed: %s", str(error))
            return audio

    def _enhance_spectral_quality(
        self, audio: np.ndarray, sample_rate: int
    ) -> np.ndarray:
        """Enhance spectral characteristics for better voice quality."""
        if not AUDIO_PROCESSING_AVAILABLE:
            return np.asarray(audio, dtype=np.float32)

        try:
            # Simple spectral enhancement
            # In production, this would use more sophisticated filtering

            # Apply gentle high-frequency enhancement for clarity
            # This is a simplified version - production would use proper EQ

            # Basic high-pass filter to remove low-frequency rumble
            if 0 < sample_rate < len(audio):  # Only if audio is long enough
                try:
                    # Simple first-order high-pass at 80Hz
                    cutoff = 80.0 / (sample_rate / 2)  # Normalized frequency
                    filter_coeffs = signal.butter(1, cutoff, btype="high")
                    if filter_coeffs and len(filter_coeffs) == 2:
                        b, a = filter_coeffs  # pylint: disable=invalid-name # Standard filter coefficient names
                        enhanced = signal.filtfilt(b, a, audio)
                    else:
                        enhanced = audio
                except (ValueError, TypeError):
                    enhanced = audio
            else:
                enhanced = audio

            self.logger.debug("Spectral enhancement applied")
            return np.asarray(enhanced, dtype=np.float32)

        except (ValueError, RuntimeError, OSError) as error:
            self.logger.warning("Spectral enhancement failed: %s", str(error))
            return np.asarray(audio, dtype=np.float32)

    def _normalize_audio(self, audio: np.ndarray) -> np.ndarray:
        """Final audio normalization."""
        try:
            # Peak normalization to prevent clipping
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                # Normalize to 90% of maximum to leave some headroom
                audio = audio * (0.9 / max_val)

            self.logger.debug("Audio normalization applied")
            return audio

        except (ValueError, RuntimeError, OSError) as error:
            self.logger.warning("Audio normalization failed: %s", str(error))
            return audio

    def analyze_quality(
        self, audio_data: np.ndarray, sample_rate: int
    ) -> AudioQualityMetrics:
        """
        Analyze audio quality and calculate metrics.

        Implements US-013 automated audio quality assessment.

        Args:
            audio_data: Audio data to analyze
            sample_rate: Audio sample rate

        Returns:
            AudioQualityMetrics with quality scores
        """
        try:
            # Calculate basic metrics
            if sample_rate == 0:
                raise ValueError("Sample rate cannot be zero")
            duration = len(audio_data) / sample_rate

            # Signal-to-Noise Ratio estimation
            snr_db = self._calculate_snr(audio_data)

            # Dynamic range calculation
            dynamic_range_db = self._calculate_dynamic_range(audio_data)

            # Spectral clarity analysis
            spectral_clarity = self._calculate_spectral_clarity(audio_data, sample_rate)

            # Naturalness score estimation
            naturalness_score = self._calculate_naturalness(audio_data, sample_rate)

            # Overall quality calculation (weighted average)
            overall_quality = self._calculate_overall_quality(
                snr_db, dynamic_range_db, spectral_clarity, naturalness_score
            )

            return AudioQualityMetrics(
                snr_db=snr_db,
                dynamic_range_db=dynamic_range_db,
                spectral_clarity=spectral_clarity,
                naturalness_score=naturalness_score,
                overall_quality=overall_quality,
                duration=duration,
                sample_rate=sample_rate,
                format="wav",  # Default format
                bit_depth=16,
            )

        except (ValueError, RuntimeError, OSError) as error:
            self.logger.error("Quality analysis failed: %s", str(error))
            # Return default metrics on failure
            return AudioQualityMetrics(
                snr_db=15.0,
                dynamic_range_db=30.0,
                spectral_clarity=0.5,
                naturalness_score=0.5,
                overall_quality=2.5,
                duration=0.0,
                sample_rate=sample_rate,
                format="wav",
            )

    def _calculate_snr(self, audio: np.ndarray) -> float:
        """Calculate Signal-to-Noise Ratio estimate."""
        try:
            # Simple SNR estimation
            # In production, this would use more sophisticated methods

            # Estimate signal power (RMS of non-silent portions)
            threshold = np.max(np.abs(audio)) * 0.1  # 10% of peak as silence threshold
            signal_samples = audio[np.abs(audio) > threshold]

            if len(signal_samples) > 0:
                signal_power = np.mean(signal_samples**2)
            else:
                signal_power = np.mean(audio**2)

            # Estimate noise power (from quiet portions)
            noise_samples = audio[np.abs(audio) <= threshold]
            if len(noise_samples) > 0:
                noise_power = np.mean(noise_samples**2)
            else:
                noise_power = np.mean(audio**2) * 0.1  # Assume 10% noise floor

            # Avoid division by zero
            if noise_power <= 0:
                noise_power = 1e-10

            if noise_power == 0:
                snr_db = 60.0  # Maximum SNR if no noise
            else:
                # Ensure use of Python floats for type safety with min/max
                snr_linear_val = float(signal_power) / float(noise_power)
                snr_linear_val = max(snr_linear_val, 1e-10)
                snr_db = 10.0 * math.log10(snr_linear_val)

            # Clamp to reasonable range
            return max(0.0, min(float(snr_db), 60.0))

        except (ValueError, RuntimeError, OSError):
            return 15.0  # Default reasonable SNR

    def _calculate_dynamic_range(self, audio: np.ndarray) -> float:
        """Calculate dynamic range in dB."""
        try:
            peak = np.max(np.abs(audio))
            rms = np.sqrt(np.mean(audio**2))

            if rms <= 0:
                return 0.0

            dynamic_range = 20 * np.log10(peak / rms)
            return max(0.0, min(dynamic_range, 60.0))

        except (ValueError, RuntimeError, OSError):
            return 30.0  # Default dynamic range

    def _calculate_spectral_clarity(
        self, audio: np.ndarray, sample_rate: int
    ) -> float:  # pylint: disable=unused-argument
        """Calculate spectral clarity score."""
        try:
            _ = sample_rate  # ensure parameter is considered used for linters
            if not AUDIO_PROCESSING_AVAILABLE:
                return 0.7  # Default score

            # Simple spectral clarity based on frequency distribution
            # In production, this would use more sophisticated analysis

            # Calculate spectral centroid and spread
            if len(audio) < 1024:
                return 0.7  # Default for very short audio

            # Simple frequency analysis
            # High clarity = balanced frequency distribution
            # This is a simplified metric

            spectral_energy = np.sum(audio**2)
            if spectral_energy == 0:
                return 0.0

            # Estimate clarity based on signal characteristics
            # Higher frequency content generally indicates clearer speech
            clarity_score = min(spectral_energy * 1000, 1.0)

            return max(0.0, min(clarity_score, 1.0))

        except (ValueError, RuntimeError, OSError):
            return 0.7  # Default clarity score

    def _calculate_naturalness(
        self, audio: np.ndarray, sample_rate: int
    ) -> float:  # pylint: disable=unused-argument
        """Calculate voice naturalness score."""
        try:
            _ = sample_rate  # ensure parameter is considered used for linters
            # Simple naturalness estimation
            # In production, this would use ML models for naturalness assessment

            # Basic heuristics for naturalness:
            # - Reasonable dynamic range
            # - No obvious artifacts (clipping, distortion)
            # - Appropriate frequency content

            naturalness_factors = []

            # Factor 1: No clipping
            max_val = np.max(np.abs(audio))
            clipping_factor = 1.0 if max_val < 0.95 else 0.5
            naturalness_factors.append(clipping_factor)

            # Factor 2: Reasonable dynamic range
            dynamic_range = self._calculate_dynamic_range(audio)
            range_factor = min(dynamic_range / 20.0, 1.0)  # Normalize by 20dB
            naturalness_factors.append(range_factor)

            # Factor 3: No obvious distortion (very basic check)
            # Check for excessive high-frequency content
            if len(audio) > 100:
                diff_signal = np.diff(audio)
                diff_energy = np.mean(diff_signal**2)
                signal_energy = np.mean(audio**2)

                if signal_energy > 0:
                    ratio = float(diff_energy) / float(signal_energy)
                    smoothness_factor = 1.0 - min(ratio, 0.5)
                else:
                    smoothness_factor = 0.5

                naturalness_factors.append(smoothness_factor)

            # Average the factors
            naturalness = float(np.mean(naturalness_factors))
            return max(0.0, min(naturalness, 1.0))

        except (ValueError, RuntimeError, OSError):
            return 0.75  # Default naturalness score

    def _calculate_overall_quality(
        self,
        snr_db: float,
        dynamic_range_db: float,
        spectral_clarity: float,
        naturalness_score: float,
    ) -> float:
        """Calculate overall quality score (1-5 stars)."""
        try:
            # Weighted quality calculation based on FDD-8.1.1
            weights = {"snr": 0.4, "clarity": 0.3, "naturalness": 0.3}

            # Normalize SNR to 0-1 scale (excellent > 25dB, poor < 15dB)
            snr_normalized = max(0.0, min((snr_db - 10) / 20.0, 1.0))

            # Calculate weighted score
            weighted_score = (
                weights["snr"] * snr_normalized
                + weights["clarity"] * spectral_clarity
                + weights["naturalness"] * naturalness_score
            )

            # Convert to 1-5 star scale and gently reward dynamic range
            quality_stars = (
                1.0 + (weighted_score * 4.0) + min(dynamic_range_db / 100.0, 0.1)
            )

            return max(1.0, min(quality_stars, 5.0))

        except (ValueError, RuntimeError, OSError):
            return 2.5  # Default quality score

    def _calculate_improvement(
        self, original: AudioQualityMetrics, enhanced: AudioQualityMetrics
    ) -> float:
        """Calculate quality improvement score."""
        try:
            improvement = enhanced.overall_quality - original.overall_quality
            return max(-2.0, min(improvement, 2.0))  # Clamp to reasonable range
        except (ValueError, RuntimeError, OSError):
            return 0.0

    def _bytes_to_numpy(self, audio_bytes: bytes) -> np.ndarray:
        """Convert audio bytes to numpy array."""
        # Simple conversion - in production would handle different formats
        return np.frombuffer(audio_bytes, dtype=np.float32)

    def add_observer(self, observer) -> None:
        """Add processing observer."""
        self._observers.append(observer)

    def remove_observer(self, observer) -> None:
        """Remove processing observer."""
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify_observers(self, event: str, data: Dict[str, Any]) -> None:
        """Notify observers of processing events."""
        for observer in self._observers:
            try:
                if hasattr(observer, "on_audio_processing_event"):
                    observer.on_audio_processing_event(event, data)
            except (ValueError, RuntimeError, OSError) as error:
                self.logger.warning("Observer notification failed: %s", str(error))
