"""
TTS Storytelling Core Package

This package contains the core TTS engine, voice customization,
and audio processing components powered by XTTS.
"""

from src.tts_storytelling.core.tts_engine import XTTSEngine
from src.tts_storytelling.core.voice_customizer import XTTSVoiceCustomizer
from src.tts_storytelling.core.audio_processor import AudioProcessor

__all__ = ["XTTSEngine", "XTTSVoiceCustomizer", "AudioProcessor"]
