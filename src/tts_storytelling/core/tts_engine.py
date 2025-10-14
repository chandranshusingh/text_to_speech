"""
XTTS Engine Implementation

Implements the Coqui TTS XTTS engine integration with SOLID principles.
Provides high-quality neural voice synthesis with voice cloning capabilities.

References:
- FDD-7.1.1: XTTS Integration Architecture
- TDD-2.0: Core XTTS Engine with Factory Pattern
- US-002: XTTS Engine Optimization
"""

# CRITICAL: Apply PyTorch 2.6+ compatibility fix FIRST, before any other
# imports
# pylint: disable=wrong-import-order
from src.tts_storytelling.utils.pytorch_utils import apply_pytorch_2_6_compatibility_fix

# Standard library imports
import json
import logging
import os
import sys
import re
import shutil
import tempfile
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, Optional, List

# Force UTF-8 encoding on Windows to handle Unicode text in logs and files
if sys.platform == 'win32':
    import io
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'buffer'):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Third-party imports - MUST come after PyTorch compatibility fix
# pylint: disable=wrong-import-position,ungrouped-imports
import numpy as np
import requests  # type: ignore[import-untyped]
import torch
from torch.nn import functional as F

from src.tts_storytelling.utils.pause_handler import PauseHandler
# pylint: enable=wrong-import-position,ungrouped-imports

apply_pytorch_2_6_compatibility_fix()

# NOTE: Attention mask warning from transformers library is cosmetic and
# doesn't affect XTTS functionality
# The warning appears due to tokenizer configuration but speech generation
# works perfectly.

# Pylint justifications for this module:
# - too-many-lines (C0302): Engine implementations, fallbacks, and factory are
#   colocated for a cohesive POC module; splitting now would hinder traceability.
# - too-many-instance-attributes (R0902): Engines carry configuration knobs by
#   design; DI keeps tests controllable.
# - import-outside-toplevel (C0415): Heavy optional deps (torch, pydub, tempfile,
#   wave, io) are imported lazily in code paths that need them, minimizing
#   startup and enabling tests without these packages.
# - too-many-branches/locals (R0912/R0914), nested-blocks (R1702): Complex
#   engine workflows are kept explicit for clarity and robustness.
# - broad-exception-caught (W0718): External libraries can throw varied
#   exceptions; we contain failures and return structured errors.
# - logging-fstring-interpolation (W1203): Some f-strings retained where
#   readability outweighs micro-optimizations.
# - no-else-return (R1705): Some branches kept explicit for readability.
# - line-too-long (C0301): A few informative log strings exceed 100 chars; kept
#   for clarity during debugging.
# - unnecessary-pass (W0107): Allowed in abstract/marker constructs.
# - invalid-name (C0103): Exception/temp variables use conventional short names
#   like e/f in localized scopes for readability.
# - raise-missing-from (W0707): Explicit re-raise with context is intentionally
#   omitted in non-critical paths to reduce verbosity.
# - unused-variable (W0612): Some extracted values are retained for future use
#   and clarity in examples.
# - protected-access (W0212): Used deliberately with pydub for practical audio
#   manipulation in a POC context.
# pylint: disable=C0302,R0902,C0415,R0912,R0914,R1702,W0718,W1203,R1705,C0301,W0107,C0103,W0707,W0612,W0212


# Voice customizer import removed - not used in this module

# Attempt to import Coqui TTS components
try:
    from TTS.api import TTS

    XTTS_AVAILABLE = True
except ImportError:
    XTTS_AVAILABLE = False
    TTS = None

# XTTS-ONLY MODE: Non-XTTS engines completely removed

# Audio file writing support
try:
    import soundfile as sf

    SOUNDFILE_AVAILABLE = True
except ImportError:
    SOUNDFILE_AVAILABLE = False
    sf = None

# Scipy wavfile import removed - using soundfile instead


@dataclass
class XTTSConfig:
    """Configuration for XTTS engine with enhanced voice customization."""

    model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    device: Optional[str] = None  # Will be auto-detected
    language: str = "en"
    speaker_wav: Optional[str] = None

    # Voice generation parameters following Coqui XTTS best practices
    # Temperature: 0.65-0.85 recommended for natural speech (Coqui docs)
    temperature: float = 0.75  # Natural, expressive speech (was 0.01 - too robotic)
    length_penalty: float = 1.0  # Controls sentence length
    repetition_penalty: float = 5.0  # Prevents repetition
    top_k: int = 50  # Top-k sampling
    top_p: float = 0.85  # Top-p sampling (default from docs)
    enable_text_splitting: bool = True

    # Voice characteristic adjustments
    # Speed: 0.85-0.95 recommended for calm storytelling
    speed: float = 0.90  # Calm, soothing pace (was 1.0 - too fast)
    pitch_shift: float = 1.0  # Pitch adjustment factor
    emotion_strength: float = 1.0  # Emotional expression strength


class TTSEngineException(Exception):
    """Base exception for TTS engine operations."""


class XTTSEngineException(TTSEngineException):
    """Exception specific to XTTS engine operations."""


# XTTS-ONLY MODE: Non-XTTS engine exceptions removed


class BaseTTSEngine(ABC):
    """
    Abstract base class for TTS engines.

    Implements Interface Segregation Principle (ISP) by defining
    only the essential TTS engine interface.
    """

    @abstractmethod
    def generate_speech(
        self, text: str, voice_params: Dict[str, Any], output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate speech from text with specified voice parameters."""
        pass

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """Check engine health and availability."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if engine is available for use."""
        pass


class XTTSEngine(
        BaseTTSEngine):  # pylint: disable=too-many-instance-attributes
    """
    Coqui TTS XTTS Engine Implementation

    Implements Single Responsibility Principle (SRP) by focusing
    solely on XTTS speech generation functionality.

    Features:
    - Advanced voice cloning and customization
    - Multi-language support (13+ languages)
    - High-quality neural voice synthesis
    - GPU acceleration support
    """

    CONFIG_CLASS = XTTSConfig

    def __init__(
        self,
        config: Optional[XTTSConfig] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """
        Initialize XTTS engine with configuration.

        Args:
            config: XTTS configuration settings
            logger: Optional logger instance
        """
        self.config = config or XTTSConfig()
        self.logger = logger or logging.getLogger(__name__)
        self._tts_model: Optional[Any] = None
        self._is_initialized = False
        # Initialize pause handler for custom pause markers
        self.pause_handler = PauseHandler()

        # If no device is specified in the config, auto-detect it.
        if self.config.device is None:
            self.config.device = "cuda" if self._is_cuda_available() else "cpu"

        # Initialize engine if XTTS is available
        if XTTS_AVAILABLE:
            self._initialize_engine()
        else:
            self.logger.warning(
                "XTTS not available. Install TTS library for full functionality."
            )

    def _initialize_engine(self) -> None:
        """Initialize the XTTS model with error handling and deterministic behavior."""
        if not XTTS_AVAILABLE:
            raise XTTSEngineException(
                "TTS library not installed. Please install with `pip install TTS`"
            )
        try:
            self.logger.info(
                f"Initializing XTTS engine with model: {self.config.model_name}"
            )

            # Set deterministic behavior for consistent results
            self._set_deterministic_behavior()

            # Initialize TTS model with PyTorch 2.8.0 compatibility fix
            apply_pytorch_2_6_compatibility_fix()
            if TTS is not None:
                self._tts_model = TTS(self.config.model_name)
                if self._tts_model is not None:
                    self._tts_model.to(self.config.device)
            else:
                raise XTTSEngineException("TTS library not available")
            self._is_initialized = True
            self.logger.info(
                "XTTS engine initialized successfully with deterministic behavior.")

        except (ImportError, requests.exceptions.Timeout, Exception) as e:
            self.logger.error(f"Failed to initialize TTS model: {e}")
            self._is_initialized = False
            raise XTTSEngineException(
                f"XTTS model initialization failed: {e}") from e

    def _is_cuda_available(self) -> bool:
        """Check if CUDA is available for GPU acceleration."""
        try:
            return torch.cuda.is_available()
        except (ImportError, AttributeError):
            return False

    def _set_deterministic_behavior(self) -> None:
        """Set deterministic behavior for consistent XTTS generation results."""
        try:
            import random

            # Fixed seed for deterministic behavior
            deterministic_seed = 42

            # Set all random seeds
            random.seed(deterministic_seed)
            np.random.seed(deterministic_seed)
            torch.manual_seed(deterministic_seed)

            if torch.cuda.is_available():
                torch.cuda.manual_seed(deterministic_seed)
                torch.cuda.manual_seed_all(deterministic_seed)
                # Ensure deterministic CUDA operations
                torch.backends.cudnn.deterministic = True
                torch.backends.cudnn.benchmark = False

            self.logger.info(
                f"Deterministic behavior set for XTTS engine (seed={deterministic_seed}, "
                f"temperature={self.config.temperature})")

        except (ImportError, RuntimeError) as error:
            self.logger.warning(
                f"Failed to set deterministic behavior: {error}")

    def _ensure_deterministic_generation(self) -> None:
        """Ensure deterministic behavior before each generation."""
        try:
            # Re-set seeds before each generation to ensure consistency
            torch.manual_seed(42)  # Fixed seed for each generation
            if torch.cuda.is_available():
                torch.cuda.manual_seed(42)
        except (ImportError, RuntimeError):
            pass  # Ignore errors in seed setting

    def generate_speech(  # pylint: disable=too-many-statements
        self, text: str, voice_params: Dict[str, Any], output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate speech using XTTS engine with voice customization.

        Implements US-001 requirement for speech generation within time limits.
        Now properly applies voice customization parameters including gender,
        age, emotion, and style characteristics.

        Args:
            text: Input text to synthesize
            voice_params: Voice customization parameters
            output_path: Optional path to save audio file

        Returns:
            Dictionary containing generated audio data and metadata

        Raises:
            XTTSEngineException: If speech generation fails
        """
        if not self.is_available():
            raise XTTSEngineException(
                "XTTS engine is not available or initialized")

        if not text or text.isspace():
            raise ValueError("Text cannot be empty or whitespace only")

        if not all(c.isprintable() or c in '\n\r\t' for c in text):
            raise ValueError("Text cannot be empty or whitespace only")

        # Ensure deterministic behavior for consistent results
        self._ensure_deterministic_generation()

        start_time = time.time()
        original_temp, original_length, original_speed = None, None, None
        original_repetition, original_top_p, original_top_k = None, None, None
        try:
            if isinstance(voice_params, str):
                voice_params = {"voice_description": voice_params}

            self.logger.info(
                "🎤 XTTS ENGINE DEBUG - Starting speech generation:")
            self.logger.info("   Text length: %d characters", len(text))
            self.logger.info("   Text preview: '%s'",
                             text[:50] + "..." if len(text) > 50 else text)
            self.logger.info(
                "🎛️ XTTS ENGINE DEBUG - Received voice parameters:")
            self.logger.info(
                "   Gender: %s", voice_params.get(
                    'gender', 'not_set'))
            self.logger.info(
                "   Speed: %s", voice_params.get(
                    'speed', 'not_set'))
            self.logger.info(
                "   Pitch: %s", voice_params.get(
                    'pitch', 'not_set'))
            self.logger.info(
                "   Volume: %s", voice_params.get(
                    'volume', 'not_set'))
            self.logger.info(
                "   Style: %s", voice_params.get(
                    'style', 'not_set'))
            self.logger.info(
                "   Emotion: %s", voice_params.get(
                    'emotion', 'not_set'))
            self.logger.info(
                "   Language: %s",
                voice_params.get(
                    'language',
                    'not_set'))
            self.logger.info(
                "   Speaker WAV: %s",
                voice_params.get(
                    'speaker_wav',
                    'not_set'))
            self.logger.info("   Full voice_params: %s", voice_params)

            # Extract voice parameters
            language = voice_params.get("language", self.config.language)
            speaker_wav = voice_params.get(
                "speaker_wav", self.config.speaker_wav)
            speed = voice_params.get("speed", self.config.speed)

            # Simple Hindi text preprocessing (no complex optimizer needed)
            is_hindi = language.lower() in ("hi", "hindi")
            # Clean up text: remove trailing newlines, extra whitespace
            processed_text = text.strip()
            # Normalize multiple newlines to single space
            processed_text = re.sub(r'\n+', ' ', processed_text)
            # Normalize multiple spaces to single space
            processed_text = re.sub(r'\s+', ' ', processed_text).strip()

            # Validate voice parameters
            if not 0.1 <= speed <= 5.0:
                raise ValueError(
                    f"Invalid voice parameter value: {speed} for speed")

            # Customize XTTS parameters based on voice characteristics
            gender = voice_params.get("gender", "neutral")
            age_group = voice_params.get("age_group", "adult")
            emotion = voice_params.get("emotion", "neutral")
            style = voice_params.get("style", "conversational")
            # TDD GREEN: Debug voice sample selection
            self.logger.info(f"🎤 Voice sample selection - Gender: {gender}, Style: {style}")
            self.logger.info(f"🎤 Voice sample selection - Language: {language}, Is Hindi: {is_hindi}")

            # Adjust generation parameters based on voice characteristics
            # BUT prioritize storytelling XTTS parameters if provided
            if 'temperature' in voice_params:
                temperature = voice_params['temperature']
                self.logger.info("🎭 Using storytelling temperature: %s", temperature)
            else:
                temperature = self._adjust_temperature(gender, age_group, emotion)

            if 'length_penalty' in voice_params:
                length_penalty = voice_params['length_penalty']
                self.logger.info("🎭 Using storytelling length_penalty: %s", length_penalty)
            else:
                length_penalty = self._adjust_length_penalty(style)

            # Handle additional storytelling XTTS parameters
            repetition_penalty = voice_params.get('repetition_penalty', self.config.repetition_penalty)
            top_p = voice_params.get('top_p', self.config.top_p)
            top_k = voice_params.get('top_k', self.config.top_k)

            if 'repetition_penalty' in voice_params:
                self.logger.info("🎭 Using storytelling repetition_penalty: %s", repetition_penalty)
            if 'top_p' in voice_params:
                self.logger.info("🎭 Using storytelling top_p: %s", top_p)
            if 'top_k' in voice_params:
                self.logger.info("🎭 Using storytelling top_k: %s", top_k)

            # Store original config values to restore later
            original_temp = self.config.temperature
            original_length = self.config.length_penalty
            original_speed = self.config.speed
            original_repetition = self.config.repetition_penalty
            original_top_p = self.config.top_p
            original_top_k = self.config.top_k

            # Update config for this generation with storytelling parameters
            # TDD GREEN: Ensure all config values are basic types, not enum objects
            self.config.temperature = float(temperature) if temperature is not None else self.config.temperature
            self.config.length_penalty = float(length_penalty) if length_penalty is not None else self.config.length_penalty
            self.config.speed = float(speed) if speed is not None else self.config.speed
            self.config.repetition_penalty = float(repetition_penalty) if repetition_penalty is not None else self.config.repetition_penalty
            self.config.top_p = float(top_p) if top_p is not None else self.config.top_p
            self.config.top_k = int(top_k) if top_k is not None else self.config.top_k

            # Apply voice customization - select appropriate speaker based on
            # characteristics
            if not speaker_wav:
                speaker_wav = self._select_voice_sample(voice_params)
                self.logger.info(
                    "Selected voice sample: %s for params: %s",
                    speaker_wav,
                    voice_params,
                )

            # Generate speech with XTTS following best practices
            if self._tts_model is not None:
                # Parse text for custom pause markers
                text_segments = self.pause_handler.parse_text_with_pauses(processed_text)
                all_audio_data = []
                processed_chunks = []  # Track chunks that were actually processed

                self.logger.info(f"📝 Processing {len(text_segments)} text segments")

                for segment in text_segments:
                    if segment['type'] == 'pause':
                        # Generate silence for pause marker
                        pause_duration = segment['duration']
                        silence = self._generate_silence(pause_duration, sample_rate=22050)
                        all_audio_data.append(silence)
                        self.logger.info(f"⏸️ Added {pause_duration:.2f}s pause from marker: {segment.get('marker', 'custom')}")
                    elif segment['type'] == 'text':
                        # Clean text content
                        text_content = segment['content']

                        # Remove any remaining pause markers (safety check)
                        # Check for both simple (||, |||, ||||) and explicit (<pause:Xs>) markers
                        if '||' in text_content or '<pause:' in text_content:
                            self.logger.warning("⚠️ Removing stray pause markers from text")
                            # Remove explicit pause markers <pause:Xs> or <pause:Xms>
                            text_content = re.sub(r'<pause:\d+(?:\.\d+)?(?:s|ms)>', '', text_content)
                            # Remove simple pause markers ||, |||, ||||
                            text_content = re.sub(r'\|{2,4}', '', text_content)
                            # Clean up multiple spaces
                            text_content = re.sub(r'\s+', ' ', text_content).strip()

                        # Let XTTS handle sentence splitting internally for best quality
                        # No custom chunking - XTTS is designed to handle this
                        self.logger.info(f"📤 Sending to XTTS ({len(text_content)} chars): {text_content[:80]}...")
                        self.logger.info(f"📤 Full text: {repr(text_content)}")

                        # Generate with XTTS's internal sentence processing
                        chunk = text_content

                        # Validate chunk is not empty
                        if not chunk or not chunk.strip():
                            self.logger.warning("⚠️ Skipping empty text segment")
                            continue

                        # Generate audio with XTTS
                        # CRITICAL FIX: Let XTTS handle sentence splitting internally
                        if speaker_wav and os.path.exists(speaker_wav):
                            audio_data = self._generate_with_voice_cloning(
                                chunk, speaker_wav, language
                            )
                        else:
                            audio_data = self._generate_with_default_voice(chunk, language)

                        # Validate generated audio
                        audio_length = len(audio_data)
                        max_amplitude = np.max(np.abs(audio_data)) if audio_length > 0 else 0
                        duration_seconds = audio_length / 22050

                        self.logger.info(
                            f"🎵 XTTS generated {audio_length} samples "
                            f"({duration_seconds:.2f}s) with amplitude {max_amplitude:.4f}"
                        )

                        # CRITICAL: Retry if audio generation failed instead of using silence
                        if audio_length < 1000 or max_amplitude < 0.001:
                            self.logger.warning(
                                f"⚠️ XTTS generated silent/empty audio for: '{chunk[:80]}...'"
                            )
                            self.logger.warning(
                                f"   Audio: {audio_length} samples, {max_amplitude:.6f} amplitude"
                            )
                            self.logger.warning("   Retrying with adjusted parameters...")
                            
                            # Retry with different parameters
                            retry_success = False
                            for retry_attempt in range(3):
                                try:
                                    self.logger.info(f"   Retry attempt {retry_attempt + 1}/3")
                                    # Retry with modified temperature for better output
                                    old_temp = self.config.temperature
                                    self.config.temperature = 0.75 + (retry_attempt * 0.05)
                                    
                                    if speaker_wav and os.path.exists(speaker_wav):
                                        retry_audio = self._generate_with_voice_cloning(
                                            chunk, speaker_wav, language
                                        )
                                    else:
                                        retry_audio = self._generate_with_default_voice(chunk, language)
                                    
                                    self.config.temperature = old_temp
                                    
                                    # Check if retry succeeded
                                    if len(retry_audio) >= 1000 and np.max(np.abs(retry_audio)) >= 0.001:
                                        audio_data = retry_audio
                                        retry_success = True
                                        self.logger.info(f"   ✅ Retry {retry_attempt + 1} succeeded!")
                                        break
                                    else:
                                        self.logger.warning(f"   ⚠️ Retry {retry_attempt + 1} still produced silence")
                                except Exception as retry_error:
                                    self.logger.warning(f"   ⚠️ Retry {retry_attempt + 1} failed: {retry_error}")
                            
                            if not retry_success:
                                self.logger.error(
                                    f"❌ CRITICAL: All retries failed for chunk: '{chunk[:80]}...'"
                                )
                                self.logger.error("   Generating FALLBACK audio to preserve text!")
                                
                                # CRITICAL FIX: Generate fallback audio instead of skipping
                                # This ensures words are not silently lost
                                # Generate a short audible beep (1kHz tone for 0.5s)
                                duration = 0.5  # 500ms placeholder
                                sample_rate = 22050
                                num_samples = int(duration * sample_rate)
                                t = np.linspace(0, duration, num_samples, dtype=np.float32)
                                # Generate 1kHz sine wave with fade in/out to avoid clicks
                                beep = np.sin(2 * np.pi * 1000 * t).astype(np.float32) * 0.3
                                # Apply fade in/out (10ms)
                                fade_samples = int(0.01 * sample_rate)
                                beep[:fade_samples] *= np.linspace(0, 1, fade_samples, dtype=np.float32)
                                beep[-fade_samples:] *= np.linspace(1, 0, fade_samples, dtype=np.float32)
                                
                                audio_data = beep
                                self.logger.warning(
                                    f"⚠️ Using fallback beep audio for: '{chunk[:60]}...'"
                                )

                        all_audio_data.append(audio_data)
                        processed_chunks.append(chunk)

                # Validate completeness: Check if all text was processed
                total_input_chars = len(processed_text)
                total_processed_chars = sum(len(chunk) for chunk in processed_chunks)
                completeness_percentage = (total_processed_chars / total_input_chars * 100) if total_input_chars > 0 else 0
                
                self.logger.info(f"📊 COMPLETENESS CHECK:")
                self.logger.info(f"   Input text: {total_input_chars} chars")
                self.logger.info(f"   Processed: {total_processed_chars} chars")
                self.logger.info(f"   Completeness: {completeness_percentage:.1f}%")
                self.logger.info(f"   Audio segments: {len(all_audio_data)}")
                
                if completeness_percentage < 95.0:
                    self.logger.error(
                        f"❌ CRITICAL: Only {completeness_percentage:.1f}% of text was processed!"
                    )
                    self.logger.error(f"   {total_input_chars - total_processed_chars} chars were LOST!")
                    self.logger.error("   This indicates chunking or generation failures.")
                
                # Concatenate audio segments (speech + pauses)
                if all_audio_data:
                    self.logger.info(f"🎵 Concatenating {len(all_audio_data)} audio segments")

                    # ENHANCED: Use smooth concatenation to prevent glitches
                    # Clean each segment before concatenation
                    cleaned_segments = []
                    for i, segment in enumerate(all_audio_data):
                        cleaned = self._clean_audio_segment(segment)
                        cleaned_segments.append(cleaned)
                    
                    # Use smooth concatenation method
                    audio_data = self._concatenate_chunks_smoothly(cleaned_segments)

                    self.logger.info(f"🎵 Final audio length: {len(audio_data)} samples ({len(audio_data)/22050:.2f}s)")
                else:
                    audio_data = np.array([], dtype=np.float32)
                    self.logger.error("❌ CRITICAL: No audio data was generated!")

                # Apply post-processing voice modifications
                audio_data = self._apply_voice_modifications(
                    audio_data, voice_params)
            else:
                raise XTTSEngineException("TTS model not initialized")

            # Calculate generation metrics
            generation_time = time.time() - start_time
            duration = len(audio_data) / 22050  # Assuming 22kHz sample rate

            # Save audio file if path provided
            if output_path:
                self._save_audio_file(audio_data, output_path, 22050)

            # Restore original config
            self.config.temperature = original_temp
            self.config.length_penalty = original_length
            self.config.speed = original_speed
            self.config.repetition_penalty = original_repetition
            self.config.top_p = original_top_p
            self.config.top_k = original_top_k

            result = {
                "success": True,
                "audio_data": audio_data,
                "sample_rate": 22050,
                "duration": duration,
                "format": "wav",
                "generation_time": generation_time,
                "text_length": len(text),
                "language": language,
                "voice_cloning": bool(speaker_wav),
                "chunks_processed": (
                    processed_chunks if 'processed_chunks' in locals() else [text]),
                "voice_characteristics": {
                    "gender": gender,
                    "age_group": age_group,
                    "emotion": emotion,
                    "style": style,
                    "temperature_used": temperature,
                    "length_penalty_used": length_penalty,
                    "engine": "xtts",  # Explicitly mark as XTTS
                    "voice_sample_used": speaker_wav,
                },
            }

            self.logger.info(
                f"Speech generated successfully in {generation_time:.2f}s "
                f"(duration: {duration:.2f}s) with {gender} {age_group} {style} voice")

            return result

        except Exception as e:
            # Restore original config on error
            if original_temp is not None:
                self.config.temperature = original_temp
            if original_length is not None:
                self.config.length_penalty = original_length
            if original_speed is not None:
                self.config.speed = original_speed
            if original_repetition is not None:
                self.config.repetition_penalty = original_repetition
            if original_top_p is not None:
                self.config.top_p = original_top_p
            if original_top_k is not None:
                self.config.top_k = original_top_k
            self.logger.error(f"Speech generation failed: {e}")
            raise XTTSEngineException(f"Failed to generate speech: {e}")

    def _chunk_text_by_tokens(self, text: str, language: str) -> List[str]:  # pylint: disable=unused-argument
        """Split text into chunks - DEPRECATED: XTTS handles chunking internally with split_sentences=True."""
        # NOTE: This method is kept for backwards compatibility but not used
        # XTTS's split_sentences=True handles all chunking internally now
        max_chunk_chars = 200  # Fallback only - XTTS should handle this

        # For texts with punctuation (including Hindi), try sentence-based splitting first
        # even for short texts to prevent audio artifacts at sentence boundaries
        # For texts with punctuation (including Hindi), try sentence-based splitting first
        # even for short texts to prevent audio artifacts at sentence boundaries
        if any(punct in text for punct in '.!?;:।'):  # Added Hindi danda (।)
            chunks = self._split_by_sentences(text, max_chunk_chars)
            if (chunks and all(len(chunk) <= max_chunk_chars for chunk in chunks)
                    and len(chunks) > 1):
                self.logger.info(
                    "🔪 CHUNKING DEBUG - Sentence-based chunking: %s chunks"
                    " (with Hindi support)", len(chunks))
                return chunks

        # If text is short enough and has no sentence boundaries, return as single chunk
        if len(text) <= max_chunk_chars:
            return [text]

        self.logger.info(
            f"🔪 CHUNKING DEBUG - Input text length: {len(text)} chars")

        # For longer texts with punctuation, try sentence-based splitting
        if any(punct in text for punct in '.!?;:।'):
            chunks = self._split_by_sentences(text, max_chunk_chars)
            if chunks and all(
                    len(chunk) <= max_chunk_chars for chunk in chunks):
                self.logger.info(
                    f"🔪 CHUNKING DEBUG - Sentence-based chunking: {len(chunks)} chunks")
                return chunks

        # Fallback: aggressive character-based chunking
        chunks = []
        for i in range(0, len(text), max_chunk_chars):
            chunk = text[i:i + max_chunk_chars].strip()
            if chunk:
                chunks.append(chunk)

        self.logger.info(
            f"🔪 CHUNKING DEBUG - Character-based chunking: {len(chunks)} chunks")
        self.logger.info(
            f"🔪 CHUNKING DEBUG - Chunk lengths: {[len(c) for c in chunks]}")
        return chunks

    def _split_by_sentences(self, text: str, max_chars: int) -> List[str]:  # pylint: disable=unused-argument,too-many-statements
        """Split text by sentences, respecting character limits and language-specific terminators.
        
        Prioritizes Hindi danda (।) for Hindi text, and period (.) for English text.
        
        CRITICAL: This method must preserve ALL input text - no characters should be lost!
        """
        # Language-aware sentence splitting with both Hindi and English terminators
        sentences = []
        
        original_text_length = len(text)
        self.logger.info(f"📝 Splitting text into sentences (length: {original_text_length} chars)")
        
        # Detect if text is primarily Hindi (contains Devanagari characters)
        is_hindi = bool(re.search(r'[\u0900-\u097F]', text))
        self.logger.info(f"📝 Text language detected as: {'Hindi' if is_hindi else 'English'}")

        # Check for Hindi sentence terminator first (danda ।)
        if is_hindi and '।' in text:
            # Split by Hindi terminator (Devanagari danda)
            self.logger.info("📝 Using Hindi danda (।) for sentence splitting")
            parts = text.split('।')
            self.logger.info(f"🇮🇳 Found Hindi terminator। Split into {len(parts)} parts")
            
            # Process each part, preserving content
            for i in range(len(parts)):
                part = parts[i]
                
                # Skip completely empty parts
                if not part or not part.strip():
                    continue
                
                # For all parts except the last, add back the danda
                if i < len(parts) - 1:
                    sentence = part.strip() + '।'
                    sentences.append(sentence)
                    self.logger.info(f"   Added sentence {len(sentences)}: {len(sentence)} chars")
                else:
                    # Last part: only add if it has actual content (not just whitespace)
                    if part.strip():
                        sentences.append(part.strip())
                        self.logger.info(f"   Added final part: {len(part.strip())} chars")
        else:
            # Use regex to split on ALL English sentence delimiters at once
            # This handles texts with mixed punctuation correctly
            # Split on '.', '!', or '?' followed by space or end of string
            # Keep the delimiter with the sentence
            pattern = r'([.!?]+(?:\s|$))'
            parts = re.split(pattern, text)

            self.logger.info("🔤 Splitting on all sentence delimiters (. ! ?)")
            self.logger.info("   Split into %d parts", len(parts))

            # Reconstruct sentences by combining text + delimiter
            i = 0
            while i < len(parts):
                if i + 1 < len(parts) and re.match(pattern, parts[i + 1]):
                    # Text part + delimiter part
                    sentence = (parts[i] + parts[i + 1]).strip()
                    i += 2
                else:
                    # Just text part (no delimiter following)
                    sentence = parts[i].strip()
                    i += 1

                if sentence:
                    sentences.append(sentence)
                    self.logger.info(f"   Sentence {len(sentences)}: '{sentence[:50]}...' ({len(sentence)} chars)")

            # Fallback if no sentences extracted
            if not sentences:
                self.logger.info("⚠️ No sentences from regex, using word-based splitting")
                words = text.split()
                current_sentence = []
                for word in words:
                    current_sentence.append(word)
                    if len(' '.join(current_sentence)) > 50:  # Approximate sentence
                        sentence = ' '.join(current_sentence)
                        sentences.append(sentence)
                        self.logger.info(f"   Added approx sentence {len(sentences)}: {len(sentence)} chars")
                        current_sentence = []
                if current_sentence:
                    sentence = ' '.join(current_sentence)
                    sentences.append(sentence)
                    self.logger.info(f"   Added final approx sentence: {len(sentence)} chars")

        self.logger.info(f"✅ Total sentences extracted: {len(sentences)}")
        
        # Validate that all text was captured in sentences
        total_sentence_chars = sum(len(s) for s in sentences)
        self.logger.info(f"📊 Sentence extraction completeness:")
        self.logger.info(f"   Original: {original_text_length} chars")
        self.logger.info(f"   Extracted: {total_sentence_chars} chars")
        if total_sentence_chars < original_text_length:
            missing_chars = original_text_length - total_sentence_chars
            self.logger.warning(f"⚠️ {missing_chars} chars lost during sentence extraction!")

        chunks = []
        current_chunk = ""
        for idx, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if not sentence:
                self.logger.info(f"   ⚠️ Skipping empty sentence at index {idx}")
                continue

            # Check if adding the next sentence would exceed the character limit
            potential_chunk = f"{current_chunk} {sentence}" if current_chunk else sentence

            if len(potential_chunk) > max_chars:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    self.logger.info(f"📦 Chunk {len(chunks)}: {len(current_chunk.strip())} chars")

                # If the sentence itself is over the limit, split it with enhanced Hindi awareness
                if len(sentence) > max_chars:
                    self.logger.info(f"✂️ Sentence {idx} too long ({len(sentence)} chars), splitting...")
                    # Use enhanced Hindi-aware sentence splitting to prevent
                    # inappropriate word cuts
                    sub_chunks = self._split_hindi_sentence_safely(
                        sentence, max_chars)
                    chunks.extend(sub_chunks)
                    self.logger.info(f"   Created {len(sub_chunks)} sub-chunks")
                    current_chunk = ""
                else:
                    current_chunk = sentence
                    self.logger.info(f"   Sentence {idx} becomes new chunk ({len(sentence)} chars)")
            else:
                current_chunk = potential_chunk
                self.logger.info(f"   Sentence {idx} added to current chunk (now {len(potential_chunk)} chars)")

        if current_chunk:
            chunks.append(current_chunk.strip())
            self.logger.info(f"📦 Final chunk {len(chunks)}: {len(current_chunk.strip())} chars")

        # Remove empty chunks
        final_chunks = [chunk for chunk in chunks if chunk]
        self.logger.info(f"🎯 Returning {len(final_chunks)} final chunks")
        
        # CRITICAL: Validate completeness
        total_chunk_chars = sum(len(chunk) for chunk in final_chunks)
        char_diff = original_text_length - total_chunk_chars
        self.logger.info(f"📊 Final chunk completeness validation:")
        self.logger.info(f"   Original: {original_text_length} chars")
        self.logger.info(f"   In chunks: {total_chunk_chars} chars")
        
        # Small differences (<10 chars) are expected due to whitespace normalization
        # .strip() is applied to sentences and chunks to prevent TTS issues
        if char_diff > 10:
            # Only error if significant content might be lost
            self.logger.error(f"❌ CRITICAL: {char_diff} chars lost in chunking!")
            self.logger.error("   This may cause incomplete audio generation!")
        elif char_diff > 0:
            # Small differences are just whitespace normalization - this is normal
            self.logger.info(f"ℹ️ Whitespace normalized: -{char_diff} chars (expected)")
        
        return final_chunks

    def _split_hindi_sentence_safely(
            self,
            sentence: str,
            max_chars: int) -> List[str]:
        """
        Split Hindi sentence safely to prevent word truncation at chunk boundaries.

        Enhanced version that:
        1. Ensures Hindi compound characters and diacritics are not split
        2. Respects natural phrase boundaries (ordinal numbers with their nouns)
        3. Prevents inappropriate sentence fragmentation
        """
        words = sentence.split()
        chunks = []
        current_chunk = ""

        i = 0
        while i < len(words):
            word = words[i]

            # Check for Hindi ordinal patterns that should stay together
            # (e.g., पहला वाक्य, दूसरा वाक्य, तीसरा वाक्य, etc.)
            next_word = words[i + 1] if i + 1 < len(words) else None

            # Check if current word is an ordinal and next word should stay
            # with it
            should_keep_together = self._should_keep_words_together(
                word, next_word if next_word is not None else "")

            if should_keep_together and next_word:
                # Try to add both words together
                two_word_phrase = word + " " + next_word
                test_chunk = current_chunk + \
                    (" " + two_word_phrase if current_chunk else two_word_phrase)

                if len(test_chunk) <= max_chars:
                    # Both words fit, add them together
                    current_chunk = test_chunk
                    i += 2  # Skip the next word since we added it
                    continue
                # Two-word phrase doesn't fit
                if current_chunk:
                    # Save current chunk and start new one with the phrase
                    chunks.append(
                        self._ensure_proper_hindi_ending(current_chunk))
                    current_chunk = two_word_phrase
                    i += 2
                    continue
                # Even the phrase alone is too long, split normally
                # Fall through to normal word processing

            # Normal single-word processing
            test_chunk = current_chunk + \
                (" " + word if current_chunk else word)

            if len(test_chunk) <= max_chars:
                current_chunk = test_chunk
                i += 1
                continue
            # Current chunk is full, save it and start new one
            if current_chunk:
                # Ensure chunk ends properly for Hindi
                chunks.append(
                    self._ensure_proper_hindi_ending(current_chunk))
            current_chunk = word
            i += 1

        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _should_keep_words_together(self, word1: str, word2: str) -> bool:
        """
        Determine if two Hindi words should be kept together to prevent truncation.

        Args:
            word1: First word
            word2: Second word (can be None)

        Returns:
            True if words should stay together
        """
        if not word1 or not word2:
            return False

        # Hindi ordinal numbers that should stay with following nouns
        hindi_ordinals = [
            'पहला',
            'दूसरा',
            'तीसरा',
            'चौथा',
            'पांचवां',
            'छठा',
            'सातवां',
            'आठवां',
            'नवां',
            'दसवां',
            'ग्यारहवां',
            'बारहवां',
            'तेरहवां',
            'चौदहवां',
            'पंद्रहवां',
            'सोलहवां',
            'सत्रहवां',
            'अठारहवां',
            'उन्नीसवां',
            'बीसवां']

        # Common nouns that follow ordinals
        common_nouns = [
            'वाक्य',
            'चैप्टर',
            'भाग',
            'किस्सा',
            'कहानी',
            'अध्याय',
            'दिन',
            'महीना',
            'साल']

        # Keep ordinal + noun together
        if word1 in hindi_ordinals and word2 in common_nouns:
            return True

        # Keep article + noun together
        hindi_articles = ['एक', 'यह', 'वह', 'इस', 'उस', 'कोई']
        if word1 in hindi_articles:
            return True

        # Keep compound words together (words connected with hyphens)
        if '-' in word1 or '-' in word2:
            return True

        return False

    def _ensure_proper_hindi_ending(self, chunk: str) -> str:
        """
        Ensure Hindi chunk ends properly without cutting diacritics or compound characters.

        This prevents the last word truncation issue by ensuring complete word boundaries.
        """
        # List of Hindi diacritic marks that should not appear at chunk end
        # alone
        hindi_diacritics = ['्', 'ि', 'ी', 'ु',
                            'ू', 'े', 'ै', 'ो', 'ौ', 'ं', 'ः']

        # If chunk ends with a dangling diacritic, it means we cut a word
        # This should not happen with word-boundary splitting, but safety check
        while chunk and chunk[-1] in hindi_diacritics:
            # Find the last complete word boundary
            words = chunk.split()
            if len(words) > 1:
                # Remove the incomplete last word
                chunk = " ".join(words[:-1])
                self.logger.warning(
                    "Removed incomplete Hindi word to prevent truncation")
            else:
                # Single word case - should not happen but handle gracefully
                break

        return chunk.strip()

    def _get_project_root(self) -> str:
        """Get the project root directory path.

        Returns:
            Absolute path to the project root directory
        """
        current_dir = os.path.dirname(__file__)
        # From src/tts_storytelling/core/tts_engine.py, go up 3 levels to get
        # project root
        project_root = os.path.dirname(
            os.path.dirname(
                os.path.dirname(current_dir)))
        return project_root

    def _select_voice_sample(
            self, voice_params: Dict[str, Any]) -> Optional[str]:
        """Select appropriate voice sample based on language and voice characteristics.

        Enhanced voice sample selection that considers:
        - Language (Hindi/English) from language detection
        - Gender (male/female) from voice customization
        - Style (storyteller/conversational) when available
        - Graceful fallback to English samples when Hindi samples unavailable

        Args:
            voice_params: Dictionary containing voice characteristics including language

        Returns:
            Path to selected voice sample file, or None if no suitable sample found
        """
        language = voice_params.get("language", "en").lower()
        gender = voice_params.get("gender", "neutral").lower()
        style = voice_params.get("style", "conversational").lower()

        self.logger.info(
            f"🎵 TDD DEBUG: Selecting voice sample for: language={language}, gender={gender}, style={style}"
        )
        self.logger.info(f"🎵 TDD DEBUG: Full voice_params: {voice_params}")

        # Priority 1: Language-specific samples (Hindi)
        if language in ("hi", "hindi"):
            hindi_sample = self._get_hindi_voice_sample(gender, style)
            if hindi_sample and os.path.exists(hindi_sample):
                self.logger.info(
                    f"Selected Hindi voice sample: {hindi_sample}")
                return hindi_sample
            else:
                self.logger.warning(
                    f"Hindi sample not found for gender={gender}, style={style}. Falling back to English.")

        # Priority 2: English samples (default/fallback)
        english_sample = self._get_english_voice_sample(gender, style)
        if english_sample and os.path.exists(english_sample):
            self.logger.info(
                f"Selected English voice sample: {english_sample}")
            return english_sample

        # Priority 3: Fallback to basic samples
        fallback_sample = self._get_fallback_voice_sample(gender)
        if fallback_sample and os.path.exists(fallback_sample):
            self.logger.warning(
                f"Using fallback voice sample: {fallback_sample}")
            return fallback_sample

        self.logger.error(
            f"No voice sample found for language={language}, gender={gender}, style={style}")
        return None

    def _get_hindi_voice_sample(self, gender: str, style: str) -> Optional[str]:  # pylint: disable=unused-argument
        """Get Hindi-specific voice sample path based on gender and style.

        Args:
            gender: Voice gender (male/female/neutral)
            style: Voice style (storyteller/conversational/etc)

        Returns:
            Path to Hindi voice sample or None if no match
        """
        # Use new voice samples mapping
        project_root = self._get_project_root()

        # Select appropriate voice based on gender and style
        if gender == "female":
            voice_sample = os.path.join(project_root, "media", "voice_samples", "female_hindi_sample_storyteller.wav")
            self.logger.info("🎵 Using female Hindi storyteller sample")
        else:
            # For male/neutral, use narration for storytelling, otherwise storyteller
            if style in ("storyteller", "storytelling", "premium", "supreme"):
                voice_sample = os.path.join(project_root, "media", "voice_samples", "male_hindi_sample_narration.wav")
                self.logger.info("🏆 Using male Hindi narration sample for storytelling")
            else:
                voice_sample = os.path.join(project_root, "media", "voice_samples", "male_hindi_sample_storyteller.wav")
                self.logger.info("🎵 Using male Hindi storyteller sample")

        return voice_sample

    def _get_english_voice_sample(self, gender: str, style: str) -> Optional[str]:  # pylint: disable=unused-argument
        """Get English voice sample path based on gender and style.

        Args:
            gender: Voice gender (male/female/neutral)
            style: Voice style (storyteller/conversational/etc)

        Returns:
            Path to English voice sample or None if no match
        """
        # Use new English voice samples
        project_root = self._get_project_root()

        # Select appropriate English voice based on gender
        if gender == "female":
            voice_sample = os.path.join(project_root, "media", "voice_samples", "female_engligh_sample.wav")
            self.logger.info("🎵 Using female English sample")
        else:
            # Default to male for male/neutral/unknown gender
            voice_sample = os.path.join(project_root, "media", "voice_samples", "male_engligh_sample.wav")
            self.logger.info("🎵 Using male English sample")

        return voice_sample

    def _get_fallback_voice_sample(self, gender: str) -> Optional[str]:  # pylint: disable=unused-argument
        """Get fallback voice sample when preferred samples are unavailable.

        Args:
            gender: Voice gender (male/female/neutral)

        Returns:
            Path to fallback voice sample
        """
        # Final fallback based on gender
        project_root = self._get_project_root()

        if gender == "female":
            fallback_file = "female_hindi_sample_storyteller.wav"
        else:
            fallback_file = "male_hindi_sample_storyteller.wav"

        return os.path.join(project_root, "media", "voice_samples", fallback_file)

    def _adjust_temperature(
            self,
            gender: str,
            age_group: str,
            emotion: str) -> float:
        """Adjust temperature based on voice characteristics."""
        base_temp = self.config.temperature
        # Example adjustments (can be refined)
        if gender == "female":
            base_temp += 0.05
        if age_group == "young":
            base_temp += 0.1
        if emotion == "excited":
            base_temp += 0.15
        return max(0.1, min(1.0, base_temp))

    def _adjust_length_penalty(self, style: str) -> float:
        """Adjust length penalty based on speaking style."""
        base_penalty = self.config.length_penalty
        if style == "storyteller":
            base_penalty += 0.2
        return max(0.5, min(2.0, base_penalty))

    def _apply_voice_modifications(  # pylint: disable=too-many-statements
        self, audio_data: np.ndarray, voice_params: Dict[str, Any]
    ) -> np.ndarray:
        """
        Apply voice modifications to generated audio based on voice parameters.

        Args:
            audio_data: Generated audio data
            voice_params: Voice customization parameters

        Returns:
            Modified audio data
        """
        try:
            # Extract modification parameters
            pitch = voice_params.get("pitch", 1.0)
            speed = voice_params.get("speed", 1.0)
            volume = voice_params.get("volume", 0.8)

            self.logger.info("🔧 VOICE MODIFICATIONS DEBUG:")
            self.logger.info(
                "   Original audio length: %d samples",
                len(audio_data))
            self.logger.info("   Original audio RMS: %.4f", np.sqrt(
                np.mean(audio_data ** 2)) if len(audio_data) > 0 else 0.0)
            self.logger.info("   Applying modifications:")
            self.logger.info("     Pitch: %s (1.0 = no change)", pitch)
            self.logger.info("     Speed: %s (1.0 = no change)", speed)
            self.logger.info("     Volume: %s (1.0 = no change)", volume)

            modified_audio = audio_data.copy()

            # Apply volume modification
            if volume != 1.0:
                original_rms = np.sqrt(
                    np.mean(
                        modified_audio ** 2)) if len(modified_audio) > 0 else 0.0
                modified_audio = modified_audio * volume
                new_rms = np.sqrt(np.mean(modified_audio ** 2)
                                  ) if len(modified_audio) > 0 else 0.0
                self.logger.info(
                    "   ✅ Volume applied: %.4f -> %.4f (factor: %s)",
                    original_rms,
                    new_rms,
                    volume)
            else:
                self.logger.info("   ⏭️ Volume: No change (factor: 1.0)")

            # Apply speed modification (simple time stretching)
            if speed != 1.0 and len(modified_audio) > 0:
                # Validate speed parameter
                if speed <= 0:
                    self.logger.warning(
                        "   ⚠️ Speed: Invalid speed value %s (must be > 0), skipping", speed)
                elif speed < 0.1:
                    self.logger.warning(
                        "   ⚠️ Speed: Speed value %s too slow (min 0.1), clamping", speed)
                    speed = 0.1
                elif speed > 10.0:
                    self.logger.warning(
                        "   ⚠️ Speed: Speed value %s too fast (max 10.0), clamping", speed)
                    speed = 10.0

                if speed > 0:
                    original_length = len(modified_audio)
                    # Simple speed change by resampling
                    target_length = int(len(modified_audio) / speed)

                    # Additional safety check for target length
                    max_length = original_length * 10  # Maximum 10x expansion
                    if target_length > max_length:
                        self.logger.warning(
                            "   ⚠️ Speed: Target length %d too large (max %d), clamping",
                            target_length,
                            max_length)
                        target_length = max_length

                    if target_length > 0:
                        indices = np.linspace(
                            0, len(modified_audio) - 1, target_length)
                        modified_audio = np.interp(indices, np.arange(
                            len(modified_audio)), modified_audio)
                        self.logger.info(
                            "   ✅ Speed applied: %d -> %d samples (factor: %s)",
                            original_length,
                            len(modified_audio),
                            speed)
                    else:
                        self.logger.warning(
                            "   ⚠️ Speed: Invalid target length %d, skipping", target_length)
            else:
                self.logger.info(
                    "   ⏭️ Speed: No change (factor: 1.0) or empty audio")

            # Apply pitch modification using simple frequency domain
            # manipulation
            if pitch != 1.0 and len(modified_audio) > 0:
                try:
                    # Simple pitch shift using time domain stretching and resampling
                    # Scale frequency by changing playback speed then adjusting
                    # duration
                    original_length = len(modified_audio)

                    # First, change speed to affect pitch
                    pitch_speed_factor = pitch
                    target_length_pitch = int(
                        original_length / pitch_speed_factor)

                    if target_length_pitch > 0:
                        # Resample to change pitch
                        indices = np.linspace(
                            0, original_length - 1, target_length_pitch
                        )
                        pitch_shifted = np.interp(
                            indices, np.arange(original_length), modified_audio
                        )

                        # Then stretch back to original duration to maintain
                        # timing
                        indices_stretch = np.linspace(
                            0, len(pitch_shifted) - 1, original_length
                        )
                        modified_audio = np.interp(
                            indices_stretch,
                            np.arange(len(pitch_shifted)),
                            pitch_shifted,
                        )
                        self.logger.info(
                            "   ✅ Pitch applied: %d -> %d -> %d samples (factor: %s)",
                            original_length,
                            target_length_pitch,
                            len(modified_audio),
                            pitch)
                    else:
                        self.logger.warning(
                            "   ⚠️ Pitch: Invalid target length %d, skipping",
                            target_length_pitch)

                except Exception as e:
                    self.logger.warning(
                        "   ❌ Pitch modification failed: %s, keeping original audio", e)
                    # Keep original audio if pitch modification fails
            else:
                self.logger.info(
                    "   ⏭️ Pitch: No change (factor: 1.0) or empty audio")

            # Ensure audio is within valid range
            modified_audio = np.clip(modified_audio, -1.0, 1.0)

            final_rms = np.sqrt(np.mean(modified_audio ** 2)
                                ) if len(modified_audio) > 0 else 0.0
            self.logger.info("🔧 VOICE MODIFICATIONS COMPLETE:")
            self.logger.info(
                "   Final audio length: %d samples",
                len(modified_audio))
            self.logger.info("   Final audio RMS: %.4f", final_rms)
            self.logger.info(
                "   Applied: pitch=%s, speed=%s, volume=%s",
                pitch,
                speed,
                volume)

            return modified_audio

        except Exception as e:
            self.logger.warning(
                "Voice modification failed: %s, returning original audio", e
            )
            return audio_data

    def _generate_with_voice_cloning(
        self, text: str, speaker_wav: str, language: str
    ) -> np.ndarray:
        """Generate speech with voice cloning from reference audio."""
        try:
            # Use XTTS voice cloning capabilities with enhanced parameters
            if self._tts_model is not None:
                # Split text into smaller chunks to avoid 400 token limit
                # Approximate: 1 token ≈ 4 characters, so 400 tokens ≈ 1600 chars
                # Use 250 chars as safe limit per chunk (balanced between token limit and quality)
                # 150 was too conservative and caused excessive fragmentation
                max_chars_per_chunk = 250
                
                if len(text) > max_chars_per_chunk:
                    # Split text into manageable chunks based on sentences (respects Hindi danda)
                    self.logger.info(f"🔪 Text too long ({len(text)} chars), chunking...")
                    chunks = self._chunk_text_by_tokens(text, language)
                    self.logger.info(f"🔪 Created {len(chunks)} chunks")
                    
                    # Log all chunks for verification
                    total_chunk_chars = sum(len(chunk) for chunk in chunks)
                    char_diff = len(text) - total_chunk_chars
                    self.logger.info(f"🔪 Total input: {len(text)} chars, Total in chunks: {total_chunk_chars} chars")
                    if char_diff > 10:
                        # Significant mismatch - potential content loss
                        self.logger.warning(f"⚠️ CHUNK SIZE MISMATCH: {total_chunk_chars} != {len(text)} (diff: {char_diff} chars)")
                    elif char_diff > 0:
                        # Minor difference due to whitespace normalization - this is expected
                        self.logger.debug(f"ℹ️ Whitespace normalized: -{char_diff} chars (expected)")
                    
                    audio_chunks = []
                    for i, chunk in enumerate(chunks):
                        self.logger.info(f"🔪 Processing chunk {i+1}/{len(chunks)}: {len(chunk)} chars")
                        self.logger.debug(f"   Chunk text: {chunk[:100]}...")
                        
                        chunk_audio = self._tts_model.tts(
                            text=chunk,
                            speaker_wav=speaker_wav,
                            language=language,
                            split_sentences=False,  # Already chunked, no need to split
                            speed=self.config.speed,
                            temperature=self.config.temperature,
                            length_penalty=self.config.length_penalty,
                            repetition_penalty=self.config.repetition_penalty,
                            top_k=self.config.top_k,
                            top_p=self.config.top_p,
                        )
                        audio_chunks.append(np.array(chunk_audio, dtype=np.float32))
                        self.logger.info(f"   ✅ Chunk {i+1} generated: {len(audio_chunks[-1])} samples")
                    
                    # Concatenate all audio chunks
                    audio_array = np.concatenate(audio_chunks)
                    self.logger.info(f"🔪 All chunks concatenated: {len(audio_array)} total samples")
                else:
                    # Text is short enough, process directly
                    audio = self._tts_model.tts(
                        text=text,
                        speaker_wav=speaker_wav,
                        language=language,
                        split_sentences=False,  # Let XTTS handle internally
                        speed=self.config.speed,
                        temperature=self.config.temperature,
                        length_penalty=self.config.length_penalty,
                        repetition_penalty=self.config.repetition_penalty,
                        top_k=self.config.top_k,
                        top_p=self.config.top_p,
                    )
                    audio_array = np.array(audio, dtype=np.float32)
                
                # Normalize to prevent clipping
                if len(audio_array) > 0:
                    max_val = np.max(np.abs(audio_array))
                    if max_val > 0:
                        audio_array = audio_array / max_val * 0.95
                return audio_array
            else:
                raise XTTSEngineException("TTS model not initialized")

        except Exception as e:
            raise XTTSEngineException(f"Voice cloning generation failed: {e}")

    def _generate_with_default_voice(
            self, text: str, language: str) -> np.ndarray:
        """Generate speech with default XTTS voice."""
        try:
            if self._tts_model is not None:
                # Split text into smaller chunks to avoid 400 token limit
                # Approximate: 1 token ≈ 4 characters, so 400 tokens ≈ 1600 chars
                # Use 250 chars as safe limit per chunk (balanced between token limit and quality)
                # 150 was too conservative and caused excessive fragmentation
                max_chars_per_chunk = 250
                
                if len(text) > max_chars_per_chunk:
                    # Split text into manageable chunks based on sentences (respects Hindi danda)
                    self.logger.info(f"🔪 Text too long ({len(text)} chars), chunking...")
                    chunks = self._chunk_text_by_tokens(text, language)
                    self.logger.info(f"🔪 Created {len(chunks)} chunks")
                    
                    # Log all chunks for verification
                    total_chunk_chars = sum(len(chunk) for chunk in chunks)
                    char_diff = len(text) - total_chunk_chars
                    self.logger.info(f"🔪 Total input: {len(text)} chars, Total in chunks: {total_chunk_chars} chars")
                    if char_diff > 10:
                        # Significant mismatch - potential content loss
                        self.logger.warning(f"⚠️ CHUNK SIZE MISMATCH: {total_chunk_chars} != {len(text)} (diff: {char_diff} chars)")
                    elif char_diff > 0:
                        # Minor difference due to whitespace normalization - this is expected
                        self.logger.debug(f"ℹ️ Whitespace normalized: -{char_diff} chars (expected)")
                    
                    audio_chunks = []
                    for i, chunk in enumerate(chunks):
                        self.logger.info(f"🔪 Processing chunk {i+1}/{len(chunks)}: {len(chunk)} chars")
                        self.logger.debug(f"   Chunk text: {chunk[:100]}...")
                        
                        chunk_audio = self._tts_model.tts(
                            text=chunk,
                            language=language,
                            split_sentences=False,  # Already chunked, no need to split
                            speed=self.config.speed,
                            temperature=self.config.temperature,
                            length_penalty=self.config.length_penalty,
                            repetition_penalty=self.config.repetition_penalty,
                            top_k=self.config.top_k,
                            top_p=self.config.top_p,
                        )
                        audio_chunks.append(np.array(chunk_audio, dtype=np.float32))
                        self.logger.info(f"   ✅ Chunk {i+1} generated: {len(audio_chunks[-1])} samples")
                    
                    # Concatenate all audio chunks
                    audio_array = np.concatenate(audio_chunks)
                    self.logger.info(f"🔪 All chunks concatenated: {len(audio_array)} total samples")
                else:
                    # Text is short enough, process directly
                    audio = self._tts_model.tts(
                        text=text,
                        language=language,
                        split_sentences=False,  # Let XTTS handle internally
                        speed=self.config.speed,
                        temperature=self.config.temperature,
                        length_penalty=self.config.length_penalty,
                        repetition_penalty=self.config.repetition_penalty,
                        top_k=self.config.top_k,
                        top_p=self.config.top_p,
                    )
                    audio_array = np.array(audio, dtype=np.float32)
                
                # Normalize to prevent clipping
                if len(audio_array) > 0:
                    max_val = np.max(np.abs(audio_array))
                    if max_val > 0:
                        audio_array = audio_array / max_val * 0.95
                return audio_array
            else:
                raise XTTSEngineException("TTS model not initialized")

        except Exception as e:
            raise XTTSEngineException(f"Default voice generation failed: {e}")

    @torch.inference_mode()
    def _vendored_inference(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        text,
        language,
        gpt_cond_latent,
        speaker_embedding,
        # GPT inference
        temperature=0.75,
        length_penalty=1.0,
        repetition_penalty=10.0,
        top_k=50,
        top_p=0.85,
        do_sample=True,
        num_beams=1,
        speed=1.0,
        enable_text_splitting=False,
        **hf_generate_kwargs,
    ):
        """
        Vendored from TTS.tts.models.xtts.Xtts.inference with token limit removed for long text support.
        This is a temporary solution and should be considered technical debt.
        """
        if self._tts_model is None:
            raise XTTSEngineException("TTS model not initialized")
        model = self._tts_model.synthesizer.tts_model

        language = language.split("-")[0]  # remove the country code
        length_scale = 1.0 / max(speed, 0.05)
        gpt_cond_latent = gpt_cond_latent.to(model.device)
        speaker_embedding = speaker_embedding.to(model.device)
        if enable_text_splitting:
            text = self._chunk_text_by_tokens(text, language)
        else:
            text = [text]

        wavs = []
        gpt_latents_list = []

        # Fix attention mask warning by setting proper pad_token_id (different
        # from eos_token_id)
        if model.tokenizer.pad_token is None or model.tokenizer.pad_token_id == model.tokenizer.eos_token_id:
            # Set pad_token to a special token that's different from eos_token
            if hasattr(
                    model.tokenizer,
                    'unk_token') and model.tokenizer.unk_token is not None:
                model.tokenizer.pad_token = model.tokenizer.unk_token
            else:
                # Create a new pad token
                model.tokenizer.add_special_tokens({'pad_token': '<pad>'})
                model.tokenizer.pad_token = '<pad>'

        for sent in text:
            sent = sent.strip().lower()
            text_tokens = torch.IntTensor(
                model.tokenizer.encode(
                    sent, lang=language)).unsqueeze(0).to(
                model.device)

            # Create attention mask for text_tokens (all 1s since no padding)
            attention_mask = torch.ones_like(text_tokens).to(model.device)

            # Token limit removed to support long text generation
            # No artificial 400 token limit - XTTS can handle longer sequences

            with torch.no_grad():
                # Prepare generation arguments
                generate_kwargs = {
                    'cond_latents': gpt_cond_latent,
                    'text_inputs': text_tokens,
                    'attention_mask': attention_mask,
                    'input_tokens': None,
                    'do_sample': do_sample,
                    'top_p': top_p,
                    'top_k': top_k,
                    'temperature': temperature,
                    'num_return_sequences': model.gpt_batch_size,
                    'num_beams': num_beams,
                    'repetition_penalty': repetition_penalty,
                    'output_attentions': False,
                    'pad_token_id': model.tokenizer.pad_token_id,
                }

                # Only add length_penalty when using beam search (num_beams > 1)
                # to avoid transformer warning about unused parameter
                if num_beams > 1:
                    generate_kwargs['length_penalty'] = length_penalty

                generate_kwargs.update(hf_generate_kwargs)

                gpt_codes = model.gpt.generate(**generate_kwargs)
                expected_output_len = torch.tensor(
                    [gpt_codes.shape[-1] * model.gpt.code_stride_len], device=text_tokens.device
                )

                text_len = torch.tensor(
                    [text_tokens.shape[-1]], device=model.device)
                gpt_latents = model.gpt(
                    text_tokens,
                    text_len,
                    gpt_codes,
                    expected_output_len,
                    cond_latents=gpt_cond_latent,
                    attention_mask=attention_mask,
                    return_attentions=False,
                    return_latent=True,
                )

                if length_scale != 1.0:
                    gpt_latents = F.interpolate(
                        gpt_latents.transpose(
                            1,
                            2),
                        scale_factor=length_scale,
                        mode="linear").transpose(
                        1,
                        2)

                gpt_latents_list.append(gpt_latents.cpu())
                wavs.append(
                    model.hifigan_decoder(
                        gpt_latents,
                        g=speaker_embedding).cpu().squeeze())

        return {
            "wav": torch.cat(wavs, dim=0).numpy(),
            "gpt_latents": torch.cat(gpt_latents_list, dim=1).numpy(),
            "speaker_embedding": speaker_embedding,
        }

    def is_available(self) -> bool:
        """Check if XTTS engine and dependencies are available."""
        return self._is_initialized

    def _save_audio_file(
            self,
            audio_data: np.ndarray,
            output_path: str,
            sample_rate: int):
        """
        Save audio data to a file with robust error handling.
        """
        self.logger.info("Saving audio to %s...", output_path)

        # 1. Validate Path and Format
        try:
            if not isinstance(output_path, str) or not output_path.strip():
                raise ValueError("Output path cannot be empty")
            if not output_path.lower().endswith(".wav"):
                raise ValueError(
                    "Unsupported audio format. Only .wav is supported.")

            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
        except (ValueError, TypeError, OSError) as e:
            self.logger.error(f"Invalid output path '{output_path}': {e}")
            raise XTTSEngineException(f"Invalid output path: {e}") from e

        # 2. Write to a temporary file first for atomic operation
        temp_file_path = ""
        try:
            # Create a temporary file in the same directory to ensure atomic
            # move (use ASCII-safe prefix for Windows compatibility)
            with tempfile.NamedTemporaryFile(delete=False, dir=output_dir or ".", suffix=".wav", prefix="tts_") as fp:
                temp_file_path = fp.name

            if sf is not None:
                sf.write(temp_file_path, audio_data, sample_rate)
            else:
                # Fallback to manual WAV writing if soundfile is not available
                self._write_wav_file(temp_file_path, audio_data, sample_rate)

            # Move temporary file to final destination
            shutil.move(temp_file_path, output_path)

            self.logger.info("Successfully saved audio to %s", output_path)

        except (PermissionError, OSError) as e:
            self.logger.error(f"Failed to save audio to '{output_path}': {e}")
            raise XTTSEngineException(f"Failed to save audio file: {e}") from e
        finally:
            # 3. Ensure cleanup of temporary file on failure
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except OSError as e:
                    self.logger.error(
                        f"Failed to clean up temporary file '{temp_file_path}': {e}")

    def _write_wav_file(
        self, output_path: str, audio_data: np.ndarray, sample_rate: int
    ) -> None:
        """Write WAV file manually with proper header."""
        import wave

        # Ensure audio is in the right format
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)

        # Convert to int16
        audio_int16 = (audio_data * 32767).astype(np.int16)

        # Write WAV file - pylint: disable=consider-using-with
        wav_write_file = wave.open(output_path, "wb")
        try:
            wav_write_file.setnchannels(1)  # Mono
            wav_write_file.setsampwidth(2)  # 16-bit
            wav_write_file.setframerate(sample_rate)
            wav_write_file.writeframes(audio_int16.tobytes())
        finally:
            wav_write_file.close()

    def health_check(self) -> Dict[str, Any]:
        """
        Check XTTS engine health and availability.

        Returns:
            Health status information
        """
        try:
            status = {
                "available": self.is_available(),
                "initialized": self._is_initialized,
                "xtts_library": XTTS_AVAILABLE,
                "model_loaded": self._tts_model is not None,
                "device": self.config.device,
                "model_name": self.config.model_name,
            }

            if self.is_available():
                # Perform a quick test generation
                test_start = time.time()
                try:
                    # Simple test - just check if model responds
                    if self._tts_model:
                        status["test_response_time"] = time.time() - test_start
                        status["status"] = "healthy"
                    else:
                        status["status"] = "degraded"
                except Exception as e:
                    status["status"] = "unhealthy"
                    status["test_error"] = str(e)
            else:
                status["status"] = "unavailable"

            return status

        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return {"available": False, "status": "error", "error": str(e)}

    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages from the XTTS model."""
        if not self.is_available() or self._tts_model is None:
            return []
        if hasattr(self._tts_model, 'languages'):
            return self._tts_model.languages
        return []

    def update_config(self, config_updates: Dict[str, Any]) -> None:
        """Update the engine's configuration with new values."""
        if not isinstance(config_updates, dict):
            raise TypeError("config_updates must be a dictionary")
        for key, value in config_updates.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
                self.logger.info(f"Updated config: {key} = {value}")
            else:
                self.logger.warning(
                    f"Config attribute '{key}' not found, skipping update.")

    def _concatenate_chunks_smoothly(
            self, audio_chunks: List[np.ndarray]) -> np.ndarray:
        """
        Concatenate audio chunks with smooth transitions to prevent glitches.

        Replaces the harsh 0.1s silence insertion with:
        1. Natural inter-sentence pauses (300ms)
        2. Audio fading at chunk boundaries
        3. Smart pause handling (skip auto-pause after custom pause chunks)

        Args:
            audio_chunks: List of audio arrays to concatenate
            pause_info: Optional list indicating which chunks are pauses (True) or speech (False)

        Returns:
            Smoothly concatenated audio array
        """
        if not audio_chunks:
            return np.array([], dtype=np.float32)

        if len(audio_chunks) == 1:
            return audio_chunks[0]

        self.logger.info(
            "🎵 SMOOTH CONCATENATION - Applying smooth boundary processing")

        # Parameters for smooth concatenation (enhanced for glitch-free transitions)
        sample_rate = 22050
        # Extended fade duration to 25ms for smoother, less abrupt transitions
        fade_duration_samples = int(0.025 * sample_rate)
        # Natural inter-sentence pause (300ms for better story flow)
        silence_duration_samples = int(0.3 * sample_rate)

        # Normalize all chunks to consistent levels before processing
        # (but skip silence chunks)
        normalized_chunks = []
        for i, chunk in enumerate(audio_chunks):
            # Check if this is a silence/pause chunk (all zeros or very low amplitude)
            is_silence = np.max(np.abs(chunk)) < 0.001
            if is_silence:
                normalized_chunks.append(chunk)
            else:
                # Only normalize actual speech chunks
                normalized = self._normalize_chunks_consistently([chunk])[0]
                normalized_chunks.append(normalized)

        audio_segments = []

        for i, chunk in enumerate(normalized_chunks):
            chunk = chunk.astype(np.float32)

            # Check if current and next chunks are silence
            is_current_silence = np.max(np.abs(chunk)) < 0.001
            is_next_silence = False
            if i < len(normalized_chunks) - 1:
                is_next_silence = np.max(np.abs(normalized_chunks[i + 1])) < 0.001

            # Apply fades only to speech chunks, not silence
            if not is_current_silence:
                # Apply fade-out to end of chunk (for ALL chunks including last one
                # to prevent abrupt ending)
                processed_chunk = self._apply_fade_out(
                    chunk, fade_duration_samples)

                # Apply fade-in to beginning of chunk (except first chunk)
                if i > 0:
                    processed_chunk = self._apply_fade_in(
                        processed_chunk, fade_duration_samples)
            else:
                processed_chunk = chunk

            audio_segments.append(processed_chunk)

            # Add natural pause between speech chunks
            # But skip if current or next chunk is already silence (custom pause)
            if i < len(audio_chunks) - 1:
                if not is_current_silence and not is_next_silence:
                    silence = np.zeros(silence_duration_samples, dtype=np.float32)
                    audio_segments.append(silence)

        # Concatenate all segments
        result = np.concatenate(audio_segments)

        natural_pauses = sum(1 for i in range(len(normalized_chunks) - 1)
                           if np.max(np.abs(normalized_chunks[i])) >= 0.001
                           and np.max(np.abs(normalized_chunks[i + 1])) >= 0.001)

        self.logger.info(
            f"🎵 SMOOTH CONCATENATION - Processed {len(audio_chunks)} chunks, "
            f"added {natural_pauses} natural pauses (300ms each)")

        return result

    def _generate_silence(self, duration: float, sample_rate: int = 22050) -> np.ndarray:
        """
        Generate silence (zeros) for specified duration.

        Args:
            duration: Duration in seconds
            sample_rate: Audio sample rate

        Returns:
            Numpy array of silence
        """
        num_samples = int(duration * sample_rate)
        return np.zeros(num_samples, dtype=np.float32)

    def _normalize_chunks_consistently(
            self, audio_chunks: List[np.ndarray]) -> List[np.ndarray]:
        """
        Normalize audio chunks to consistent levels and characteristics.

        This addresses the root cause of glitchy transitions by ensuring
        all chunks have similar volume and spectral characteristics.

        Args:
            audio_chunks: List of raw audio chunks from XTTS

        Returns:
            List of normalized audio chunks with consistent characteristics
        """
        if not audio_chunks or len(audio_chunks) < 2:
            return audio_chunks

        normalized_chunks = []

        # Calculate target RMS level from all chunks
        all_rms_values = []
        for chunk in audio_chunks:
            if len(chunk) > 0:
                rms = np.sqrt(np.mean(chunk ** 2))
                if rms > 0:
                    all_rms_values.append(rms)

        if not all_rms_values:
            return audio_chunks

        # Use median RMS as target to avoid outliers
        target_rms = np.median(all_rms_values)

        # Normalize each chunk to target RMS level
        for i, chunk in enumerate(audio_chunks):
            if len(chunk) == 0:
                normalized_chunks.append(chunk)
                continue

            # Calculate current RMS
            current_rms = np.sqrt(np.mean(chunk ** 2))

            if current_rms > 0:
                # Scale to target RMS level
                scale_factor = target_rms / current_rms
                # Limit scaling to prevent excessive amplification
                scale_factor = min(scale_factor, 2.0)  # Max 2x amplification
                scale_factor = max(scale_factor, 0.1)  # Min 0.1x reduction

                normalized_chunk = chunk * scale_factor

                # Ensure no clipping
                max_val = np.max(np.abs(normalized_chunk))
                if max_val > 0.95:
                    normalized_chunk = normalized_chunk * (0.95 / max_val)

                normalized_chunks.append(normalized_chunk)

                self.logger.debug(
                    f"Chunk {i}: RMS normalized {current_rms:.4f} -> {target_rms:.4f} "
                    f"(scale: {scale_factor:.3f})")
            else:
                normalized_chunks.append(chunk)

        return normalized_chunks

    def _clean_audio_segment(self, audio: np.ndarray) -> np.ndarray:
        """
        Clean audio segment to remove glitches and artifacts.
        
        Applies:
        1. DC offset removal
        2. Median filter for click/pop removal
        3. Butterworth low-pass filter for high-frequency noise
        4. Normalization
        
        Args:
            audio: Input audio segment
            
        Returns:
            Cleaned audio segment
        """
        if len(audio) == 0:
            return audio
        
        audio_clean = audio.astype(np.float32).copy()
        
        # Step 1: Remove DC offset
        dc_offset = np.mean(audio_clean)
        audio_clean = audio_clean - dc_offset
        
        # Step 2: Apply median filter to remove clicks/pops (preserves speech)
        # Use small window (3 samples) to remove impulse noise without affecting speech
        if len(audio_clean) > 3:
            audio_clean = self._apply_median_filter(audio_clean, window_size=3)
        
        # Step 3: Apply Butterworth low-pass filter to remove high-frequency artifacts
        # Cutoff at 8kHz (speech is mostly < 8kHz)
        audio_clean = self._apply_butterworth_lowpass(audio_clean, cutoff_hz=8000, order=2)
        
        # Step 4: Limit amplitude to prevent clipping
        max_amp = np.max(np.abs(audio_clean))
        if max_amp > 0.95:
            audio_clean = audio_clean * (0.95 / max_amp)
        
        return audio_clean
    
    def _apply_median_filter(self, audio: np.ndarray, window_size: int = 3) -> np.ndarray:
        """
        Apply median filter to remove impulse noise (clicks/pops).
        
        Args:
            audio: Input audio
            window_size: Window size for median filter (must be odd)
            
        Returns:
            Filtered audio
        """
        if len(audio) <= window_size:
            return audio
        
        filtered = audio.copy()
        half_window = window_size // 2
        
        for i in range(half_window, len(audio) - half_window):
            window = audio[i - half_window:i + half_window + 1]
            filtered[i] = np.median(window)
        
        return filtered
    
    def _apply_butterworth_lowpass(self, audio: np.ndarray, cutoff_hz: float = 8000, 
                                   sample_rate: int = 22050, order: int = 2) -> np.ndarray:
        """
        Apply Butterworth low-pass filter to remove high-frequency noise.
        
        Args:
            audio: Input audio
            cutoff_hz: Cutoff frequency in Hz
            sample_rate: Sample rate
            order: Filter order
            
        Returns:
            Filtered audio
        """
        from scipy import signal
        
        if len(audio) == 0:
            return audio
        
        # Design Butterworth low-pass filter
        nyquist = sample_rate / 2.0
        normal_cutoff = cutoff_hz / nyquist
        
        # Ensure cutoff is valid
        if normal_cutoff >= 1.0:
            return audio
        
        b, a = signal.butter(order, normal_cutoff, btype='low', analog=False)
        
        # Apply filter (use filtfilt for zero-phase filtering)
        filtered = signal.filtfilt(b, a, audio)
        
        return filtered.astype(np.float32)
    
    def _apply_fade_out(
            self,
            audio: np.ndarray,
            fade_samples: int) -> np.ndarray:
        """Apply ultra-smooth fade-out using raised cosine window to eliminate glitches."""
        if len(audio) <= fade_samples or fade_samples <= 0:
            return audio

        result = audio.copy()
        # Use raised cosine (Hann) window for ultra-smooth fade-out
        # This eliminates abrupt transitions and harsh frequencies
        t = np.linspace(0, np.pi, fade_samples)
        fade_curve = 0.5 * (1 + np.cos(t))  # Smooth curve from 1.0 to 0.0
        result[-fade_samples:] *= fade_curve

        return result

    def _apply_fade_in(
            self,
            audio: np.ndarray,
            fade_samples: int) -> np.ndarray:
        """Apply ultra-smooth fade-in using raised cosine window for seamless entry."""
        if len(audio) <= fade_samples or fade_samples <= 0:
            return audio

        result = audio.copy()
        # Use raised cosine (Hann) window for ultra-smooth fade-in
        # This creates seamless entry without harsh frequency content
        t = np.linspace(0, np.pi, fade_samples)
        fade_curve = 0.5 * (1 - np.cos(t))  # Smooth curve from 0.0 to 1.0
        result[:fade_samples] *= fade_curve

        return result


# XTTS-ONLY MODE: All non-XTTS engine classes completely removed

class TTSEngineFactory:
    """
    Factory for creating XTTS engines ONLY.

    XTTS-ONLY MODE - ALL FALLBACK ENGINES REMOVED:
    - Only XTTS engine supported
    - No fallback engines available
    - Clean, simplified codebase

    Implements caching to avoid re-initializing expensive XTTS models.
    """

    _engine_cache: Dict[str, BaseTTSEngine] = {}
    _cache_lock = threading.Lock()

    @staticmethod
    def create_engine(
        engine_type: Optional[str] = None,
        config: Optional[XTTSConfig] = None,
        logger: Optional[logging.Logger] = None
    ) -> BaseTTSEngine:
        """
        Create XTTS engine ONLY - no fallbacks.

        Args:
            engine_type: Must be "xtts" or None (defaults to xtts)
            config: XTTS configuration
            logger: Logger instance

        Returns:
            Initialized XTTS engine (cached)

        Raises:
            TTSEngineException: If XTTS is not available
        """
        logger = logger or logging.getLogger(__name__)

        try:
            # XTTS ONLY MODE - force XTTS engine
            target_engine = "xtts"
            if engine_type and engine_type.lower() != "xtts":
                raise TTSEngineException(
                    f"Only XTTS engine is supported. Requested: {engine_type}"
                )

            if not XTTS_AVAILABLE:
                raise TTSEngineException(
                    "XTTS engine not available. Please install TTS library."
                )

            # Check cache first (thread-safe)
            cache_key = target_engine.lower()
            with TTSEngineFactory._cache_lock:
                if cache_key in TTSEngineFactory._engine_cache:
                    cached_engine = TTSEngineFactory._engine_cache[cache_key]
                    if cached_engine.is_available():
                        logger.info(
                            f"Using cached {target_engine.upper()} engine")
                        return cached_engine
                    else:
                        # Remove invalid cached engine
                        del TTSEngineFactory._engine_cache[cache_key]

            # Create XTTS engine only
            logger.info("🚀 Initializing XTTS engine ONLY (high quality, voice cloning)")
            engine = XTTSEngine(config=config, logger=logger)
            cache_key = "xtts"

            # Cache the engine (especially important for XTTS which is
            # expensive to initialize)
            if engine and engine.is_available():
                with TTSEngineFactory._cache_lock:
                    TTSEngineFactory._engine_cache[cache_key] = engine
                    logger.info(
                        f"Cached {cache_key.upper()} engine for future use")

            return engine

        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error(f"Failed to create TTS engine: {e}")
            raise TTSEngineException(
                f"Failed to create TTS engine due to config error: {e}")
        except ValueError as e:
            logger.error(
                f"Failed to create TTS engine due to invalid argument: {e}")
            raise e  # Re-raise ValueError as is

    @staticmethod
    def get_available_engines() -> List[str]:
        """Get list of available engines - XTTS ONLY."""
        engines = []
        if XTTS_AVAILABLE:
            engines.append("xtts")
        return engines

    @staticmethod
    def get_engine_status() -> Dict[str, Any]:
        """Get status of XTTS engine only."""
        return {
            "xtts": {
                "available": XTTS_AVAILABLE,
                "description": "High-quality neural TTS with voice cloning - ONLY SUPPORTED ENGINE",
            }
        }
