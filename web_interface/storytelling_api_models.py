"""
Storytelling API Models for Web Interface

Extended API models for storytelling functionality. These models extend
the existing TTS API without breaking backward compatibility.

Models include:
- Story session management
- Character voice configuration
- Genre and mood presets
- Storytelling generation requests/responses
- Integration status and error handling
"""

from enum import Enum
from typing import Dict, List, Optional, Any

from pydantic import BaseModel, Field, validator


class StoryGenreEnum(str, Enum):
    """Story genre options for API."""
    MYSTERY = "mystery"
    ADVENTURE = "adventure"
    ROMANCE = "romance"
    HORROR = "horror"
    COMEDY = "comedy"
    DRAMA = "drama"
    FANTASY = "fantasy"
    CHILDREN = "children"


class StoryMoodEnum(str, Enum):
    """Story mood options for API."""
    CALM = "calm"
    EXCITING = "exciting"
    MYSTERIOUS = "mysterious"
    EMOTIONAL = "emotional"
    PLAYFUL = "playful"
    SERIOUS = "serious"
    DRAMATIC = "dramatic"


class StoryLanguageEnum(str, Enum):
    """XTTS supported languages for storytelling."""
    ENGLISH = "en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    ITALIAN = "it"
    PORTUGUESE = "pt"
    POLISH = "pl"
    TURKISH = "tr"
    RUSSIAN = "ru"
    DUTCH = "nl"
    CZECH = "cs"
    ARABIC = "ar"
    CHINESE = "zh-cn"
    JAPANESE = "ja"
    HUNGARIAN = "hu"
    KOREAN = "ko"


# Request Models

class CreateStorySessionRequest(BaseModel):
    """Request to create a new storytelling session."""
    session_id: Optional[str] = Field(None, description="Optional custom session ID")
    auto_configure: bool = Field(
        default=False,
        description="Automatically configure with default drama/emotional settings"
    )


class ConfigureStorySessionRequest(BaseModel):
    """Request to configure a storytelling session."""
    session_id: str = Field(..., description="Story session ID")
    genre: Optional[StoryGenreEnum] = Field(None, description="Story genre")
    mood: Optional[StoryMoodEnum] = Field(None, description="Story mood")
    language: StoryLanguageEnum = Field(
        default=StoryLanguageEnum.ENGLISH, description="Story language"
    )
    custom_params: Optional[Dict[str, Any]] = Field(
        None,
        description="Custom XTTS parameters to override defaults"
    )

    @validator('custom_params')
    def validate_custom_params(cls, value):  # pylint: disable=no-self-argument
        """Validate custom parameters are reasonable."""
        if value is None:
            return value

        # Validate XTTS parameter ranges
        if 'temperature' in value:
            temp = value['temperature']
            if not 0.0 <= temp <= 1.0:
                raise ValueError('Temperature must be between 0.0 and 1.0')
        if 'repetition_penalty' in value:
            rep_pen = value['repetition_penalty']
            if not 1.0 <= rep_pen <= 10.0:
                raise ValueError('Repetition penalty must be between 1.0 and 10.0')

        if 'top_p' in value:
            top_p = value['top_p']
            if not 0.0 <= top_p <= 1.0:
                raise ValueError('Top-P must be between 0.0 and 1.0')

        return value


class AddCharacterVoiceRequest(BaseModel):
    """Request to add character voice to session."""
    session_id: str = Field(..., description="Story session ID")
    character_name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Character name"
    )
    voice_file_paths: List[str] = Field(
        ...,
        min_items=1,
        max_items=5,
        description="List of voice sample file paths (1-5 files, 3+ seconds each)"
    )

    @validator('character_name')
    def validate_character_name(cls, value):  # pylint: disable=no-self-argument
        """Validate character name is clean."""
        clean_name = value.replace(' ', '').replace('-', '').replace('_', '')
        if not clean_name.isalnum():
            raise ValueError(
                'Character name must contain only letters, numbers, spaces, '
                'hyphens, and underscores'
            )
        return value.strip().title()

    @validator('voice_file_paths')
    def validate_voice_files(cls, value):  # pylint: disable=no-self-argument
        """Basic validation of voice file paths."""
        for file_path in value:
            if not file_path.endswith(('.wav', '.mp3', '.flac')):
                raise ValueError(
                    f'Voice file must be audio format (.wav, .mp3, .flac): {file_path}'
                )
        return value


class SetNarratorVoiceRequest(BaseModel):
    """Request to set narrator voice for session."""
    session_id: str = Field(..., description="Story session ID")
    voice_file_path: str = Field(
        ...,
        description="Path to narrator voice sample file"
    )

    @validator('voice_file_path')
    def validate_narrator_voice_file(cls, value):  # pylint: disable=no-self-argument
        """Validate narrator voice file."""
        if not value.endswith(('.wav', '.mp3', '.flac')):
            raise ValueError('Narrator voice file must be audio format (.wav, .mp3, .flac)')
        return value


class GenerateStoryRequest(BaseModel):
    """Request to generate story audio with storytelling customizations."""
    session_id: str = Field(..., description="Story session ID")
    story_text: str = Field(
        ...,
        min_length=10,
        max_length=50000,  # Extended for long story support
        description="Story text to convert to speech (10-50000 characters for long stories)"
    )
    output_format: str = Field(default="wav", description="Audio output format")
    combine_segments: bool = Field(
        default=True,
        description="Whether to combine story segments into single file"
    )

    @validator('story_text')
    def validate_story_text(cls, value):  # pylint: disable=no-self-argument
        """Validate story text content."""
        if not value.strip():
            raise ValueError('Story text cannot be empty or only whitespace')

        # Check for reasonable story content (has dialogue or narrative structure)
        text_lower = value.lower()
        dialogue_markers = ['"', "'", 'said', 'replied', 'asked']
        has_dialogue = any(marker in text_lower for marker in dialogue_markers)
        has_narrative = len(value.split('.')) > 2  # At least a few sentences
        if not (has_dialogue or has_narrative):
            raise ValueError(
                'Story text should contain dialogue or narrative structure for best results'
            )

        return value


# Response Models

class StorySessionInfo(BaseModel):
    """Information about a story session."""
    session_id: str
    created_at: float
    last_used: float
    has_config: bool
    character_count: int
    characters: List[str]
    has_narrator: bool
    language: Optional[str]


class CreateStorySessionResponse(BaseModel):
    """Response for creating a story session."""
    success: bool
    session_id: str
    message: str
    session_info: Optional[StorySessionInfo] = None


class ConfigureStorySessionResponse(BaseModel):
    """Response for configuring a story session."""
    success: bool
    message: str
    config_summary: Optional[Dict[str, Any]] = None
    xtts_params: Optional[Dict[str, Any]] = None


class AddCharacterVoiceResponse(BaseModel):
    """Response for adding character voice."""
    success: bool
    message: str
    character_name: Optional[str] = None
    voice_files_count: Optional[int] = None


class SetNarratorVoiceResponse(BaseModel):
    """Response for setting narrator voice."""
    success: bool
    message: str
    narrator_voice_file: Optional[str] = None


class StorySegmentInfo(BaseModel):
    """Information about a generated story segment."""
    segment_index: int
    filename: str
    character: Optional[str]
    segment_type: str  # "dialogue" or "narrative"
    processing_time: float
    file_size: int


class StoryMetadata(BaseModel):
    """Metadata about the generated story."""
    total_segments: int
    has_dialogue: bool
    characters_used: List[str]
    genre: Optional[str]
    language: str


class GenerateStoryResponse(BaseModel):
    """Response for story audio generation."""
    success: bool
    message: Optional[str] = None
    session_id: str
    segments_generated: int
    total_processing_time: float
    audio_segments: List[StorySegmentInfo]
    combined_audio_url: Optional[str] = None
    story_metadata: StoryMetadata
    # For compatibility with existing audio serving
    audio_url: Optional[str] = None  # Main audio file URL
    audio_size: Optional[int] = None  # Total audio size


class StoryPresetsInfo(BaseModel):
    """Information about available story presets."""
    name: str
    description: str


class AvailablePresetsResponse(BaseModel):
    """Response with available storytelling presets."""
    genres: Dict[str, StoryPresetsInfo]
    moods: Dict[str, StoryPresetsInfo]
    languages: List[Dict[str, str]]


class SessionStatusResponse(BaseModel):
    """Response with session status information."""
    success: bool
    session_info: Optional[StorySessionInfo] = None
    error: Optional[str] = None


# Enhanced TTS Request (backward compatible extension)

class EnhancedTTSRequest(BaseModel):
    """Enhanced TTS request with optional storytelling features."""
    # Original TTS fields (backward compatible)
    text: str = Field(
        ...,
        min_length=1,
        max_length=5000,  # Increased for storytelling
        description="Text to convert to speech"
    )
    voice_description: str = Field(
        default="default",
        description="Voice characteristics description"
    )
    language: str = Field(default="en", description="Language code")
    output_format: str = Field(default="wav", description="Audio output format")
    speed: float = Field(default=1.0, ge=0.1, le=2.0, description="Speech speed multiplier")
    # Optional storytelling enhancements
    storytelling_mode: bool = Field(
        default=False,
        description="Enable storytelling optimizations"
    )
    story_genre: Optional[StoryGenreEnum] = Field(
        None,
        description="Story genre for automatic optimization"
    )
    story_mood: Optional[StoryMoodEnum] = Field(
        None,
        description="Story mood for voice adjustment"
    )
    character_name: Optional[str] = Field(
        None,
        description="Character name for voice consistency"
    )

    @validator('text')
    def text_must_not_be_empty(cls, value):  # pylint: disable=no-self-argument
        """Validate that text is not empty or whitespace."""
        if not value.strip():
            raise ValueError('Text cannot be empty or only whitespace')
        return value


# Error Models

class StorytellingError(BaseModel):
    """Storytelling-specific error response."""
    error_type: str
    message: str
    details: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None


class StorytellingErrorResponse(BaseModel):
    """Response for storytelling errors."""
    success: bool = False
    error: StorytellingError
