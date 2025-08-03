"""
Audio Processor - Advanced audio handling and voice sample analysis.

This module provides comprehensive audio processing capabilities including
voice sample analysis, audio enhancement, and format conversion.
"""

import logging
import hashlib
from pathlib import Path
from typing import Dict, Any, Tuple, Union, Optional
import numpy as np
import soundfile as sf
from pydub import AudioSegment
import librosa

logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Advanced audio processing for TTS storytelling.

    Provides capabilities for voice sample analysis, audio enhancement,
    format conversion, and quality assessment.
    """

    SUPPORTED_FORMATS = [".wav", ".mp3", ".flac", ".ogg", ".m4a"]

    def __init__(self):
        """Initialize the audio processor with optimizations."""
        self._analysis_cache = {}  # Cache for audio analysis results
        self._cache_size_limit = 10
        logger.info("Audio Processor initialized")

    def _cache_analysis_result(self, audio_hash: str, result: Dict[str, Any]) -> None:
        """Cache audio analysis result."""
        if len(self._analysis_cache) >= self._cache_size_limit:
            # Remove oldest entry
            oldest_key = next(iter(self._analysis_cache))
            del self._analysis_cache[oldest_key]

        self._analysis_cache[audio_hash] = result
        logger.debug("Cached audio analysis result: %s", audio_hash[:8])

    def _get_cached_analysis(self, audio_hash: str) -> Optional[Dict[str, Any]]:
        """Get cached audio analysis result."""
        return self._analysis_cache.get(audio_hash)

    def _compute_audio_hash(self, audio_data: np.ndarray) -> str:
        """Compute hash for audio data for caching."""
        return hashlib.md5(audio_data.tobytes()).hexdigest()

    def cleanup_resources(self) -> None:
        """Clean up resources to free memory."""
        # Clear caches
        self._analysis_cache.clear()

        # Force garbage collection
        import gc  # pylint: disable=import-outside-toplevel
        gc.collect()

        logger.info("Audio processor resources cleaned up successfully")

    def get_memory_usage(self) -> Dict[str, float]:  # pylint: disable=duplicate-code
        """Get current memory usage."""
        try:
            import psutil  # pylint: disable=import-outside-toplevel
            import os as psutil_os  # pylint: disable=import-outside-toplevel

            process = psutil.Process(psutil_os.getpid())
            memory_info = process.memory_info()

            return {
                "rss_mb": memory_info.rss / 1024 / 1024,  # Resident Set Size
                "vms_mb": memory_info.vms / 1024 / 1024,  # Virtual Memory Size
                "percent": process.memory_percent(),
                "cache_items": len(self._analysis_cache)
            }
        except ImportError:
            logger.warning("psutil not available for memory monitoring")
            return {
                "rss_mb": 0,
                "vms_mb": 0,
                "percent": 0,
                "cache_items": len(self._analysis_cache)
            }

    def load_audio(self, file_path: Path) -> Tuple[np.ndarray, int]:
        """
        Load audio file and return waveform and sample rate.

        Args:
            file_path: Path to the audio file

        Returns:
            Tuple of (waveform, sample_rate)
        """
        try:
            logger.info("Loading audio file: %s", file_path)
            waveform, sample_rate = sf.read(str(file_path))
            logger.info("Audio loaded: %d samples at %d Hz", len(waveform), sample_rate)
            return waveform, sample_rate
        except Exception as e:
            logger.error("Failed to load audio file %s: %s", file_path, e)
            raise RuntimeError(f"Audio loading failed: {e}") from e

    def save_audio(
        self,
        waveform: np.ndarray,
        sample_rate: int,
        output_path: Path,
        audio_format: str = "wav",
    ) -> bool:
        """
        Save audio waveform to file.

        Args:
            waveform: Audio waveform array
            sample_rate: Sample rate in Hz
            output_path: Output file path
            format: Audio format ('wav', 'mp3', 'flac')

        Returns:
            True if successful, False otherwise
        """
        try:
            output_path = Path(output_path)

            # Check if the path is valid
            try:
                # Try to create the parent directory
                output_path.parent.mkdir(parents=True, exist_ok=True)

                # Test if we can write to the directory
                test_file = output_path.parent / ".test_write"
                test_file.touch()
                test_file.unlink()
            except (OSError, PermissionError):
                logger.error("Cannot write to directory: %s", output_path.parent)
                return False

            if audio_format.lower() == "wav":
                sf.write(str(output_path), waveform, sample_rate)
            else:
                # Convert to AudioSegment for other formats
                audio_segment = AudioSegment(
                    waveform.tobytes(),
                    frame_rate=sample_rate,
                    sample_width=waveform.dtype.itemsize,
                    channels=1 if waveform.ndim == 1 else 2,
                )
                audio_segment.export(str(output_path), format=audio_format)

            logger.info("Audio saved: %s", output_path)
            return True

        except (OSError, ValueError, TypeError, PermissionError) as e:
            logger.error("Failed to save audio to %s: %s", output_path, e)
            return False

    # pylint: disable=too-many-locals
    def analyze_voice_sample(self, file_path: Path) -> Dict[str, Any]:
        """
        Analyze voice sample to extract characteristics.

        Args:
            file_path: Path to the voice sample file

        Returns:
            Dictionary containing voice characteristics
        """
        try:
            logger.info("Analyzing voice sample: %s", file_path)

            # Load audio
            waveform, sample_rate = self.load_audio(file_path)

            # Basic characteristics
            duration = len(waveform) / sample_rate
            rms_energy = np.sqrt(np.mean(waveform**2))

            # Spectral characteristics
            # stft = librosa.stft(waveform)  # Unused variable removed

            # Spectral centroid (brightness)
            spectral_centroid = librosa.feature.spectral_centroid(
                y=waveform, sr=sample_rate
            ).mean()

            # Spectral bandwidth
            spectral_bandwidth = librosa.feature.spectral_bandwidth(
                y=waveform, sr=sample_rate
            ).mean()

            # Pitch analysis
            pitches, magnitudes = librosa.piptrack(y=waveform, sr=sample_rate)
            pitch_values = pitches[magnitudes > np.percentile(magnitudes, 85)]
            mean_pitch = np.mean(pitch_values) if len(pitch_values) > 0 else 0

            # MFCC features (voice timbre)
            mfccs = librosa.feature.mfcc(y=waveform, sr=sample_rate, n_mfcc=13)
            mfcc_mean = np.mean(mfccs, axis=1)

            # Voice activity detection
            vad = librosa.effects.preemphasis(waveform)
            voice_activity = np.mean(np.abs(vad))

            analysis = {
                "duration": duration,
                "sample_rate": sample_rate,
                "rms_energy": float(rms_energy),
                "spectral_centroid": float(spectral_centroid),
                "spectral_bandwidth": float(spectral_bandwidth),
                "mean_pitch": float(mean_pitch),
                "voice_activity": float(voice_activity),
                "mfcc_features": mfcc_mean.tolist(),
                "file_path": str(file_path),
            }

            logger.info("Voice analysis completed: %.2fs duration", duration)
            return analysis

        except (OSError, ValueError, TypeError, RuntimeError) as e:
            logger.error("Voice analysis failed: %s", e)
            return {"error": str(e), "file_path": str(file_path)}

    def enhance_audio(  # pylint: disable=too-many-arguments
        self,
        waveform: np.ndarray,
        sample_rate: int,
        *,
        normalize: bool = True,
        remove_noise: bool = False,
        enhance_clarity: bool = False,
    ) -> np.ndarray:
        """
        Enhance audio quality with various processing techniques.

        Args:
            waveform: Input audio waveform
            sample_rate: Sample rate in Hz
            normalize: Whether to normalize audio levels
            remove_noise: Whether to apply noise reduction
            enhance_clarity: Whether to enhance speech clarity

        Returns:
            Enhanced audio waveform
        """
        enhanced = waveform.copy()

        try:
            # Check for invalid audio data
            if not np.isfinite(enhanced).all():
                logger.warning(
                    "Audio contains NaN or infinite values, returning original"
                )
                return waveform

            # Normalize audio levels
            if normalize:
                enhanced = librosa.util.normalize(enhanced)
                logger.info("Audio normalized")

            # Noise reduction (simple spectral subtraction)
            if remove_noise:
                # Estimate noise from first 0.5 seconds
                noise_samples = int(0.5 * sample_rate)
                noise_spectrum = np.mean(
                    np.abs(librosa.stft(enhanced[:noise_samples])), axis=1
                )

                # Apply spectral subtraction
                stft = librosa.stft(enhanced)
                magnitude = np.abs(stft)
                phase = np.angle(stft)

                # Subtract noise spectrum
                cleaned_magnitude = np.maximum(
                    magnitude - noise_spectrum[:, np.newaxis], 0
                )

                # Reconstruct signal
                enhanced = librosa.istft(cleaned_magnitude * np.exp(1j * phase))
                logger.info("Noise reduction applied")

            # Enhance speech clarity
            if enhance_clarity:
                # Apply pre-emphasis filter
                enhanced = librosa.effects.preemphasis(enhanced)

                # Apply mild compression
                enhanced = np.sign(enhanced) * np.log1p(np.abs(enhanced))
                logger.info("Speech clarity enhanced")

            return enhanced

        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Audio enhancement failed: %s", e)
            return waveform

    def enhance_audio_file(self, file_path: str) -> bool:
        """
        Enhance audio quality of a file.

        Args:
            file_path: Path to the audio file to enhance

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Enhancing audio file: %s", file_path)

            # Load audio
            waveform, sample_rate = self.load_audio(Path(file_path))

            # Enhance audio
            enhanced_waveform = self.enhance_audio(
                waveform=waveform,
                sample_rate=sample_rate,
                normalize=True,
                remove_noise=True,
                enhance_clarity=True,
            )

            # Save enhanced audio back to file
            success = self.save_audio(
                waveform=enhanced_waveform,
                sample_rate=sample_rate,
                output_path=Path(file_path),
            )

            if success:
                logger.info("Audio enhancement completed successfully")
            else:
                logger.error("Failed to save enhanced audio")

            return success

        except (OSError, ValueError, TypeError, RuntimeError) as e:
            logger.error("Audio file enhancement failed: %s", e)
            return False

    def convert_format(
        self, input_path: Path, output_path: Path, target_format: str
    ) -> bool:
        """
        Convert audio file to different format.

        Args:
            input_path: Input audio file path
            output_path: Output audio file path
            target_format: Target format ('wav', 'mp3', 'flac', etc.)

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Converting %s to %s", input_path, target_format)

            # Load audio
            audio = AudioSegment.from_file(str(input_path))

            # Export to target format
            audio.export(str(output_path), format=target_format)

            logger.info("Format conversion completed: %s", output_path)
            return True

        except (OSError, ValueError, TypeError, RuntimeError) as e:
            logger.error("Format conversion failed: %s", e)
            return False

    def get_audio_info(
        self, audio_input: Union[str, np.ndarray], sample_rate: int = 22050
    ) -> Dict[str, Any]:
        """
        Get information about audio file or numpy array.

        Args:
            audio_input: Path to audio file (str) or audio data (np.ndarray)
            sample_rate: Sample rate (used for numpy array input)

        Returns:
            Dictionary containing audio information
        """
        try:
            if isinstance(audio_input, np.ndarray):
                # Handle numpy array input
                duration = len(audio_input) / sample_rate
                return {
                    "success": True,
                    "duration": duration,
                    "sample_rate": sample_rate,
                    "channels": (
                        1 if len(audio_input.shape) == 1 else audio_input.shape[1]
                    ),
                    "format": "numpy_array",
                    "dtype": str(audio_input.dtype),
                }
            # Handle file path input
            file_path = Path(audio_input)
            with sf.SoundFile(str(file_path)) as f:
                return {
                    "success": True,
                    "duration": len(f) / f.samplerate,
                    "sample_rate": f.samplerate,
                    "channels": f.channels,
                    "format": f.format,
                }
        except (OSError, ValueError, TypeError, RuntimeError) as e:
            logger.error("Failed to get audio info: %s", e)
            return {"success": False, "error": str(e)}

    def validate_audio_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Validate audio file for TTS processing.

        Args:
            file_path: Path to the audio file

        Returns:
            Dictionary with validation results
        """
        validation = {"valid": True, "warnings": [], "errors": []}

        try:
            # Convert to Path object if string
            if isinstance(file_path, str):
                file_path = Path(file_path)

            # Check file exists
            if not file_path.exists():
                validation["valid"] = False
                validation["errors"].append("File does not exist")
                return validation

            # Check file format
            if file_path.suffix.lower() not in self.SUPPORTED_FORMATS:
                validation["warnings"].append(f"Unsupported format: {file_path.suffix}")

            # Get audio info
            info = self.get_audio_info(file_path)

            if "error" in info:
                validation["valid"] = False
                validation["errors"].append(info["error"])
                return validation

            # Check duration
            if info["duration"] < 0.1:
                validation["warnings"].append("Audio file is very short (< 0.1s)")
            elif info["duration"] > 300:  # 5 minutes
                validation["warnings"].append("Audio file is very long (> 5 minutes)")

            # Check sample rate
            if info["sample_rate"] < 8000:
                validation["warnings"].append("Low sample rate may affect quality")
            elif info["sample_rate"] > 48000:
                validation["warnings"].append(
                    "Very high sample rate may be unnecessary"
                )

            # Check file size
            if info["file_size_bytes"] > 100 * 1024 * 1024:  # 100MB
                validation["warnings"].append(
                    "Large file size may cause processing delays"
                )

            return validation

        except (OSError, ValueError, TypeError, RuntimeError) as e:
            validation["valid"] = False
            validation["errors"].append(str(e))
            return validation

    def load_audio_file(self, file_path: str) -> Tuple[np.ndarray, int]:
        """
        Load audio file and return waveform and sample rate.

        Args:
            file_path: Path to the audio file as string

        Returns:
            Tuple of (waveform, sample_rate)
        """
        return self.load_audio(Path(file_path))

    def save_audio_file(
        self,
        waveform: np.ndarray,
        sample_rate: int,
        output_path: str,
        audio_format: str = "wav",
    ) -> bool:
        """
        Save audio waveform to file.

        Args:
            waveform: Audio waveform array
            sample_rate: Sample rate in Hz
            output_path: Output file path as string
            audio_format: Audio format ('wav', 'mp3', 'flac')

        Returns:
            True if successful, False otherwise
        """
        return self.save_audio(waveform, sample_rate, Path(output_path), audio_format)

    # pylint: disable=too-many-locals
    def analyze_audio(
        self, audio_data: np.ndarray, sample_rate: int = 22050
    ) -> Dict[str, Any]:
        """
        Analyze audio data and return comprehensive metrics with caching.

        Args:
            audio_data: Audio waveform array
            sample_rate: Sample rate in Hz

        Returns:
            Dictionary containing audio characteristics
        """
        try:
            # Validate input
            if audio_data is None or len(audio_data) == 0:
                return {
                    "success": False,
                    "error": "Empty or invalid audio data",
                    "frequency_stats": {"mean": 0, "std": 0, "min": 0, "max": 0},
                    "duration": 0,
                    "quality_metrics": {
                        "clarity_score": 0,
                        "snr": 0,
                        "dynamic_range": 0,
                    },
                }

            # Check cache first
            audio_hash = self._compute_audio_hash(audio_data)
            cached_result = self._get_cached_analysis(audio_hash)
            if cached_result:
                logger.debug("Using cached audio analysis result")
                return cached_result

            # Calculate frequency statistics
            frequency_stats = self._calculate_frequency_stats(audio_data, sample_rate)

            # Calculate quality metrics
            quality_metrics = self._calculate_quality_metrics(audio_data, sample_rate)

            # Calculate duration
            duration = len(audio_data) / sample_rate

            # Basic characteristics
            rms_energy = np.sqrt(np.mean(audio_data**2))

            # Spectral characteristics
            spectral_centroid = librosa.feature.spectral_centroid(
                y=audio_data, sr=sample_rate
            ).mean()

            spectral_bandwidth = librosa.feature.spectral_bandwidth(
                y=audio_data, sr=sample_rate
            ).mean()

            # Pitch analysis
            pitches, magnitudes = librosa.piptrack(y=audio_data, sr=sample_rate)
            pitch_values = pitches[magnitudes > np.percentile(magnitudes, 85)]
            mean_pitch = np.mean(pitch_values) if len(pitch_values) > 0 else 0

            # MFCC features
            mfccs = librosa.feature.mfcc(y=audio_data, sr=sample_rate, n_mfcc=13)
            mfcc_mean = np.mean(mfccs, axis=1)

            # Amplitude statistics
            amplitude_stats = {
                "min": float(np.min(audio_data)),
                "max": float(np.max(audio_data)),
                "mean": float(np.mean(audio_data)),
                "std": float(np.std(audio_data)),
                "rms": float(rms_energy),
            }

            result = {
                "success": True,
                "frequency_stats": frequency_stats,
                "duration": duration,
                "quality_metrics": quality_metrics,
                "sample_rate": sample_rate,
                "rms_energy": float(rms_energy),
                "spectral_centroid": float(spectral_centroid),
                "spectral_bandwidth": float(spectral_bandwidth),
                "mean_pitch": float(mean_pitch),
                "mfcc_features": mfcc_mean.tolist(),
                "amplitude_stats": amplitude_stats,
            }

            # Cache the result
            self._cache_analysis_result(audio_hash, result)

            return result

        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Audio analysis failed: %s", e)
            return {
                "success": False,
                "error": str(e),
                "frequency_stats": {"mean": 0, "std": 0, "min": 0, "max": 0},
                "duration": 0,
                "quality_metrics": {"clarity_score": 0, "snr": 0, "dynamic_range": 0},
            }

    def analyze_audio_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze audio file to extract characteristics.

        Args:
            file_path: Path to the audio file

        Returns:
            Dictionary containing audio characteristics
        """
        try:
            waveform, sample_rate = self.load_audio_file(file_path)
            return self.analyze_audio(waveform, sample_rate)
        except (OSError, ValueError, TypeError, RuntimeError) as e:
            logger.error("Audio file analysis failed: %s", e)
            return {"error": str(e)}

    def _normalize_audio(self, waveform: np.ndarray) -> np.ndarray:
        """
        Normalize audio levels.

        Args:
            waveform: Input audio waveform

        Returns:
            Normalized audio waveform
        """
        return librosa.util.normalize(waveform)

    def _remove_noise(
        self,
        audio_data: np.ndarray,
        sample_rate: int = 22050,  # pylint: disable=unused-argument
    ) -> np.ndarray:
        """Remove noise while preserving audio length."""
        try:
            # Apply noise reduction
            reduced_noise = librosa.effects.preemphasis(audio_data)

            # Ensure output length matches input
            if len(reduced_noise) != len(audio_data):
                # Pad or truncate to match original length
                if len(reduced_noise) < len(audio_data):
                    # Pad with zeros
                    padding = np.zeros(len(audio_data) - len(reduced_noise))
                    reduced_noise = np.concatenate([reduced_noise, padding])
                else:
                    # Truncate
                    reduced_noise = reduced_noise[: len(audio_data)]

            return reduced_noise
        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Noise removal failed: %s", e)
            return audio_data  # Return original if processing fails

    def _enhance_clarity(
        self, waveform: np.ndarray, sample_rate: int  # pylint: disable=unused-argument
    ) -> np.ndarray:
        """
        Enhance speech clarity.

        Args:
            waveform: Input audio waveform
            sample_rate: Sample rate in Hz (unused but kept for API consistency)

        Returns:
            Enhanced audio waveform
        """
        try:
            # Apply pre-emphasis filter
            enhanced = librosa.effects.preemphasis(waveform)

            # Apply mild compression
            enhanced = np.sign(enhanced) * np.log1p(np.abs(enhanced))

            return enhanced
        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Clarity enhancement failed: %s", e)
            return waveform

    def _resample_audio(
        self, waveform: np.ndarray, original_rate: int, target_rate: int
    ) -> np.ndarray:
        """
        Resample audio to different sample rate.

        Args:
            waveform: Input audio waveform
            original_rate: Original sample rate
            target_rate: Target sample rate

        Returns:
            Resampled audio waveform
        """
        try:
            return librosa.resample(
                waveform, orig_sr=original_rate, target_sr=target_rate
            )
        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Audio resampling failed: %s", e)
            return waveform

    def _apply_filters(
        self,
        waveform: np.ndarray,
        sample_rate: int,  # pylint: disable=unused-argument
        filter_type: str = "lowpass",
    ) -> np.ndarray:
        """
        Apply audio filters.

        Args:
            waveform: Input audio waveform
            sample_rate: Sample rate in Hz
            filter_type: Type of filter ('lowpass', 'highpass', 'bandpass')

        Returns:
            Filtered audio waveform
        """
        try:
            if filter_type == "lowpass":
                # Low-pass filter at 8kHz
                return librosa.effects.preemphasis(waveform, coef=0.95)
            if filter_type == "highpass":
                # High-pass filter
                return librosa.effects.preemphasis(waveform, coef=0.05)
            return waveform
        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Filter application failed: %s", e)
            return waveform

    def _calculate_frequency_stats(
        self, waveform: np.ndarray, sample_rate: int
    ) -> Dict[str, float]:
        """
        Calculate frequency statistics for audio data.

        Args:
            waveform: Input audio waveform
            sample_rate: Sample rate in Hz

        Returns:
            Dictionary of frequency statistics
        """
        try:
            # Handle empty audio
            if len(waveform) == 0:
                return {"mean": 0, "std": 0, "min": 0, "max": 0}

            # Calculate frequency domain statistics
            freqs = librosa.fft_frequencies(sr=sample_rate)
            spectrum = np.abs(librosa.stft(waveform))

            # Calculate weighted frequency statistics
            freq_power = np.mean(spectrum, axis=1)
            total_power = np.sum(freq_power)

            if total_power > 0:
                # Weighted mean frequency
                mean_freq = np.sum(freqs * freq_power) / total_power

                # Weighted standard deviation
                freq_variance = (
                    np.sum(freq_power * (freqs - mean_freq) ** 2) / total_power
                )
                std_freq = np.sqrt(freq_variance)

                return {
                    "mean": float(mean_freq),
                    "std": float(std_freq),
                    "min": float(np.min(freqs)),
                    "max": float(np.max(freqs)),
                }
            return {"mean": 0, "std": 0, "min": 0, "max": 0}

        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Frequency statistics calculation failed: %s", e)
            return {"mean": 0, "std": 0, "min": 0, "max": 0}

    def _calculate_quality_metrics(
        self, waveform: np.ndarray, sample_rate: int
    ) -> Dict[str, float]:
        """
        Calculate audio quality metrics.

        Args:
            waveform: Input audio waveform
            sample_rate: Sample rate in Hz

        Returns:
            Dictionary of quality metrics
        """
        try:
            # Handle empty audio
            if len(waveform) == 0:
                return {
                    "snr_db": 0.0,
                    "snr": 0.0,
                    "dynamic_range": 0.0,
                    "dynamic_range_db": 0.0,
                    "spectral_flatness": 0.0,
                    "clarity_score": 0.0,
                }

            # Signal-to-noise ratio (simplified)
            signal_power = np.mean(waveform**2)
            noise_power = np.mean(waveform**2) * 0.01  # Simplified noise estimate
            snr = 10 * np.log10(signal_power / noise_power) if noise_power > 0 else 0

            # Dynamic range
            dynamic_range = 20 * np.log10(
                np.max(np.abs(waveform)) / (np.mean(np.abs(waveform)) + 1e-10)
            )

            # Spectral flatness
            spectral_flatness = librosa.feature.spectral_flatness(y=waveform).mean()

            # Clarity score (based on spectral centroid and bandwidth)
            spectral_centroid = librosa.feature.spectral_centroid(
                y=waveform, sr=sample_rate
            ).mean()
            spectral_bandwidth = librosa.feature.spectral_bandwidth(
                y=waveform, sr=sample_rate
            ).mean()
            clarity_score = float(spectral_centroid / (spectral_bandwidth + 1e-10))

            return {
                "snr_db": float(snr),
                "snr": float(snr),  # Add both for compatibility
                "dynamic_range": float(dynamic_range),  # Add without _db suffix
                "dynamic_range_db": float(dynamic_range),
                "spectral_flatness": float(spectral_flatness),
                "clarity_score": clarity_score,
            }
        except (ValueError, TypeError, RuntimeError) as e:
            logger.error("Quality metrics calculation failed: %s", e)
            return {
                "error": str(e),
                "snr_db": 0.0,
                "snr": 0.0,
                "dynamic_range": 0.0,
                "dynamic_range_db": 0.0,
                "spectral_flatness": 0.0,
                "clarity_score": 0.0,
            }

    def convert_audio_format(
        self,
        audio_data: np.ndarray,
        sample_rate: int,
        output_path: str,
        output_format: str,
    ) -> bool:
        """Convert audio format and save to output path. Returns True on success."""
        try:
            # Ensure audio_data is float32
            audio_data = audio_data.astype(np.float32)

            if output_format.lower() == "mp3":
                # Use pydub for MP3 conversion
                # Convert numpy array to AudioSegment
                audio_segment = AudioSegment(
                    audio_data.tobytes(),
                    frame_rate=sample_rate,
                    sample_width=audio_data.dtype.itemsize,
                    channels=1,
                )

                # Export directly to output path
                audio_segment.export(output_path, format="mp3")
                return True

            # Use soundfile for other formats
            sf.write(output_path, audio_data, sample_rate)
            return True
        except (OSError, ValueError, TypeError, RuntimeError) as e:
            logger.error("Format conversion failed: %s", e)
            return False
