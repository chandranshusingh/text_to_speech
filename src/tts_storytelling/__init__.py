"""
TTS Storytelling Application - AI4Bharat Indic-Parler-TTS Integration

A comprehensive text-to-speech application for storytelling with customizable
voice features including tone, texture, language, gender, and age control.
"""

__version__ = "1.0.0"
__author__ = "TTS Storytelling Team"
__description__ = "Advanced TTS application for storytelling with voice customization"

import logging

try:
    from .core.tts_engine import AdvancedTTSEngine
    from .core.voice_customizer import AdvancedVoiceCustomizer
    from .core.audio_processor import AudioProcessor
    from .utils.config_manager import ConfigManager
    from .utils.logger import setup_logger, StructuredLogger
except ImportError as e:
    logging.getLogger(__name__).error("Failed to import core modules: %s", e)

__all__ = [
    "AdvancedTTSEngine",
    "AdvancedVoiceCustomizer",
    "AudioProcessor",
    "ConfigManager",
    "setup_logger",
    "StructuredLogger",
]
