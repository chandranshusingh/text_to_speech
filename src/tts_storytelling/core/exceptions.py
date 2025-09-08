"""
Core exceptions for the TTS application.
"""


class TTSEngineException(Exception):
    """Base exception for TTS engine operations."""


class XTTSEngineException(TTSEngineException):
    """Exception specific to XTTS engine operations."""


