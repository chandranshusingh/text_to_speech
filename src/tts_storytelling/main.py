"""
Main TTS Storytelling Application - CLI and Programmatic Interface.

This module provides both command-line interface and programmatic API
for the TTS storytelling application with superior voice quality and
excellent support for Hindi, English, and other Indian languages.
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import time

from .core.tts_engine import AdvancedTTSEngine
from .core.voice_customizer import AdvancedVoiceCustomizer
from .core.audio_processor import AudioProcessor
from .utils.config_manager import ConfigManager
from .utils.logger import setup_logger, StructuredLogger


class TTSStorytellingApp:
    """
    Main TTS Storytelling Application with Superior Voice Quality.

    Provides comprehensive text-to-speech functionality with advanced
    voice customization features and excellent support for Indian languages.
    """

    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize the TTS Storytelling Application.

        Args:
            config_file: Path to configuration file (optional)
        """
        # Initialize configuration
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config(config_file)

        # Setup logging
        log_file = (
            Path(self.config.get("paths", {}).get("logs_dir", "logs"))
            / "tts_storytelling.log"
        )
        self.logger = setup_logger(
            log_file=log_file, level=self.config.get("logging", {}).get("level", "INFO")
        )
        self.structured_logger = StructuredLogger(self.logger)

        # Initialize components
        self.tts_engine = None
        self.voice_customizer = AdvancedVoiceCustomizer()
        self.audio_processor = AudioProcessor()

        self.logger.info("Advanced TTS Storytelling Application initialized")

    def initialize_tts_engine(self, cache_dir: Optional[str] = None) -> bool:
        """
        Initialize the Advanced TTS engine.

        Args:
            cache_dir: Directory to cache TTS models

        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info("Initializing Advanced TTS Engine...")

            tts_config = self.config.get("tts", {})
            cache_directory = cache_dir or tts_config.get("cache_dir", None)

            self.tts_engine = AdvancedTTSEngine(cache_dir=cache_directory)

            if self.tts_engine.engine_type:
                self.logger.info(
                    "Advanced TTS Engine initialized successfully with %s",
                    self.tts_engine.engine_type,
                )
                return True

            self.logger.error("Failed to initialize any TTS engine")
            return False

        except (ImportError, RuntimeError, OSError) as e:
            self.logger.error("Failed to initialize Advanced TTS Engine: %s", e)
            return False

    def generate_speech(  # pylint: disable=too-many-arguments,too-many-locals,too-many-return-statements,too-many-branches
        self,
        text: str,
        voice_description: str,
        *,
        output_path: Optional[str] = None,
        language: Optional[str] = None,
        enhance_audio: bool = True,
    ) -> Dict[str, Any]:
        """Generate speech with comprehensive error handling and validation."""
        print(f"TTSStorytellingApp.generate_speech called with output_path={output_path}, language={language}")
        
        # Input validation
        if not text or not text.strip():
            print("Error: Text cannot be empty")
            return {"success": False, "error": "Text cannot be empty"}

        if not voice_description or not voice_description.strip():
            print("Error: Voice description cannot be empty")
            return {"success": False, "error": "Voice description cannot be empty"}

        if not self.tts_engine:
            print("Error: TTS Engine not initialized")
            return {"success": False, "error": "TTS Engine not initialized"}

        try:
            # Auto-detect language if not provided
            if not language:
                try:
                    language = self.tts_engine.detect_language(text)
                    self.logger.info("Auto-detected language: %s", language)
                    print(f"Auto-detected language: {language}")
                except (ValueError, AttributeError) as e:
                    self.logger.warning(
                        "Language detection failed, using default 'en': %s", e
                    )
                    print(f"Language detection failed, using default 'en': {e}")
                    language = "en"

            # Analyze voice description for optimal characteristics
            try:
                print("Analyzing voice description...")
                voice_chars = self.voice_customizer.analyze_voice_description(
                    voice_description, language
                )
                print(f"Voice characteristics: {voice_chars}")
            except (ValueError, TypeError, KeyError) as e:
                self.logger.error("Voice analysis failed: %s", e)
                print(f"Voice analysis failed: {e}")
                return {"success": False, "error": f"Voice analysis failed: {e}"}

            # Optimize voice profile for the language
            try:
                print("Optimizing voice profile for the language...")
                optimized_voice = self.voice_customizer.optimize_for_language(
                    voice_chars, language
                )
                print(f"Optimized voice: {optimized_voice}")
            except (ValueError, TypeError, KeyError) as e:
                self.logger.warning("Voice optimization failed, using original: %s", e)
                print(f"Voice optimization failed, using original: {e}")
                optimized_voice = voice_chars

            # Generate output path if not provided
            if not output_path:
                timestamp = int(time.time())
                output_path = f"output/generated_audio_{timestamp}.wav"
                print(f"No output path provided, generated: {output_path}")
                try:
                    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                    print(f"Created output directory: {Path(output_path).parent}")
                except (OSError, PermissionError) as e:
                    self.logger.error("Failed to create output directory: %s", e)
                    print(f"Failed to create output directory: {e}")
                    return {
                        "success": False,
                        "error": f"Failed to create output directory: {e}",
                    }

            # Generate speech
            voice_summary = self.voice_customizer.get_voice_summary(optimized_voice)
            self.logger.info("Generating speech with voice: %s", voice_summary)
            print(f"Generating speech with voice: {voice_summary}")
            print(f"Output path: {output_path} (absolute: {Path(output_path).absolute()})")
            print(f"Output directory exists: {Path(output_path).parent.exists()}")

            try:
                print("Calling TTS engine generate_speech...")
                result = self.tts_engine.generate_speech(
                    text=text,
                    voice_description=voice_description,
                    output_path=str(output_path),
                    language=language,
                )
                print(f"TTS engine result: {result}")
            except (ValueError, RuntimeError, OSError, AttributeError, Exception) as e:  # pylint: disable=broad-exception-caught
                self.logger.error("TTS engine speech generation failed: %s", e)
                print(f"TTS engine speech generation failed: {e}")
                return {"success": False, "error": f"Speech generation failed: {e}"}

            if result.get("success", False):
                print(f"TTS success! File exists: {Path(output_path).exists()}, Size: {Path(output_path).stat().st_size if Path(output_path).exists() else 'N/A'} bytes")
                # Enhance audio if requested
                if enhance_audio:
                    try:
                        print("Enhancing audio...")
                        self._enhance_audio(Path(output_path))
                        print("Audio enhanced successfully")
                    except (OSError, RuntimeError, ValueError) as e:
                        self.logger.warning("Audio enhancement failed: %s", e)
                        print(f"Audio enhancement failed: {e}")

                # Add metadata
                result.update(
                    {
                        "output_path": str(output_path),
                        "voice_characteristics": optimized_voice,
                        "language": language,
                        "voice_summary": voice_summary,
                    }
                )

                self.logger.info("Speech generated successfully: %s", output_path)
                print(f"Speech generated successfully: {output_path}")
            else:
                error_msg = result.get("error", "Unknown error")
                self.logger.error("Speech generation failed: %s", error_msg)
                print(f"Speech generation failed: {error_msg}")

            return result

        except (ValueError, RuntimeError, OSError, TypeError, AttributeError) as e:
            self.logger.error("Speech generation failed: %s", e)
            print(f"EXCEPTION in generate_speech: {e}")
            return {"success": False, "error": str(e)}

    def _enhance_audio(self, output_path: Path) -> None:
        """
        Enhance the generated audio for better quality.

        Args:
            output_path: Path to the audio file to enhance
        """
        try:
            self.logger.info("Enhancing audio quality...")
            self.audio_processor.enhance_audio_file(str(output_path))
            self.logger.info("Audio enhancement completed")
        except (OSError, RuntimeError, ValueError, TypeError, AttributeError, Exception) as e:  # pylint: disable=broad-exception-caught
            self.logger.warning("Audio enhancement failed: %s", e)

    def get_available_voices(self, language: str = "en") -> Dict[str, Any]:
        """Get available voices with proper error handling."""
        try:
            if not hasattr(self, "voice_customizer"):
                return {
                    "success": False,
                    "error": "Voice customizer not available",
                    "voices": [],
                    "language": language
                }

            voices = self.voice_customizer.get_available_voices(language)
            return {
                "success": True,
                "voices": voices,
                "language": language,
                "count": len(voices)
            }
        except (ValueError, TypeError, AttributeError, Exception) as e:  # pylint: disable=broad-exception-caught
            self.logger.error("Failed to get available voices: %s", e)
            return {"success": False, "error": str(e), "voices": [], "language": language}

    def get_supported_languages(self) -> Dict[str, Any]:
        """
        Get list of supported languages.

        Returns:
            Dictionary with supported languages information
        """
        try:
            if self.tts_engine:
                languages = self.tts_engine.get_supported_languages()
            else:
                # Fallback to basic language list
                languages = [
                    "en",
                    "hi",
                    "bn",
                    "te",
                    "mr",
                    "ta",
                    "gu",
                    "kn",
                    "ml",
                    "pa",
                    "ur",
                ]

            return {"success": True, "languages": languages, "count": len(languages)}
        except (ValueError, RuntimeError) as e:
            self.logger.error("Failed to get supported languages: %s", e)
            return {"success": False, "error": str(e)}

    def get_engine_info(self) -> Dict[str, Any]:
        """
        Get information about the current TTS engine.

        Returns:
            Dictionary with engine information
        """
        if not self.tts_engine:
            return {"success": False, "error": "TTS Engine not initialized"}

        try:
            return {
                "success": True,
                "engine_type": self.tts_engine.engine_type,
                "supported_languages": self.tts_engine.get_supported_languages(),
                "available_voices": self.tts_engine.get_available_voices(),
            }
        except (ValueError, RuntimeError) as e:
            self.logger.error("Failed to get engine info: %s", e)
            return {"success": False, "error": str(e)}

    def create_custom_voice(  # pylint: disable=too-many-return-statements
        self, characteristics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a custom voice profile.

        Args:
            characteristics: Dictionary with voice characteristics

        Returns:
            Dictionary with custom voice profile
        """
        try:
            # Validate required characteristics
            required_keys = ["gender", "age_group", "speed", "pitch", "volume"]
            for key in required_keys:
                if key not in characteristics:
                    return {"success": False, "error": f"Missing required key: {key}"}

            # Validate ranges
            if not 0.5 <= characteristics["speed"] <= 2.0:
                return {"success": False, "error": "Speed must be between 0.5 and 2.0"}
            if not 0.5 <= characteristics["pitch"] <= 2.0:
                return {"success": False, "error": "Pitch must be between 0.5 and 2.0"}
            if not 0.1 <= characteristics["volume"] <= 1.0:
                return {"success": False, "error": "Volume must be between 0.1 and 1.0"}

            profile = self.voice_customizer.create_custom_voice(characteristics)

            if self.voice_customizer.validate_voice_profile(profile):
                return {
                    "success": True,
                    "profile": profile,
                    "summary": self.voice_customizer.get_voice_summary(profile),
                }

            return {"success": False, "error": "Invalid voice profile parameters"}
        except (ValueError, RuntimeError) as e:
            self.logger.error("Failed to create custom voice: %s", e)
            return {"success": False, "error": str(e)}

    def cleanup_resources(self) -> None:
        """Clean up all application resources to free memory."""
        try:
            # Clean up TTS engine resources
            if hasattr(self, 'tts_engine') and self.tts_engine:
                if hasattr(self.tts_engine, 'cleanup_resources'):
                    self.tts_engine.cleanup_resources()
                else:
                    self.tts_engine.cleanup()

            # Clean up audio processor resources
            if hasattr(self, 'audio_processor') and self.audio_processor:
                if hasattr(self.audio_processor, 'cleanup_resources'):
                    self.audio_processor.cleanup_resources()

            # Force garbage collection
            import gc  # pylint: disable=import-outside-toplevel
            gc.collect()

            self.logger.info("Application resources cleaned up successfully")
        except (OSError, RuntimeError) as e:
            self.logger.warning("Cleanup error: %s", e)

    def get_memory_usage(self) -> Dict[str, float]:
        """Get current memory usage across all components."""
        try:
            import psutil  # pylint: disable=import-outside-toplevel
            import os as psutil_os  # pylint: disable=import-outside-toplevel

            process = psutil.Process(psutil_os.getpid())
            memory_info = process.memory_info()

            total_usage = {
                "total_rss_mb": memory_info.rss / 1024 / 1024,
                "total_vms_mb": memory_info.vms / 1024 / 1024,
                "total_percent": process.memory_percent()
            }

            # Get TTS engine memory usage
            if hasattr(self, 'tts_engine') and self.tts_engine:
                if hasattr(self.tts_engine, 'get_memory_usage'):
                    tts_usage = self.tts_engine.get_memory_usage()
                    total_usage.update({f"tts_{k}": v for k, v in tts_usage.items()})

            # Get audio processor memory usage
            if hasattr(self, 'audio_processor') and self.audio_processor:
                if hasattr(self.audio_processor, 'get_memory_usage'):
                    audio_usage = self.audio_processor.get_memory_usage()
                    total_usage.update({f"audio_{k}": v for k, v in audio_usage.items()})

            return total_usage
        except ImportError:
            self.logger.warning("psutil not available for memory monitoring")
            return {"total_rss_mb": 0, "total_vms_mb": 0, "total_percent": 0}

    def cleanup(self):
        """Cleanup application resources."""
        self.cleanup_resources()

    def __del__(self):
        """Destructor to cleanup resources."""
        self.cleanup()


def main():
    """
    Main CLI entry point for the TTS Storytelling Application.
    """
    parser = argparse.ArgumentParser(
        description="Advanced TTS Storytelling Application with Superior Voice Quality"
    )
    parser.add_argument("--text", "-t", required=True, help="Text to convert to speech")
    parser.add_argument(
        "--voice",
        "-v",
        required=True,
        help="Voice description (e.g., 'female storyteller', 'elderly male sage')",
    )
    parser.add_argument(
        "--output", "-o", help="Output file path (auto-generated if not provided)"
    )
    parser.add_argument(
        "--language", "-l", help="Language code (auto-detected if not provided)"
    )
    parser.add_argument(
        "--no-enhance", action="store_true", help="Disable audio enhancement"
    )
    parser.add_argument(
        "--list-voices", action="store_true", help="List available voice profiles"
    )
    parser.add_argument(
        "--list-languages", action="store_true", help="List supported languages"
    )
    parser.add_argument(
        "--engine-info", action="store_true", help="Show TTS engine information"
    )
    parser.add_argument("--config", "-c", help="Configuration file path")

    args = parser.parse_args()

    # Create application instance
    app = TTSStorytellingApp(config_file=args.config)

    try:
        # Initialize TTS engine
        if not app.initialize_tts_engine():
            print("❌ Failed to initialize TTS engine")
            sys.exit(1)

        # Handle special commands
        if args.list_voices:
            _handle_list_voices(app)
            return

        if args.list_languages:
            _handle_list_languages(app)
            return

        if args.engine_info:
            _handle_engine_info(app)
            return

        # Generate speech
        _handle_speech_generation(app, args)

    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user")
    except (ValueError, RuntimeError, OSError) as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    finally:
        app.cleanup()


def _handle_list_voices(app: TTSStorytellingApp) -> None:
    """Handle list voices command."""
    print("🎤 Available Voice Profiles:")
    print("=" * 50)

    voices_result = app.get_available_voices()
    if voices_result["success"] and voices_result["voices"]:
        for i, voice in enumerate(voices_result["voices"], 1):
            print(f"{i}. {voice.get('description', 'Voice')}")
            print(f"   Gender: {voice.get('gender', 'N/A')}")
            print(f"   Age Group: {voice.get('age_group', 'N/A')}")
            print(f"   Speed: {voice.get('speed', 'N/A')}")
            print(f"   Pitch: {voice.get('pitch', 'N/A')}")
            print(f"   Volume: {voice.get('volume', 'N/A')}")
            print()
        print(f"Total: {voices_result['count']} voices available")
    else:
        error_msg = voices_result.get("error", "Unknown error")
        print(f"❌ No voices available or failed to get voices: {error_msg}")


def _handle_list_languages(app: TTSStorytellingApp) -> None:
    """Handle list languages command."""
    print("🌍 Supported Languages:")
    print("=" * 30)

    result = app.get_supported_languages()
    if result["success"]:
        for lang in result["languages"]:
            print(f"• {lang}")
        print(f"\nTotal: {result['count']} languages supported")
    else:
        print(f"❌ Failed to get languages: {result.get('error', 'Unknown error')}")


def _handle_engine_info(app: TTSStorytellingApp) -> None:
    """Handle engine info command."""
    print("🔧 TTS Engine Information:")
    print("=" * 40)

    result = app.get_engine_info()
    if result["success"]:
        print(f"Engine Type: {result['engine_type']}")
        print(f"Supported Languages: {len(result['supported_languages'])}")
        print(f"Available Voices: {len(result['available_voices'].get('voices', []))}")
    else:
        print(f"❌ Failed to get engine info: {result.get('error', 'Unknown error')}")


def _handle_speech_generation(
    app: TTSStorytellingApp, args: argparse.Namespace
) -> None:
    """Handle speech generation."""
    print("🎵 Generating Speech...")
    print(f"Text: {args.text[:50]}{'...' if len(args.text) > 50 else ''}")
    print(f"Voice: {args.voice}")
    print(f"Language: {args.language or 'Auto-detected'}")
    print(f"Output: {args.output or 'Auto-generated'}")
    print()

    result = app.generate_speech(
        args.text,
        args.voice,
        output_path=args.output,
        language=args.language,
        enhance_audio=not args.no_enhance,
    )

    if result["success"]:
        print("✅ Speech generated successfully!")
        print(f"📁 Output file: {result['output_path']}")
        print(f"🎤 Voice: {result.get('voice_summary', 'N/A')}")
        print(f"🌍 Language: {result.get('language', 'N/A')}")
        print(f"⚙️  Engine: {result.get('engine', 'N/A')}")
    else:
        print(f"❌ Speech generation failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
