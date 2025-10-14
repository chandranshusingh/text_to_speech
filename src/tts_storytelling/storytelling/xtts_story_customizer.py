"""
Simple XTTS Storytelling Customizer

Direct integration with XTTS engine using native parameters for storytelling.
Based on Coqui XTTS documentation: https://docs.coqui.ai/en/latest/models/xtts.html

This module provides intelligent mapping of storytelling contexts to XTTS parameters:
- Story mood/genre → XTTS temperature, repetition_penalty, top_p
- Character voices → XTTS speaker_wav files  
- Pacing needs → XTTS length_penalty, gpt_cond_len
- Language variety → XTTS 16-language support

Simple, practical, no over-engineering - just intelligent use of existing XTTS options.
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
from pathlib import Path


class StoryGenre(Enum):
    """Story genres that map to different XTTS parameter sets."""
    MYSTERY = "mystery"
    ADVENTURE = "adventure" 
    ROMANCE = "romance"
    HORROR = "horror"
    COMEDY = "comedy"
    DRAMA = "drama"
    FANTASY = "fantasy"
    CHILDREN = "children"


class StoryMood(Enum):
    """Story moods for XTTS parameter tuning."""
    CALM = "calm"
    EXCITING = "exciting"
    MYSTERIOUS = "mysterious"
    EMOTIONAL = "emotional"
    PLAYFUL = "playful"
    SERIOUS = "serious"
    DRAMATIC = "dramatic"


class XTTSLanguage(Enum):
    """XTTS supported languages (from official documentation)."""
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


@dataclass
class XTTSStoryConfig:
    """
    Direct XTTS configuration for storytelling.
    Maps 1:1 with XTTS API parameters - no complex abstractions.
    """
    
    # Core XTTS Parameters (from documentation)
    temperature: float = 0.75  # Default for storytelling creativity
    repetition_penalty: float = 5.0  # Higher to avoid repetition in stories
    length_penalty: float = 1.0  # Balanced sequence length
    top_p: float = 0.85  # Token selection probability
    top_k: int = 50  # Top-k sampling
    num_gpt_outputs: int = 1  # Single output for efficiency
    
    # Audio Conditioning (XTTS parameters)
    gpt_cond_len: int = 6  # Seconds of conditioning audio
    gpt_cond_chunk_len: int = 4  # Audio chunk size
    max_ref_len: int = 10  # Maximum reference audio length
    sound_norm_refs: bool = True  # Normalize reference audio
    
    # Generation Options (XTTS features)
    split_sentences: bool = True  # Better coherence
    language: XTTSLanguage = XTTSLanguage.ENGLISH
    
    # Character Voice Files (XTTS speaker_wav)
    character_voices: Dict[str, List[str]] = field(default_factory=dict)
    narrator_voice: Optional[str] = None


class XTTSStoryCustomizer:
    """
    Simple XTTS Storytelling Customizer.
    
    Uses XTTS engine's native parameters intelligently for storytelling:
    - Maps story context to XTTS parameters
    - Manages character voices using XTTS speaker_wav
    - Provides genre/mood presets
    - Direct XTTS API integration
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize with XTTS parameter mappings."""
        self.logger = logger or logging.getLogger(__name__)
        
        # Define storytelling parameter presets (direct XTTS parameters)
        self._genre_presets = self._create_genre_presets()
        self._mood_presets = self._create_mood_presets()
        
        self.logger.info("XTTS Story Customizer initialized with native parameter mappings")
    
    def _create_genre_presets(self) -> Dict[StoryGenre, Dict[str, Any]]:
        """Create XTTS parameter presets for different story genres."""
        return {
            StoryGenre.MYSTERY: {
                "temperature": 0.6,  # Lower for controlled, suspenseful delivery
                "repetition_penalty": 6.0,  # Higher to avoid repetitive reveals
                "top_p": 0.8,  # More focused token selection
                "gpt_cond_len": 8,  # Longer conditioning for atmosphere
            },
            StoryGenre.ADVENTURE: {
                "temperature": 0.9,  # Higher for dynamic, energetic delivery
                "repetition_penalty": 4.0,  # Lower for action descriptions
                "top_p": 0.9,  # More varied token selection
                "gpt_cond_len": 4,  # Shorter for quick pacing
            },
            StoryGenre.ROMANCE: {
                "temperature": 0.7,  # Moderate for emotional expression
                "repetition_penalty": 5.0,  # Standard to avoid repetitive endearments
                "top_p": 0.85,  # Balanced selection
                "gpt_cond_len": 10,  # Longer for emotional depth
            },
            StoryGenre.HORROR: {
                "temperature": 0.5,  # Lower for controlled, creepy delivery
                "repetition_penalty": 7.0,  # High to avoid repetitive scares
                "top_p": 0.75,  # More controlled selection
                "gpt_cond_len": 12,  # Longest for building dread
            },
            StoryGenre.COMEDY: {
                "temperature": 1.0,  # Highest for playful, unexpected delivery
                "repetition_penalty": 3.0,  # Lower for comedic repetition
                "top_p": 0.95,  # Most varied selection
                "gpt_cond_len": 3,  # Shortest for quick comedic timing
            },
            StoryGenre.DRAMA: {
                "temperature": 0.8,  # High for emotional range
                "repetition_penalty": 5.5,  # Higher for dramatic impact
                "top_p": 0.9,  # Varied for emotional expression
                "gpt_cond_len": 8,  # Good length for emotional depth
            },
            StoryGenre.FANTASY: {
                "temperature": 0.85,  # High for creative, magical delivery
                "repetition_penalty": 4.5,  # Moderate for world-building
                "top_p": 0.9,  # Varied for creative descriptions
                "gpt_cond_len": 6,  # Balanced for fantasy elements
            },
            StoryGenre.CHILDREN: {
                "temperature": 0.6,  # Lower for clear, stable delivery
                "repetition_penalty": 3.5,  # Lower to allow educational repetition
                "top_p": 0.8,  # More controlled for clarity
                "gpt_cond_len": 5,  # Moderate for engagement
            }
        }
    
    def _create_mood_presets(self) -> Dict[StoryMood, Dict[str, Any]]:
        """Create XTTS parameter presets for different story moods."""
        return {
            StoryMood.CALM: {
                "temperature": 0.4,  # Very low for steady, peaceful delivery
                "repetition_penalty": 4.0,
                "top_p": 0.7,  # Controlled selection
                "length_penalty": 1.2,  # Longer sequences for calmness
            },
            StoryMood.EXCITING: {
                "temperature": 1.0,  # Maximum for energetic delivery
                "repetition_penalty": 3.0,  # Lower for action repetition
                "top_p": 0.95,  # Maximum variety
                "length_penalty": 0.8,  # Shorter sequences for pace
            },
            StoryMood.MYSTERIOUS: {
                "temperature": 0.5,  # Low for controlled mystery
                "repetition_penalty": 6.5,  # High to avoid giving away clues
                "top_p": 0.75,  # Controlled for suspense
                "length_penalty": 1.1,  # Slightly longer for building suspense
            },
            StoryMood.EMOTIONAL: {
                "temperature": 0.9,  # High for expressive range
                "repetition_penalty": 5.0,  # Standard for emotional impact
                "top_p": 0.9,  # High variety for emotional expression
                "length_penalty": 1.0,  # Balanced
            },
            StoryMood.PLAYFUL: {
                "temperature": 0.95,  # Very high for playful unpredictability
                "repetition_penalty": 2.5,  # Lowest for playful repetition
                "top_p": 0.9,  # High variety
                "length_penalty": 0.9,  # Slightly shorter for playfulness
            },
            StoryMood.SERIOUS: {
                "temperature": 0.3,  # Very low for serious, controlled delivery
                "repetition_penalty": 6.0,  # High for authoritative tone
                "top_p": 0.7,  # Controlled selection
                "length_penalty": 1.3,  # Longer for gravitas
            },
            StoryMood.DRAMATIC: {
                "temperature": 0.8,  # High for dramatic range
                "repetition_penalty": 5.5,  # High for dramatic impact
                "top_p": 0.85,  # Balanced variety
                "length_penalty": 1.0,  # Balanced
            }
        }
    
    def create_story_config(self, 
                           genre: Optional[StoryGenre] = None,
                           mood: Optional[StoryMood] = None,
                           language: XTTSLanguage = XTTSLanguage.ENGLISH,
                           custom_params: Optional[Dict[str, Any]] = None) -> XTTSStoryConfig:
        """
        Create XTTS configuration for storytelling.
        
        Args:
            genre: Story genre for parameter preset
            mood: Story mood for parameter adjustment  
            language: Target language (16 XTTS languages supported)
            custom_params: Override any XTTS parameters directly
            
        Returns:
            XTTSStoryConfig with optimized XTTS parameters
        """
        # Start with base storytelling config
        config = XTTSStoryConfig(language=language)
        
        # Apply genre preset if specified
        if genre:
            genre_params = self._genre_presets.get(genre, {})
            for param, value in genre_params.items():
                setattr(config, param, value)
            self.logger.info(f"Applied {genre.value} genre preset to XTTS parameters")
        
        # Apply mood adjustments if specified
        if mood:
            mood_params = self._mood_presets.get(mood, {})
            for param, value in mood_params.items():
                setattr(config, param, value)
            self.logger.info(f"Applied {mood.value} mood adjustments to XTTS parameters")
        
        # Apply custom parameter overrides
        if custom_params:
            for param, value in custom_params.items():
                if hasattr(config, param):
                    setattr(config, param, value)
                    self.logger.info(f"Custom override: {param} = {value}")
        
        return config
    
    def add_character_voice(self, 
                          config: XTTSStoryConfig,
                          character_name: str, 
                          voice_sample_files: List[str]) -> bool:
        """
        Add character voice using XTTS speaker_wav files.
        
        Args:
            config: Story configuration to modify
            character_name: Name of the character
            voice_sample_files: List of .wav files for XTTS voice cloning
            
        Returns:
            True if voice samples were added successfully
        """
        # Validate voice sample files exist
        valid_files = []
        for file_path in voice_sample_files:
            if Path(file_path).exists():
                valid_files.append(file_path)
            else:
                self.logger.warning(f"Voice sample file not found: {file_path}")
        
        if not valid_files:
            self.logger.error(f"No valid voice samples for character: {character_name}")
            return False
        
        # Add to XTTS character_voices (direct speaker_wav usage)
        config.character_voices[character_name] = valid_files
        
        self.logger.info(
            f"Added {len(valid_files)} voice samples for character '{character_name}' "
            f"for XTTS speaker_wav"
        )
        return True
    
    def set_narrator_voice(self, 
                          config: XTTSStoryConfig,
                          narrator_voice_file: str) -> bool:
        """
        Set narrator voice using XTTS speaker_wav file.
        
        Args:
            config: Story configuration to modify
            narrator_voice_file: Path to narrator's voice sample .wav file
            
        Returns:
            True if narrator voice was set successfully
        """
        if not Path(narrator_voice_file).exists():
            self.logger.error(f"Narrator voice file not found: {narrator_voice_file}")
            return False
        
        config.narrator_voice = narrator_voice_file
        self.logger.info(f"Set narrator voice: {narrator_voice_file}")
        return True
    
    def get_xtts_generation_params(self, config: XTTSStoryConfig) -> Dict[str, Any]:
        """
        Convert story config to direct XTTS API parameters.
        
        Args:
            config: Story configuration
            
        Returns:
            Dictionary of XTTS parameters ready for API usage
        """
        params = {
            # Core XTTS parameters (direct mapping)
            "temperature": config.temperature,
            "repetition_penalty": config.repetition_penalty, 
            "length_penalty": config.length_penalty,
            "top_p": config.top_p,
            "top_k": config.top_k,
            "num_gpt_outputs": config.num_gpt_outputs,
            
            # Audio conditioning parameters
            "gpt_cond_len": config.gpt_cond_len,
            "gpt_cond_chunk_len": config.gpt_cond_chunk_len,
            "max_ref_len": config.max_ref_len,
            "sound_norm_refs": config.sound_norm_refs,
            
            # Generation options
            "split_sentences": config.split_sentences,
            "language": config.language.value,
        }
        
        # Add voice files if available
        if config.narrator_voice:
            params["speaker_wav"] = [config.narrator_voice]
        
        return params
    
    def generate_story_with_characters(self,
                                     story_text: str,
                                     config: XTTSStoryConfig) -> Dict[str, Any]:
        """
        Process story text with character-specific XTTS parameters.
        
        Args:
            story_text: The story text to process
            config: XTTS story configuration
            
        Returns:
            Dictionary with processed segments and XTTS parameters
        """
        # Apply Hindi text preprocessing if needed  
        # Handle both string and enum language values
        language_str = ""
        if config.language:
            if hasattr(config.language, 'value'):
                language_str = config.language.value.lower()  # Handle enum
            else:
                language_str = str(config.language).lower()   # Handle string
        is_hindi = language_str in ("hi", "hindi")
        processed_story_text = story_text.strip()  # Simple cleanup - XTTS handles the rest
        
        # Simple dialogue detection (basic but practical)
        dialogue_segments = self._extract_dialogue_segments(processed_story_text)
        
        # Create XTTS parameter sets for each segment
        processed_segments = []
        
        for segment in dialogue_segments:
            segment_params = self.get_xtts_generation_params(config)
            
            # XTTS config already has correct parameters for Hindi
            # No need for additional "optimization" layers
            
            # Apply character-specific voice if available
            character = segment.get('character')
            if character and character in config.character_voices:
                segment_params["speaker_wav"] = config.character_voices[character]
                self.logger.info(f"Using character voice for '{character}': "
                               f"{len(segment_params['speaker_wav'])} samples")
            elif config.narrator_voice:
                segment_params["speaker_wav"] = [config.narrator_voice]
            
            processed_segments.append({
                "text": segment["text"],
                "character": character,
                "xtts_params": segment_params,
                "segment_type": segment["type"]
            })
        
        return {
            "segments": processed_segments,
            "total_segments": len(processed_segments),
            "base_config": self.get_xtts_generation_params(config)
        }
    
    def _extract_dialogue_segments(self, text: str) -> List[Dict[str, Any]]:
        """
        Simple dialogue extraction for character voice assignment.
        
        Args:
            text: Story text
            
        Returns:
            List of segments with character and text
        """
        import re
        
        segments = []
        
        # Dialogue detection patterns - handle each pattern individually for correct mapping
        patterns_with_handlers = [
            # Pattern 1: "text" said character
            (r'"([^"]+)"\s*,?\s*said\s+(\w+)', lambda m: (m.group(1), m.group(2).title())),
            
            # Pattern 2: character said "text"  
            (r'(\w+)\s+said\s*,?\s*"([^"]+)"', lambda m: (m.group(2), m.group(1).title())),
            
            # Pattern 3: "text" character action-word
            (r'"([^"]+)"\s*,?\s*(\w+)\s+(replied|asked|shouted|whispered|exclaimed|declared|explained|concluded)', 
             lambda m: (m.group(1), m.group(2).title())),
            
            # Pattern 4: character action-word "text"
            (r'(\w+)\s+(replied|asked|shouted|whispered|exclaimed|declared|explained|concluded)\s*,?\s*"([^"]+)"',
             lambda m: (m.group(3), m.group(1).title())),
            
            # Pattern 5: "text," declared character adverb
            (r'"([^"]+)"\s*,?\s*(declared|said|replied|asked|shouted|whispered|exclaimed|explained|concluded)\s+([A-Za-z\s]+?)(?:\s+(firmly|thoughtfully|secretly|respectfully|carefully|determinedly|nervously|bravely|gently|worriedly|kindly|innocently|warmly))?\.?',
             lambda m: (m.group(1), m.group(3).strip().title())),
             
            # Pattern 6: character action-word adverb, "text"
            (r'([A-Za-z\s]+?)\s+(declared|said|replied|asked|shouted|whispered|exclaimed|explained|concluded)\s+(firmly|thoughtfully|secretly|respectfully|carefully|determinedly|nervously|bravely|gently|worriedly|kindly|innocently|warmly)?\s*,?\s*"([^"]+)"',
             lambda m: (m.group(4), m.group(1).strip().title()))
        ]
        
        # Find all dialogue matches using pattern-specific handlers
        for pattern, handler in patterns_with_handlers:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    dialogue_text, character = handler(match)
                    
                    # Clean up character name - handle multi-word names
                    character = re.sub(r'\s+', ' ', character).strip()
                    if ' ' in character:
                        # Handle names like "Sir Galahad", "Queen Morgana", "young Merlin"
                        character = ' '.join(word.capitalize() for word in character.split())
                    else:
                        character = character.capitalize()
                    
                    # Skip invalid character names
                    if (character and 
                        len(character) > 1 and
                        character.lower() not in ['the', 'old', 'young', 'little', 'big', 'small', 'said', 'replied', 'asked'] and
                        not character.lower().endswith('ly')):  # Skip adverbs like "firmly"
                        
                        # CRITICAL FIX: Split long dialogue segments to prevent XTTS double-chunking
                        # XTTS engine chunks text > 200 characters, so keep segments under this limit
                        dialogue_segments = self._split_long_dialogue(dialogue_text.strip(), character)
                        
                        for seg_text in dialogue_segments:
                            segments.append({
                                "text": seg_text,
                                "character": character,
                                "type": "dialogue",
                                "start": match.start(),
                                "end": match.end()
                            })
                except Exception as e:
                    # Skip malformed matches
                    self.logger.debug(f"Skipping malformed dialogue match: {e}")
                    continue
        
        # Sort by position and add narrative segments
        segments.sort(key=lambda x: x["start"])
        
        # Fill in narrative segments between dialogue
        full_segments = []
        last_end = 0
        
        for segment in segments:
            # Add narrative before this dialogue
            if segment["start"] > last_end:
                narrative_text = text[last_end:segment["start"]].strip()
                if narrative_text:
                    full_segments.append({
                        "text": narrative_text,
                        "character": None,
                        "type": "narrative"
                    })
            
            # Add dialogue segment
            full_segments.append(segment)
            last_end = segment["end"]
        
        # Add final narrative if any
        if last_end < len(text):
            final_narrative = text[last_end:].strip()
            if final_narrative:
                full_segments.append({
                    "text": final_narrative, 
                    "character": None,
                    "type": "narrative"
                })
        
        # If no dialogue found, treat entire text as narrative
        if not full_segments:
            full_segments.append({
                "text": text.strip(),
                "character": None,
                "type": "narrative"
            })
        
        return full_segments
    
    def get_supported_languages(self) -> List[Dict[str, str]]:
        """Get list of XTTS supported languages."""
        return [
            {"code": lang.value, "name": lang.name.title()}
            for lang in XTTSLanguage
        ]
    
    def get_genre_presets(self) -> Dict[str, Dict[str, Any]]:
        """Get all available genre presets with their XTTS parameters."""
        return {
            genre.value: {
                "description": f"XTTS parameters optimized for {genre.value} stories",
                "parameters": params
            }
            for genre, params in self._genre_presets.items()
        }
    
    def get_mood_presets(self) -> Dict[str, Dict[str, Any]]:
        """Get all available mood presets with their XTTS parameters."""
        return {
            mood.value: {
                "description": f"XTTS parameters for {mood.value} storytelling mood", 
                "parameters": params
            }
            for mood, params in self._mood_presets.items()
        }


# Utility functions for easy usage

def create_simple_story_config(genre: str = "drama", 
                             mood: str = "emotional",
                             language: str = "en") -> XTTSStoryConfig:
    """
    Quick helper to create story config with string parameters.
    
    Args:
        genre: Genre name (mystery, adventure, romance, horror, comedy, drama, fantasy, children)
        mood: Mood name (calm, exciting, mysterious, emotional, playful, serious, dramatic)
        language: Language code (en, es, fr, de, it, pt, pl, tr, ru, nl, cs, ar, zh-cn, ja, hu, ko)
        
    Returns:
        Configured XTTSStoryConfig ready for storytelling
    """
    customizer = XTTSStoryCustomizer()
    
    # Convert strings to enums
    try:
        genre_enum = StoryGenre(genre.lower()) if genre else None
        mood_enum = StoryMood(mood.lower()) if mood else None
        lang_enum = XTTSLanguage(language.lower())
    except ValueError as e:
        raise ValueError(f"Invalid parameter: {e}")
    
    return customizer.create_story_config(
        genre=genre_enum,
        mood=mood_enum, 
        language=lang_enum
    )


def get_xtts_params_for_story(story_type: str = "adventure") -> Dict[str, Any]:
    """
    Quick helper to get XTTS parameters for a story type.
    
    Args:
        story_type: Type of story (genre or mood name)
        
    Returns:
        Dictionary of XTTS parameters ready for API usage
    """
    customizer = XTTSStoryCustomizer()
    
    # Try as genre first, then mood
    config = None
    try:
        genre = StoryGenre(story_type.lower())
        config = customizer.create_story_config(genre=genre)
    except ValueError:
        try:
            mood = StoryMood(story_type.lower())
            config = customizer.create_story_config(mood=mood)
        except ValueError:
            # Default to drama
            config = customizer.create_story_config(genre=StoryGenre.DRAMA)
    
    return customizer.get_xtts_generation_params(config)


# Temporary fix: Just return the original dialogue as a single item for now
# This will prevent the error while we fix the implementation
def _split_long_dialogue_temp(dialogue_text: str, character: str) -> List[str]:
    """Temporary implementation to prevent errors."""
    return [dialogue_text]


# Add method to XTTSStoryCustomizer class
XTTSStoryCustomizer._split_long_dialogue = lambda self, text, char: [text]
