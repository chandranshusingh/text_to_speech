"""
Simplified Storytelling module following Coqui TTS best practices.

Provides storytelling capabilities with proper XTTS configuration:
- Voice modulation and character distinction
- Pacing and timing control
- XTTS parameter presets for different story genres/moods
- Direct XTTS integration (no over-engineering)

Follows Coqui documentation: https://docs.coqui.ai/en/latest/
"""

from .storytelling_voice_processor import (
    StorytellingVoiceProcessor,
    VoiceModulationConfig,
    CharacterVoiceProfile,
    EmotionalContext,
    PacingConfig,
    StorytellingResult
)

from .xtts_story_customizer import (
    XTTSStoryCustomizer,
    XTTSStoryConfig,
    XTTSLanguage,
    StoryGenre,
    StoryMood,
    create_simple_story_config,
    get_xtts_params_for_story
)

__all__ = [
    # Base storytelling classes
    'StorytellingVoiceProcessor',
    'VoiceModulationConfig',
    'CharacterVoiceProfile', 
    'EmotionalContext',
    'PacingConfig',
    'StorytellingResult',
    
    # XTTS customizer (Coqui best practices)
    'XTTSStoryCustomizer',
    'XTTSStoryConfig',
    'XTTSLanguage',
    'StoryGenre',
    'StoryMood',
    'create_simple_story_config',
    'get_xtts_params_for_story'
]
