"""
Advanced TTS Engine - Superior Voice Quality and Language Support

This module provides high-quality text-to-speech functionality using
pyttsx3 and gTTS engines with excellent support for Hindi, English,
and other Indian languages.
"""

import logging
import os
import functools
from pathlib import Path
from typing import Optional, Dict, Any, List

# Try to import language detection
try:
    from langdetect import detect, DetectorFactory

    DetectorFactory.seed = 0  # For consistent results
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False

# Try to import Indian language support
try:
    from indicnlp import common  # pylint: disable=unused-import

    INDIC_NLP_AVAILABLE = True
except ImportError:
    INDIC_NLP_AVAILABLE = False

# Try to import audio processing
try:
    import soundfile as sf  # pylint: disable=unused-import
    import numpy as np  # pylint: disable=unused-import

    SOUNDFILE_AVAILABLE = True
    NUMPY_AVAILABLE = True
except ImportError:
    SOUNDFILE_AVAILABLE = False
    NUMPY_AVAILABLE = False

# TTS engines
try:
    import pyttsx3

    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    from gtts import gTTS

    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

# Try to import Coqui TTS
try:
    from TTS.api import TTS  # pylint: disable=import-error

    COQUI_TTS_AVAILABLE = True
except ImportError:
    COQUI_TTS_AVAILABLE = False

logger = logging.getLogger(__name__)

# Language mapping for Indian languages
INDIAN_LANGUAGES = {
    "hi": "hi",
    "en": "en",
    "bn": "bn",
    "te": "te",
    "mr": "mr",
    "ta": "ta",
    "gu": "gu",
    "kn": "kn",
    "ml": "ml",
    "pa": "pa",
    "ur": "ur",
    "sa": "sa",
    "hindi": "hi",
    "english": "en",
    "bengali": "bn",
    "telugu": "te",
    "marathi": "mr",
    "tamil": "ta",
    "gujarati": "gu",
    "kannada": "kn",
    "malayalam": "ml",
    "punjabi": "pa",
    "urdu": "ur",
    "sanskrit": "sa",
}

# Voice characteristics mapping for pyttsx3
VOICE_CHARACTERISTICS = {
    "female": {"rate": 200, "volume": 0.8, "voice_type": "female"},
    "male": {"rate": 200, "volume": 0.8, "voice_type": "male"},
    "elderly": {"rate": 150, "volume": 0.7, "voice_type": "male"},
    "young": {"rate": 250, "volume": 0.9, "voice_type": "female"},
    "mysterious": {"rate": 180, "volume": 0.6, "voice_type": "male"},
    "playful": {"rate": 220, "volume": 0.9, "voice_type": "female"},
}


class AdvancedTTSEngine:
    """
    Advanced Text-to-Speech Engine with superior voice quality.

    Features:
    - High-quality pyttsx3 with natural-sounding voices
    - Excellent Hindi and Indian language support via gTTS
    - Accurate voice selection based on descriptions
    - Multiple fallback engines for reliability
    - Language auto-detection
    """

    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize Advanced TTS Engine with caching.

        Args:
            cache_dir: Directory to cache TTS models
        """
        self.cache_dir = cache_dir or os.path.expanduser("~/.cache/tts_models")
        self.engine_type = None
        self.tts_engine = None
        self._model_cache = {}  # Cache for TTS models
        self._cache_size_limit = 5  # Maximum number of cached models
        self._voice_profile_cache = {}  # Cache for voice profiles

        if not self.has_any_engine():
            logger.warning("No TTS engines available")
        else:
            self._initialize_engine()

    def check_tts_availability(self) -> Dict[str, bool]:
        """Check availability of all TTS engines."""
        return {
            "coqui_tts": COQUI_TTS_AVAILABLE,
            "gtts": GTTS_AVAILABLE,
            "pyttsx3": PYTTSX3_AVAILABLE,
        }

    def get_available_engines(self) -> List[str]:
        """Get list of available TTS engines."""
        available = []
        if COQUI_TTS_AVAILABLE:
            available.append("coqui")
        if GTTS_AVAILABLE:
            available.append("gtts")
        if PYTTSX3_AVAILABLE:
            available.append("pyttsx3")
        return available

    def _cache_model(self, model_key: str, model: Any) -> None:
        """Cache a TTS model."""
        if len(self._model_cache) >= self._cache_size_limit:
            # Remove least recently used model
            oldest_key = next(iter(self._model_cache))
            del self._model_cache[oldest_key]

        self._model_cache[model_key] = model
        logger.debug("Cached TTS model: %s", model_key)

    def _get_cached_model(self, model_key: str) -> Optional[Any]:
        """Get a cached TTS model."""
        return self._model_cache.get(model_key)

    @functools.lru_cache(maxsize=10)
    def _get_voice_profile(self, voice_description: str) -> Dict[str, Any]:
        """Get voice profile with caching."""
        if not voice_description:
            return {"gender": "female", "age": "adult", "tone": "neutral"}

        # Simple voice profile generation with caching
        profile = {"gender": "female", "age": "adult", "tone": "neutral"}

        # Determine gender
        if any(word in voice_description.lower() for word in ["male", "man", "boy"]):
            profile["gender"] = "male"

        # Determine age
        if any(word in voice_description.lower() for word in ["young", "child"]):
            profile["age"] = "young"
        elif any(word in voice_description.lower() for word in ["elderly", "old"]):
            profile["age"] = "elderly"

        # Determine tone
        if any(word in voice_description.lower() for word in ["excited", "energetic"]):
            profile["tone"] = "excited"
        elif any(word in voice_description.lower() for word in ["calm", "peaceful"]):
            profile["tone"] = "calm"
        elif any(word in voice_description.lower() for word in ["mysterious", "dark"]):
            profile["tone"] = "mysterious"

        return profile

    def cleanup_resources(self) -> None:
        """Clean up resources to free memory."""
        # Clear caches
        self._model_cache.clear()
        self._voice_profile_cache.clear()

        # Clear LRU cache
        self._get_voice_profile.cache_clear()

        # Force garbage collection
        import gc  # pylint: disable=import-outside-toplevel
        gc.collect()

        logger.info("TTS engine resources cleaned up successfully")

    def get_memory_usage(self) -> Dict[str, float]:  # pylint: disable=duplicate-code
        """Get current memory usage."""
        try:
            import psutil  # pylint: disable=import-outside-toplevel

            process = psutil.Process(os.getpid())
            memory_info = process.memory_info()

            return {
                "rss_mb": memory_info.rss / 1024 / 1024,  # Resident Set Size
                "vms_mb": memory_info.vms / 1024 / 1024,  # Virtual Memory Size
                "percent": process.memory_percent(),
                "cache_items": len(self._model_cache)
            }
        except ImportError:
            logger.warning("psutil not available for memory monitoring")
            return {
                "rss_mb": 0,
                "vms_mb": 0,
                "percent": 0,
                "cache_items": len(self._model_cache)
            }

    def has_any_engine(self) -> bool:
        """Check if any TTS engine is available."""
        return any([COQUI_TTS_AVAILABLE, GTTS_AVAILABLE, PYTTSX3_AVAILABLE])

    def _initialize_engine(self):
        """Initialize the best available TTS engine."""
        if COQUI_TTS_AVAILABLE:
            self._initialize_coqui_tts()
        elif GTTS_AVAILABLE:
            self.engine_type = "gtts"
            logger.info("Using gTTS as TTS engine")
        elif PYTTSX3_AVAILABLE:
            self._initialize_pyttsx3()
        else:
            self.engine_type = None
            logger.warning("No TTS engine available")

    def _initialize_coqui_tts(self):
        """Initialize Coqui TTS as primary engine."""
        try:
            # Initialize with a basic model for testing
            self.tts_engine = TTS(
                model_name="tts_models/en/vctk/vits", progress_bar=False
            )
            self.engine_type = "coqui"
            logger.info("Coqui TTS initialized as primary TTS engine")
        except (ImportError, RuntimeError, OSError) as e:
            logger.error("Failed to initialize Coqui TTS: %s", e)
            self._initialize_fallback()

    def _initialize_pyttsx3(self):
        """Initialize pyttsx3 as fallback engine."""
        try:
            self.tts_engine = pyttsx3.init()
            self.engine_type = "pyttsx3"
            logger.info("pyttsx3 initialized as TTS engine")
        except (ImportError, RuntimeError, OSError) as e:
            logger.error("Failed to initialize pyttsx3: %s", e)
            self._initialize_fallback()

    def _initialize_fallback(self):
        """Initialize fallback TTS engine."""
        if GTTS_AVAILABLE:
            self.engine_type = "gtts"
            logger.info("Using gTTS as fallback TTS engine")
        else:
            logger.error("No fallback TTS engine available")
            self.engine_type = None

    def detect_language(self, text: str) -> str:
        """
        Detect language with improved edge case handling.

        Args:
            text: Input text to analyze

        Returns:
            Language code (e.g., 'en', 'hi', 'bn')
        """
        if not text or not text.strip():
            return 'en'  # Default to English

        try:
            # Use langdetect for primary detection
            if LANGDETECT_AVAILABLE:
                detected_lang = detect(text)

                # Handle mixed language content
                if self._is_mixed_language(text):
                    return self._determine_primary_language(text)

                # Map detected language to supported languages
                lang_mapping = {
                    'en': 'en',
                    'hi': 'hi',
                    'bn': 'bn',
                    'te': 'te',
                    'mr': 'mr',
                    'ta': 'ta',
                    'gu': 'gu',
                    'kn': 'kn',
                    'ml': 'ml',
                    'pa': 'pa',
                    'ur': 'ur'
                }

                return lang_mapping.get(detected_lang, 'en')

            # Fallback to basic character detection when langdetect not available
            if self._is_mixed_language(text):
                return self._determine_primary_language(text)

            # Basic Hindi character detection
            hindi_chars = set("अआइईउऊएऐओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहक्षत्रज्ञड़ढ़")
            text_chars = set(text)
            hindi_count = len(text_chars.intersection(hindi_chars))

            return "hi" if hindi_count > 0 else "en"

        except (ValueError, TypeError, OSError, ImportError, AttributeError) as e:
            logger.error("Language detection failed: %s", e)
            return 'en'  # Default fallback

    def _is_mixed_language(self, text: str) -> bool:
        """
        Check if text contains mixed languages.

        Args:
            text: Input text to analyze

        Returns:
            True if text contains mixed languages, False otherwise
        """
        # Simple heuristic: check for different script systems
        devanagari_chars = set('अआइईउऊएऐओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहक्षत्रज्ञड़ढ़')
        latin_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')

        has_devanagari = any(char in devanagari_chars for char in text)
        has_latin = any(char in latin_chars for char in text)

        return has_devanagari and has_latin

    def _determine_primary_language(self, text: str) -> str:
        """
        Determine primary language in mixed content.

        Args:
            text: Input text to analyze

        Returns:
            Primary language code ('en' or 'hi')
        """
        # Count characters from different scripts
        devanagari_chars = set('अआइईउऊएऐओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहक्षत्रज्ञड़ढ़')
        latin_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')

        devanagari_count = sum(1 for char in text if char in devanagari_chars)
        latin_count = sum(1 for char in text if char in latin_chars)

        if devanagari_count > latin_count:
            return 'hi'  # Hindi/Devanagari script
        return 'en'  # English/Latin script

    def _analyze_voice_description(self, voice_description: str) -> Dict[str, Any]:
        """
        Analyze voice description to determine voice characteristics.

        Args:
            voice_description: Description of desired voice

        Returns:
            Dictionary with voice characteristics
        """
        if not voice_description:
            return {
                "gender": "female",
                "age_group": "normal",
                "description": "default voice",
            }

        description_lower = voice_description.lower()

        # Determine gender
        if any(
            word in description_lower for word in ["female", "woman", "girl", "lady"]
        ):
            gender = "female"
        elif any(
            word in description_lower for word in ["male", "man", "boy", "gentleman"]
        ):
            gender = "male"
        else:
            gender = "female"  # Default to female for better quality

        # Determine age/character
        if any(
            word in description_lower for word in ["elderly", "old", "senior", "aged"]
        ):
            age_group = "elderly"
        elif any(
            word in description_lower for word in ["young", "youth", "teen", "child"]
        ):
            age_group = "young"
        elif any(
            word in description_lower
            for word in ["mysterious", "dark", "whisper", "secret"]
        ):
            age_group = "mysterious"
        elif any(
            word in description_lower
            for word in ["playful", "fun", "cheerful", "happy"]
        ):
            age_group = "playful"
        else:
            age_group = "normal"

        return {
            "gender": gender,
            "age_group": age_group,
            "description": voice_description,
        }

    def _map_language_code(self, language: str) -> str:
        """
        Map language codes for different TTS engines.

        Args:
            language: Language code

        Returns:
            Mapped language code
        """
        # Map for gTTS
        gtts_map = {
            "hi": "hi",
            "en": "en",
            "bn": "bn",
            "te": "te",
            "mr": "mr",
            "ta": "ta",
            "gu": "gu",
            "kn": "kn",
            "ml": "ml",
            "pa": "pa",
            "ur": "ur",
        }
        return gtts_map.get(language, "en")

    def generate_speech(
        self,
        text: str,
        voice_description: str,
        output_path: str,
        language: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate high-quality speech from text.

        Args:
            text: Text to convert to speech
            voice_description: Description of voice characteristics
            output_path: Path to save the generated audio
            language: Language code (optional, auto-detected if not provided)

        Returns:
            Dictionary with success status and metadata
        """
        print(f"AdvancedTTSEngine.generate_speech called with: output_path={output_path}, language={language}")
        print(f"Current engine type: {self.engine_type}")
        print(f"Available engines: {self.get_available_engines()}")
        
        if not self.has_any_engine():
            print("ERROR: No TTS engines available")
            return {
                "success": False,
                "error": "No TTS engines available",
                "audio_data": None,
            }

        if not text or not text.strip():
            print("ERROR: Text cannot be empty")
            return {
                "success": False,
                "error": "Text cannot be empty",
                "audio_data": None,
            }

        if not self.engine_type:
            print("ERROR: No TTS engine available (engine_type is None)")
            return {"success": False, "error": "No TTS engine available"}

        try:
            # Auto-detect language if not provided
            if not language:
                print("Auto-detecting language...")
                language = self.detect_language(text)
                print(f"Detected language: {language}")

            # Analyze voice description
            print("Analyzing voice description...")
            voice_chars = self._analyze_voice_description(voice_description)
            print(f"Voice characteristics: {voice_chars}")

            # Generate speech based on engine type
            print(f"Using engine type: {self.engine_type}")
            if self.engine_type == "coqui":
                print("Generating with Coqui TTS")
                result = self._generate_coqui_tts(
                    text, output_path, language, voice_chars
                )
            elif self.engine_type == "pyttsx3":
                print("Generating with pyttsx3")
                result = self._generate_pyttsx3(text, output_path, voice_chars)
            elif self.engine_type == "gtts":
                print("Generating with gTTS")
                result = self._generate_gtts(text, output_path, language)
            else:
                print(f"ERROR: Unknown engine type: {self.engine_type}")
                result = {
                    "success": False,
                    "error": f"Unknown engine type: {self.engine_type}",
                }

            print(f"Generation result: {result}")
            print(f"Output file exists: {Path(output_path).exists()}, Size: {Path(output_path).stat().st_size if Path(output_path).exists() else 'N/A'} bytes")
            return result

        except (ValueError, TypeError, OSError, RuntimeError) as e:
            logger.error("Speech generation failed: %s", e)
            print(f"EXCEPTION in generate_speech: {e}")
            return {"success": False, "error": str(e)}

    def _generate_coqui_tts(
        self, text: str, output_path: str, language: str, voice_chars: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate speech using Coqui TTS."""
        print(f"_generate_coqui_tts called with output_path={output_path}, language={language}")
        try:
            # Check if TTS engine is properly initialized
            if not self.tts_engine:
                print("ERROR: Coqui TTS engine not initialized (self.tts_engine is None)")
                return {
                    "success": False,
                    "error": "Coqui TTS engine not initialized"
                }

            # Generate speech with Coqui TTS
            print(f"Calling Coqui TTS engine tts_to_file with text: {text[:50]}..., file_path: {output_path}")
            print(f"Output directory exists: {Path(output_path).parent.exists()}")
            try:
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                print(f"Ensured output directory exists: {Path(output_path).parent}")
            except Exception as e:
                print(f"WARNING: Could not ensure output directory exists: {e}")
                
            self.tts_engine.tts_to_file(text=text, file_path=output_path)
            print(f"Coqui TTS tts_to_file call completed")
            print(f"Output file exists: {Path(output_path).exists()}, Size: {Path(output_path).stat().st_size if Path(output_path).exists() else 'N/A'} bytes")

            return {
                "success": True,
                "output_path": output_path,
                "engine": "coqui",
                "language": language,
                "voice_characteristics": voice_chars,
            }

        except (ValueError, TypeError, OSError, RuntimeError, AttributeError) as e:
            logger.error("Coqui TTS generation failed: %s", e)
            print(f"EXCEPTION in _generate_coqui_tts: {e}")
            return {"success": False, "error": str(e)}

    def _generate_pyttsx3(
        self, text: str, output_path: str, voice_chars: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate speech using pyttsx3 with improved voice selection."""
        print(f"_generate_pyttsx3 called with output_path={output_path}")
        try:
            # Get available voices
            print("Getting available voices from pyttsx3...")
            voices = self.tts_engine.getProperty("voices")
            print(f"Found {len(voices)} voices")

            # Select appropriate voice based on characteristics
            selected_voice = None

            if voice_chars["gender"] == "female":
                print("Looking for female voices...")
                # Look for female voices
                for voice in voices:
                    voice_name = voice.name.lower()
                    if any(
                        female_indicator in voice_name
                        for female_indicator in [
                            "female",
                            "zira",
                            "hazel",
                            "sarah",
                            "emma",
                        ]
                    ):
                        selected_voice = voice
                        print(f"Selected female voice: {voice.name}")
                        break
            else:
                print("Looking for male voices...")
                # Look for male voices
                for voice in voices:
                    voice_name = voice.name.lower()
                    if any(
                        male_indicator in voice_name
                        for male_indicator in ["male", "david", "james", "john", "mike"]
                    ):
                        selected_voice = voice
                        print(f"Selected male voice: {voice.name}")
                        break

            # Set voice
            if selected_voice:
                print(f"Setting voice to: {selected_voice.name} (ID: {selected_voice.id})")
                self.tts_engine.setProperty("voice", selected_voice.id)
            else:
                print("No matching voice found, using default")

            # Set speech rate based on age group
            rate_map = {
                "elderly": 150,
                "young": 250,
                "mysterious": 180,
                "playful": 220,
                "normal": 200,
            }
            rate = rate_map.get(voice_chars["age_group"], 200)
            print(f"Setting rate to {rate} (age_group: {voice_chars['age_group']})")
            self.tts_engine.setProperty("rate", rate)

            # Set volume
            volume_map = {
                "mysterious": 0.6,
                "elderly": 0.7,
                "playful": 0.9,
                "normal": 0.8,
            }
            volume = volume_map.get(voice_chars["age_group"], 0.8)
            print(f"Setting volume to {volume}")
            self.tts_engine.setProperty("volume", volume)

            # Generate speech
            print(f"Creating output directory: {Path(output_path).parent}")
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            print(f"Saving speech to file: {output_path}")
            self.tts_engine.save_to_file(text, output_path)
            print("Running pyttsx3 engine...")
            self.tts_engine.runAndWait()
            print("pyttsx3 engine completed")
            print(f"Output file exists: {Path(output_path).exists()}, Size: {Path(output_path).stat().st_size if Path(output_path).exists() else 'N/A'} bytes")

            return {
                "success": True,
                "output_path": output_path,
                "engine": "pyttsx3",
                "voice_characteristics": voice_chars,
            }

        except (ValueError, TypeError, OSError, RuntimeError) as e:
            logger.error("pyttsx3 generation failed: %s", e)
            print(f"EXCEPTION in _generate_pyttsx3: {e}")
            return {"success": False, "error": str(e)}

    def _generate_gtts(
        self, text: str, output_path: str, language: str
    ) -> Dict[str, Any]:
        """Generate speech using gTTS."""
        print(f"_generate_gtts called with output_path={output_path}, language={language}")
        try:
            # Check if gTTS is available
            if not GTTS_AVAILABLE:
                print("ERROR: gTTS not available")
                return {
                    "success": False,
                    "error": "gTTS not available"
                }

            # Map language codes for gTTS
            gtts_lang = self._map_language_code(language)
            print(f"Mapped language code: {language} -> {gtts_lang}")
            print(f"Creating gTTS instance with text: {text[:50]}..., language: {gtts_lang}")
            tts = gTTS(text=text, lang=gtts_lang, slow=False)
            
            # Create output directory if it doesn't exist
            print(f"Creating output directory: {Path(output_path).parent}")
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            print(f"Saving gTTS audio to: {output_path}")
            tts.save(output_path)
            print("gTTS save completed")
            print(f"Output file exists: {Path(output_path).exists()}, Size: {Path(output_path).stat().st_size if Path(output_path).exists() else 'N/A'} bytes")

            return {
                "success": True,
                "output_path": output_path,
                "engine": "gtts",
                "language": language,
            }

        except (ValueError, TypeError, OSError, RuntimeError, NameError) as e:
            logger.error("gTTS generation failed: %s", e)
            print(f"EXCEPTION in _generate_gtts: {e}")
            return {"success": False, "error": str(e)}

    def get_available_voices(self) -> Dict[str, Any]:
        """
        Get available voices for the current TTS engine.

        Returns:
            Dictionary with available voices information
        """
        if self.engine_type == "pyttsx3":
            try:
                voices = self.tts_engine.getProperty("voices")
                return {
                    "success": True,
                    "voices": [voice.name for voice in voices],
                    "engine": "pyttsx3",
                }
            except (ValueError, TypeError, OSError, RuntimeError) as e:
                logger.error("Failed to get pyttsx3 voices: %s", e)

        return {
            "success": False,
            "error": "No voice information available for current engine",
        }

    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages."""
        return list(INDIAN_LANGUAGES.keys())

    def _get_appropriate_model(self, language: str, voice_chars: Dict[str, Any]) -> str:
        """Get appropriate model for language and voice characteristics."""
        # Default models for different languages
        models = {
            "en": "tts_models/en/vctk/vits",
            "hi": "tts_models/multilingual/multi-dataset/your_tts",
            "bn": "tts_models/multilingual/multi-dataset/your_tts",
            "te": "tts_models/multilingual/multi-dataset/your_tts",
            "mr": "tts_models/multilingual/multi-dataset/your_tts",
            "ta": "tts_models/multilingual/multi-dataset/your_tts",
            "gu": "tts_models/multilingual/multi-dataset/your_tts",
            "kn": "tts_models/multilingual/multi-dataset/your_tts",
            "ml": "tts_models/multilingual/multi-dataset/your_tts",
            "pa": "tts_models/multilingual/multi-dataset/your_tts",
            "ur": "tts_models/multilingual/multi-dataset/your_tts",
            "sa": "tts_models/multilingual/multi-dataset/your_tts",
        }

        # Get gender-specific model if available
        gender = voice_chars.get("gender", "female")
        if language == "en" and gender == "female":
            return "tts_models/en/vctk/vits"
        if language == "en" and gender == "male":
            return "tts_models/en/vctk/vits"

        # Return appropriate model for language
        return models.get(language, models["en"])

    def cleanup(self):
        """Cleanup TTS engine resources."""
        try:
            if hasattr(self, "tts_engine") and self.tts_engine:
                if self.engine_type == "pyttsx3":
                    self.tts_engine.stop()
        except (ValueError, TypeError, OSError, RuntimeError) as e:
            logger.warning("Cleanup error: %s", e)

    def __del__(self):
        """Destructor to cleanup resources."""
        self.cleanup()


# Backward compatibility alias
TTSEngine = AdvancedTTSEngine
