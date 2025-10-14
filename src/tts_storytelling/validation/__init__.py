"""
Validation Pipeline Module

Provides systematic validation for TTS generation with efficient data structures.
"""

from .pipeline import (
    TextChunk,
    AudioChunk,
    SystematicValidationPipeline
)

__all__ = [
    'TextChunk',
    'AudioChunk',
    'SystematicValidationPipeline'
]

