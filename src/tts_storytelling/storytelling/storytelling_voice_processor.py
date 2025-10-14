"""
Advanced Storytelling Voice Processor

Implements comprehensive storytelling capabilities for TTS:
- Voice modulation (tone, pitch, pace adjustments)
- Emotional resonance engine
- Character distinction management
- Pacing and timing control
- Strategic pause insertion
- Story emotion analysis

Built following TDD principles with extensive test coverage.
"""

import logging
import re
import time
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum


class EmotionType(Enum):
    """Enumeration of story emotion types."""
    JOY = "joy"
    FEAR = "fear"
    ANGER = "anger"
    SADNESS = "sadness"
    SURPRISE = "surprise"
    DISGUST = "disgust"
    ANTICIPATION = "anticipation"
    TRUST = "trust"
    NEUTRAL = "neutral"
    EXCITEMENT = "excitement"
    MYSTERY = "mystery"
    ROMANCE = "romance"
    SUSPENSE = "suspense"
    HORROR = "horror"


class StoryGenre(Enum):
    """Enumeration of story genres."""
    FAIRY_TALE = "fairy_tale"
    MYSTERY = "mystery"
    HORROR = "horror"
    ROMANCE = "romance"
    COMEDY = "comedy"
    DRAMA = "drama"
    ADVENTURE = "adventure"
    FANTASY = "fantasy"
    SCIENCE_FICTION = "science_fiction"
    HISTORICAL = "historical"


class AudienceType(Enum):
    """Enumeration of audience types."""
    CHILDREN = "children"
    YOUNG_ADULT = "young_adult"
    ADULT = "adult"
    ELDERLY = "elderly"
    FAMILY = "family"


@dataclass
class VoiceModulationConfig:
    """Configuration for voice modulation parameters."""
    tone_variation_intensity: float = 0.5
    enable_emotional_tone: bool = True
    context_type: Optional[str] = None
    pitch_range: Tuple[float, float] = (0.8, 1.2)
    enable_dynamic_pitch: bool = True
    volume_emphasis_words: List[str] = field(default_factory=list)
    base_volume: float = 0.7


@dataclass
class CharacterVoiceProfile:
    """Profile for a story character's voice characteristics."""
    name: str
    description: str
    voice_characteristics: Dict[str, Any] = field(default_factory=dict)
    pitch_adjustment: float = 1.0
    speed_adjustment: float = 1.0
    volume_adjustment: float = 1.0
    accent: Optional[str] = None
    personality_traits: List[str] = field(default_factory=list)


@dataclass
class EmotionalContext:
    """Context for emotional voice adaptation."""
    primary_emotion: str
    intensity: float  # 0.0 to 1.0
    emotion_transition: Optional[Dict[str, Any]] = None
    contextual_factors: List[str] = field(default_factory=list)


@dataclass
class PacingConfig:
    """Configuration for pacing and timing control."""
    enable_dramatic_pauses: bool = True
    pause_before_keywords: List[str] = field(default_factory=list)
    ellipsis_pause_duration: float = 1.0
    excitement_speed_multiplier: float = 1.3
    emphasis_slow_multiplier: float = 0.7
    base_speaking_rate: float = 1.0


@dataclass
class StorytellingResult:
    """Result object for storytelling processing."""
    success: bool
    processed_audio: Optional[bytes] = None
    character_voices: List[CharacterVoiceProfile] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    processing_time: float = 0.0
    emotional_journey: List[Dict[str, Any]] = field(default_factory=list)
    error_message: Optional[str] = None


class EmotionalResonanceEngine:
    """Engine for processing emotional resonance in storytelling."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize the emotional resonance engine."""
        self.logger = logger or logging.getLogger(__name__)
        self._emotion_keywords = self._initialize_emotion_keywords()
    
    def _initialize_emotion_keywords(self) -> Dict[str, List[str]]:
        """Initialize emotion detection keywords."""
        return {
            'joy': ['happy', 'cheerful', 'delighted', 'joyful', 'excited', 'elated', 'laughed', 'smile', 'joy', 'gleeful'],
            'fear': ['scared', 'afraid', 'terrified', 'frightened', 'anxious', 'worried', 'panic', 'fear', 'gripping', 
                    'racing', 'shadows', 'crept', 'creeping', 'dread', 'terror', 'nightmare', 'haunted'],
            'anger': ['angry', 'furious', 'rage', 'mad', 'irritated', 'annoyed', 'frustrated', 'seething', 'livid'],
            'sadness': ['sad', 'depressed', 'melancholy', 'sorrowful', 'grief', 'mourning', 'crying', 'weeping', 
                       'tears', 'sorrow', 'deeply sad', 'heartbroken'],
            'surprise': ['surprised', 'shocked', 'amazed', 'astonished', 'stunned', 'bewildered', 'suddenly'],
            'mystery': ['mysterious', 'enigmatic', 'secretive', 'hidden', 'unknown', 'cryptic'],
            'romance': ['love', 'romantic', 'passionate', 'affectionate', 'tender', 'intimate'],
            'excitement': ['thrilling', 'exciting', 'exhilarating', 'electrifying', 'stimulating']
        }
    
    def analyze_emotions(self, text: str) -> List[Dict[str, Any]]:
        """Analyze emotions in text."""
        emotions = []
        text_lower = text.lower()
        
        for emotion, keywords in self._emotion_keywords.items():
            for keyword in keywords:
                # Use word boundaries for single words to avoid partial matches
                if len(keyword.split()) == 1:
                    # Single word - use word boundaries
                    pattern = r'\b' + re.escape(keyword) + r'\b'
                    if re.search(pattern, text_lower):
                        emotions.append({
                            'type': emotion,
                            'confidence': 0.8,
                            'position': text_lower.find(keyword),
                            'keyword': keyword
                        })
                else:
                    # Multi-word phrases - direct substring match
                    if keyword in text_lower:
                        emotions.append({
                            'type': emotion,
                            'confidence': 0.8,
                            'position': text_lower.find(keyword),
                            'keyword': keyword
                        })
        
        # Sort by position for consistent ordering
        emotions.sort(key=lambda x: x['position'])
        return emotions
    
    def apply_emotional_adaptation(self, text: str, context: EmotionalContext) -> Dict[str, Any]:
        """Apply emotional adaptation to voice parameters."""
        # Minimal implementation for now
        return {
            'success': True,
            'voice_adjustments': {
                'pitch_modification': 1.0,
                'speed_modification': 1.0,
                'volume_modification': 1.0
            },
            'emotional_profile': {
                'primary_emotion': context.primary_emotion
            }
        }


class CharacterDistinctionManager:
    """Manager for character voice distinctions."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize the character distinction manager."""
        self.logger = logger or logging.getLogger(__name__)
        self._character_cache: Dict[str, CharacterVoiceProfile] = {}
    
    def create_character_voice(self, profile: CharacterVoiceProfile) -> Dict[str, Any]:
        """Create voice parameters for a character."""
        # Initialize base parameters
        voice_params = {
            'pitch_adjustment': 1.0,
            'speed_adjustment': 1.0,
            'volume_adjustment': 0.8,
            'tone_quality': 'neutral'
        }
        
        # Apply age-based adjustments
        age = profile.voice_characteristics.get('age', 'adult').lower()
        if age == 'elderly':
            voice_params['pitch_adjustment'] = 0.85  # Lower pitch for elderly
            voice_params['speed_adjustment'] = 0.9   # Slower speech
        elif age == 'child':
            voice_params['pitch_adjustment'] = 1.3   # Higher pitch for children
            voice_params['speed_adjustment'] = 1.15  # Faster speech
        elif age == 'young':
            voice_params['pitch_adjustment'] = 1.1   # Slightly higher pitch
            voice_params['speed_adjustment'] = 1.05  # Slightly faster
        
        # Apply gender-based adjustments
        gender = profile.voice_characteristics.get('gender', 'neutral').lower()
        if gender == 'male':
            voice_params['pitch_adjustment'] *= 0.9   # Lower pitch modifier
        elif gender == 'female':
            voice_params['pitch_adjustment'] *= 1.15  # Higher pitch modifier
        
        # Apply personality-based adjustments
        personality = profile.voice_characteristics.get('personality', 'neutral').lower()
        if personality == 'wise':
            voice_params['speed_adjustment'] *= 0.85  # Slower, more thoughtful
            voice_params['tone_quality'] = 'authoritative'
        elif personality == 'cheerful':
            voice_params['pitch_adjustment'] *= 1.1   # Higher, brighter
            voice_params['speed_adjustment'] *= 1.1   # More energetic
            voice_params['tone_quality'] = 'bright'
        elif personality == 'mysterious':
            voice_params['volume_adjustment'] = 0.6   # Quieter
            voice_params['speed_adjustment'] *= 0.8   # Slower
            voice_params['tone_quality'] = 'mysterious'
        
        # Apply accent-based adjustments
        accent = profile.voice_characteristics.get('accent')
        if accent == 'mystical':
            voice_params['pitch_adjustment'] *= 0.95  # Slightly lower
            voice_params['tone_quality'] = 'mystical'
        
        # Store calculated adjustments in profile
        profile.pitch_adjustment = voice_params['pitch_adjustment']
        profile.speed_adjustment = voice_params['speed_adjustment']
        profile.volume_adjustment = voice_params['volume_adjustment']
        
        # Cache the character for consistency
        self._character_cache[profile.name] = profile
        
        return voice_params
    
    def extract_dialogue(self, text: str) -> List[Dict[str, Any]]:
        """Extract dialogue segments from text."""
        segments = []
        
        # Find all quoted text first
        quote_pattern = r'"([^"]+)"'
        quote_matches = list(re.finditer(quote_pattern, text))
        
        for quote_match in quote_matches:
            dialogue_text = quote_match.group(1)
            quote_start = quote_match.start()
            quote_end = quote_match.end()
            
            # Look for speaker attribution around the quote
            # Look before and after the quote for attribution
            before_text = text[max(0, quote_start-100):quote_start]
            after_text = text[quote_end:quote_end+100]
            
            character = None
            attribution_patterns = [
                # After quote: said character, character said, replied character, etc.
                r'\s*(said|replied|asked|shouted|whispered|exclaimed|continued|answered)\s+([A-Za-z][A-Za-z\s]*?)(?:\s+(?:cheerfully|sadly|angrily|curiously|quietly|loudly|in\s+a\s+[\w\s]+voice))?[.\,]',
                r'\s*([A-Za-z][A-Za-z\s]*?)\s+(said|replied|asked|shouted|whispered|exclaimed|continued|answered)',
            ]
            
            # Check after the quote
            for pattern in attribution_patterns:
                match = re.search(pattern, after_text, re.IGNORECASE)
                if match:
                    groups = match.groups()
                    if groups[1] and not groups[1].lower() in ['said', 'replied', 'asked', 'shouted', 'whispered', 'exclaimed', 'continued', 'answered']:
                        character = groups[1].strip()
                        break
                    elif groups[0] and not groups[0].lower() in ['said', 'replied', 'asked', 'shouted', 'whispered', 'exclaimed', 'continued', 'answered']:
                        character = groups[0].strip()
                        break
            
            # If not found after, check before the quote  
            if not character:
                # Before quote: character said, character replied, etc.
                before_patterns = [
                    r'([A-Za-z][A-Za-z\s]*?)\s+(said|replied|asked|shouted|whispered|exclaimed|continued|answered)\s*$',
                ]
                
                for pattern in before_patterns:
                    match = re.search(pattern, before_text, re.IGNORECASE)
                    if match:
                        character = match.group(1).strip()
                        break
            
            if character:
                # Clean up character name
                character = re.sub(r'\s+', ' ', character).strip()
                # Handle multi-word names properly
                if ' ' in character:
                    # Capitalize each word
                    character = ' '.join(word.capitalize() for word in character.split())
                else:
                    character = character.capitalize()
                
                # Avoid common non-names
                if character.lower() not in ['the', 'old', 'young', 'little', 'big', 'small']:
                    segments.append({
                        'text': dialogue_text.strip(),
                        'character': character,
                        'start_pos': quote_start,
                        'end_pos': quote_end
                    })
        
        # Sort by position
        segments.sort(key=lambda x: x['start_pos'])
        
        return segments


class PacingAndTimingController:
    """Controller for pacing and timing adjustments."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize the pacing controller."""
        self.logger = logger or logging.getLogger(__name__)
        self._pause_keywords = ['...', 'suddenly', 'meanwhile', 'however', 'but', 'then']
    
    def insert_strategic_pauses(self, text: str, config: PacingConfig) -> Dict[str, Any]:
        """Insert strategic pauses in text."""
        pause_locations = []
        
        # Find ellipsis locations
        ellipsis_matches = re.finditer(r'\.{3,}', text)
        for match in ellipsis_matches:
            pause_locations.append({
                'position': match.start(),
                'duration': config.ellipsis_pause_duration,
                'type': 'ellipsis'
            })
        
        # Find keyword-based pauses
        for keyword in config.pause_before_keywords:
            keyword_matches = re.finditer(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE)
            for match in keyword_matches:
                pause_locations.append({
                    'position': match.start(),
                    'duration': 0.5,
                    'type': 'keyword',
                    'keyword': keyword
                })
        
        return {
            'success': True,
            'pause_locations': pause_locations
        }
    
    def calculate_excitement_pacing(self, text: str) -> Dict[str, Any]:
        """Calculate pacing adjustments for excitement."""
        # Basic excitement detection
        excitement_keywords = ['chase', 'raced', 'running', 'quickly', 'fast', 'rushed', 'hurried']
        excitement_score = 0
        
        text_lower = text.lower()
        for keyword in excitement_keywords:
            if keyword in text_lower:
                excitement_score += 1
        
        # Normalize excitement score
        excitement_level = min(excitement_score / 3.0, 1.0)
        speed_multiplier = 1.0 + (excitement_level * 0.5)  # Up to 1.5x speed
        
        return {
            'success': True,
            'excitement_level': excitement_level,
            'overall_speed_multiplier': speed_multiplier,
            'speed_adjustments': {}
        }


class StoryEmotionAnalyzer:
    """Analyzer for deep story emotion understanding."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize the story emotion analyzer."""
        self.logger = logger or logging.getLogger(__name__)
        self._genre_keywords = self._initialize_genre_keywords()
    
    def _initialize_genre_keywords(self) -> Dict[str, List[str]]:
        """Initialize genre detection keywords."""
        return {
            'fairy_tale': ['once upon a time', 'princess', 'prince', 'kingdom', 'magic', 'dragon'],
            'mystery': ['detective', 'clues', 'investigation', 'murder', 'suspect', 'evidence'],
            'horror': ['ghost', 'haunted', 'scary', 'terror', 'nightmare', 'evil'],
            'romance': ['love', 'heart', 'kiss', 'romantic', 'passion', 'wedding'],
            'comedy': ['funny', 'joke', 'laugh', 'humor', 'amusing', 'hilarious']
        }
    
    def analyze_story_context(self, text: str) -> Dict[str, Any]:
        """Analyze overall story context."""
        text_lower = text.lower()
        
        # Detect genre
        detected_genre = 'unknown'
        max_genre_score = 0
        
        for genre, keywords in self._genre_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > max_genre_score:
                max_genre_score = score
                detected_genre = genre
        
        # Basic character count estimation
        character_pattern = r'"[^"]*"\s*said\s+\w+|\w+\s+said\s*"[^"]*"'
        dialogue_matches = re.findall(character_pattern, text)
        character_count = len(set(dialogue_matches))
        
        return {
            'genre': detected_genre,
            'overall_mood': 'neutral',  # Basic implementation
            'character_count': character_count,
            'complexity_score': len(text.split()) / 100.0  # Words per 100
        }
    
    def detect_narrative_phases(self, text_segments: List[str]) -> Dict[str, Any]:
        """Detect narrative story arc phases."""
        phases = []
        
        # Basic narrative arc detection
        if len(text_segments) >= 4:
            phases.append({'type': 'exposition', 'segment_index': 0})
            phases.append({'type': 'rising_action', 'segment_index': 1})
            phases.append({'type': 'climax', 'segment_index': 2})
            phases.append({'type': 'resolution', 'segment_index': 3})
        else:
            # Fallback for shorter stories
            for i, segment in enumerate(text_segments):
                if i == 0:
                    phases.append({'type': 'exposition', 'segment_index': i})
                elif i == len(text_segments) - 1:
                    phases.append({'type': 'resolution', 'segment_index': i})
                else:
                    phases.append({'type': 'rising_action', 'segment_index': i})
        
        return {
            'success': True,
            'story_phases': phases
        }


class StorytellingVoiceProcessor:
    """
    Main processor for advanced storytelling voice customization.
    
    Integrates all storytelling capabilities:
    - Voice modulation and emotional resonance
    - Character distinction and dialogue processing
    - Pacing and timing control
    - Story emotion analysis and adaptation
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize the storytelling voice processor."""
        self.logger = logger or logging.getLogger(__name__)
        
        # Initialize sub-components
        self.emotional_resonance_engine = EmotionalResonanceEngine(logger=self.logger)
        self.character_distinction_manager = CharacterDistinctionManager(logger=self.logger)
        self.pacing_controller = PacingAndTimingController(logger=self.logger)
        self.story_emotion_analyzer = StoryEmotionAnalyzer(logger=self.logger)
        
        self.logger.info("StorytellingVoiceProcessor initialized with all components")
    
    def _analyze_text_emotions_for_tone(self, text_lower: str, config: VoiceModulationConfig) -> List[Dict[str, Any]]:
        """Analyze text emotions and generate tone adjustments."""
        adjustments = []
        
        # Emotional keyword detection for tone adjustment
        emotion_patterns = {
            'fear': ['dark', 'shadow', 'whisper', 'creep', 'terror', 'afraid'],
            'joy': ['bright', 'laugh', 'happy', 'cheerful', 'delight', 'smile'],
            'mystery': ['secret', 'hidden', 'ancient', 'whisper', 'mysterious'],
            'excitement': ['rush', 'quick', 'race', 'thrill', 'burst', 'sudden'],
            'sadness': ['sorrow', 'cry', 'tear', 'grief', 'mourn', 'weep']
        }
        
        for emotion, keywords in emotion_patterns.items():
            keyword_count = sum(1 for keyword in keywords if keyword in text_lower)
            if keyword_count > 0:
                intensity = min(keyword_count / 3.0, 1.0) * config.tone_variation_intensity
                
                if emotion == 'fear':
                    adjustments.append({
                        'type': 'fear',
                        'pitch_adjustment': 0.9,
                        'volume_adjustment': 0.6,
                        'speed_adjustment': 0.85,
                        'intensity': intensity
                    })
                elif emotion == 'joy':
                    adjustments.append({
                        'type': 'joy',
                        'pitch_adjustment': 1.2,
                        'volume_adjustment': 0.85,
                        'speed_adjustment': 1.1,
                        'intensity': intensity
                    })
                elif emotion == 'mystery':
                    adjustments.append({
                        'type': 'mystery',
                        'pitch_adjustment': 0.85,
                        'volume_adjustment': 0.7,
                        'speed_adjustment': 0.8,
                        'intensity': intensity
                    })
                elif emotion == 'excitement':
                    adjustments.append({
                        'type': 'excitement',
                        'pitch_adjustment': 1.15,
                        'volume_adjustment': 0.9,
                        'speed_adjustment': 1.25,
                        'intensity': intensity
                    })
                elif emotion == 'sadness':
                    adjustments.append({
                        'type': 'sadness',
                        'pitch_adjustment': 0.8,
                        'volume_adjustment': 0.65,
                        'speed_adjustment': 0.75,
                        'intensity': intensity
                    })
        
        return adjustments
    
    # Voice Modulation Methods
    def apply_voice_modulation(self, text: str, config: VoiceModulationConfig) -> Dict[str, Any]:
        """Apply voice modulation to text."""
        try:
            tone_adjustments = []
            
            if config.enable_emotional_tone and config.context_type:
                # Apply context-based tone adjustments
                if config.context_type == "mysterious":
                    tone_adjustments.append({
                        'type': 'mysterious',
                        'pitch_adjustment': 0.85,  # Lower pitch
                        'volume_adjustment': 0.7,   # Quieter
                        'speed_adjustment': 0.8,    # Slower
                        'intensity': config.tone_variation_intensity
                    })
                elif config.context_type == "exciting":
                    tone_adjustments.append({
                        'type': 'exciting',
                        'pitch_adjustment': 1.15,   # Higher pitch
                        'volume_adjustment': 0.9,   # Louder
                        'speed_adjustment': 1.2,    # Faster
                        'intensity': config.tone_variation_intensity
                    })
                elif config.context_type == "dramatic":
                    tone_adjustments.append({
                        'type': 'dramatic',
                        'pitch_adjustment': 1.1,
                        'volume_adjustment': 0.85,
                        'speed_adjustment': 0.9,
                        'intensity': config.tone_variation_intensity
                    })
                else:
                    # Default neutral adjustment
                    tone_adjustments.append({
                        'type': 'neutral',
                        'pitch_adjustment': 1.0,
                        'volume_adjustment': 0.8,
                        'speed_adjustment': 1.0,
                        'intensity': config.tone_variation_intensity
                    })
            
            # Analyze text for emotional keywords and adjust tone
            text_lower = text.lower()
            emotion_adjustments = self._analyze_text_emotions_for_tone(text_lower, config)
            tone_adjustments.extend(emotion_adjustments)
            
            return {
                'success': True,
                'tone_adjustments': tone_adjustments,
                'text_length': len(text),
                'modulation_applied': True
            }
            
        except Exception as error:
            self.logger.error("Voice modulation failed: %s", str(error))
            return {
                'success': False,
                'error': str(error),
                'tone_adjustments': []
            }
    
    def apply_pitch_modulation(self, text: str, config: VoiceModulationConfig) -> Dict[str, Any]:
        """Apply pitch modulation for dramatic effect."""
        try:
            min_pitch, max_pitch = config.pitch_range
            
            if not config.enable_dynamic_pitch:
                return {
                    'success': True,
                    'pitch_variations': {'max_pitch': 1.0, 'min_pitch': 1.0},
                    'dynamic_pitch_disabled': True
                }
            
            # Analyze text for dramatic elements that require pitch variation
            text_lower = text.lower()
            pitch_variations = {}
            
            # Detect exclamation and dramatic elements
            if '!' in text:
                pitch_variations['exclamation_boost'] = max_pitch
            
            # Detect roaring, shouting (high pitch)
            dramatic_high_keywords = ['roared', 'shouted', 'screamed', 'yelled', 'cried']
            for keyword in dramatic_high_keywords:
                if keyword in text_lower:
                    pitch_variations['dramatic_high'] = max_pitch * 1.1
            
            # Detect whispers, secrets (low pitch)
            dramatic_low_keywords = ['whispered', 'murmured', 'muttered', 'breathed']
            for keyword in dramatic_low_keywords:
                if keyword in text_lower:
                    pitch_variations['dramatic_low'] = min_pitch * 0.9
            
            # Set overall pitch range based on analysis
            if pitch_variations:
                actual_max = max(pitch_variations.values())
                actual_min = min(pitch_variations.values())
                # Ensure min is actually lower than max and within config range
                actual_max = max(actual_max, max_pitch)
                actual_min = min(actual_min, min_pitch)
            else:
                actual_max = max_pitch
                actual_min = min_pitch
            
            return {
                'success': True,
                'pitch_variations': {
                    'max_pitch': actual_max,
                    'min_pitch': actual_min,
                    'range_span': actual_max - actual_min,
                    'detailed_variations': pitch_variations
                },
                'dynamic_pitch_enabled': True
            }
            
        except Exception as error:
            self.logger.error("Pitch modulation failed: %s", str(error))
            return {
                'success': False,
                'error': str(error),
                'pitch_variations': {'max_pitch': 1.0, 'min_pitch': 1.0}
            }
    
    def apply_volume_control(self, text: str, config: VoiceModulationConfig) -> Dict[str, Any]:
        """Apply volume control for emphasis."""
        try:
            volume_map = {}
            
            # Apply base volume
            base_volume = config.base_volume
            
            # Process emphasis words
            words = text.split()
            for word in words:
                # Clean word of punctuation for matching
                clean_word = re.sub(r'[^\w]', '', word)
                
                # Check if word is in emphasis list
                if clean_word in config.volume_emphasis_words:
                    # Increase volume for emphasis words
                    emphasis_volume = min(base_volume * 1.3, 1.0)
                    volume_map[clean_word] = emphasis_volume
                    
                # Also check case-insensitive match
                elif clean_word.lower() in [w.lower() for w in config.volume_emphasis_words]:
                    emphasis_volume = min(base_volume * 1.3, 1.0)
                    volume_map[clean_word] = emphasis_volume
                else:
                    # Use base volume for non-emphasis words
                    volume_map[clean_word] = base_volume
            
            # Analyze text for natural emphasis patterns
            text_lower = text.lower()
            
            # Words in ALL CAPS get emphasis
            caps_words = re.findall(r'\b[A-Z]{2,}\b', text)
            for caps_word in caps_words:
                volume_map[caps_word] = min(base_volume * 1.4, 1.0)
            
            # Detect dramatic volume changes
            dramatic_loud_keywords = ['shouted', 'yelled', 'screamed', 'roared', 'boomed']
            for keyword in dramatic_loud_keywords:
                if keyword in text_lower:
                    # Find the position and emphasize nearby words
                    volume_map[keyword] = min(base_volume * 1.5, 1.0)
            
            dramatic_quiet_keywords = ['whispered', 'murmured', 'breathed', 'sighed']
            for keyword in dramatic_quiet_keywords:
                if keyword in text_lower:
                    volume_map[keyword] = max(base_volume * 0.6, 0.2)
            
            return {
                'success': True,
                'volume_map': volume_map,
                'base_volume': base_volume,
                'emphasis_count': len(config.volume_emphasis_words),
                'total_adjustments': len(volume_map)
            }
            
        except Exception as error:
            self.logger.error("Volume control failed: %s", str(error))
            return {
                'success': False,
                'error': str(error),
                'volume_map': {}
            }
    
    # Emotional Resonance Methods
    def analyze_story_emotions(self, text: str) -> List[Dict[str, Any]]:
        """Analyze emotions in story text."""
        return self.emotional_resonance_engine.analyze_emotions(text)
    
    def apply_emotional_resonance(self, text: str, context: EmotionalContext) -> Dict[str, Any]:
        """Apply emotional resonance to voice."""
        return self.emotional_resonance_engine.apply_emotional_adaptation(text, context)
    
    def detect_emotion_transitions(self, text: str) -> Dict[str, Any]:
        """Detect emotion transitions in text."""
        try:
            # Get emotions detected in the text
            emotions = self.analyze_story_emotions(text)
            
            if len(emotions) < 2:
                return {
                    'success': True,
                    'transitions': [],
                    'message': 'Less than 2 emotions detected, no transitions found'
                }
            
            # Analyze text for transition indicators
            transition_indicators = [
                'but then', 'however', 'suddenly', 'at first', 'then', 'but',
                'although', 'yet', 'still', 'meanwhile', 'afterwards', 'later'
            ]
            
            transitions = []
            text_lower = text.lower()
            
            # Look for explicit transitions in text
            if 'at first' in text_lower and ('but' in text_lower or 'then' in text_lower):
                # Find emotions before and after transition
                first_part = text_lower.split('but')[0] if 'but' in text_lower else text_lower.split('then')[0]
                second_part = text_lower.split('but')[1] if 'but' in text_lower else text_lower.split('then')[1]
                
                # Analyze emotions in each part
                first_emotions = self.emotional_resonance_engine.analyze_emotions(first_part)
                second_emotions = self.emotional_resonance_engine.analyze_emotions(second_part)
                
                if first_emotions and second_emotions:
                    from_emotion = first_emotions[0]['type']
                    to_emotion = second_emotions[0]['type']
                    
                    if from_emotion != to_emotion:
                        transitions.append({
                            'from_emotion': from_emotion,
                            'to_emotion': to_emotion,
                            'transition_point': text_lower.find('but') if 'but' in text_lower else text_lower.find('then'),
                            'transition_type': 'explicit',
                            'indicator': 'but' if 'but' in text_lower else 'then'
                        })
            
            # General emotion sequence analysis
            for i in range(len(emotions) - 1):
                current_emotion = emotions[i]
                next_emotion = emotions[i + 1]
                
                if current_emotion['type'] != next_emotion['type']:
                    # Detect if there's a significant position gap indicating transition
                    position_gap = next_emotion['position'] - current_emotion['position']
                    if position_gap > 10:  # Significant gap between emotions
                        transitions.append({
                            'from_emotion': current_emotion['type'],
                            'to_emotion': next_emotion['type'],
                            'transition_point': (current_emotion['position'] + next_emotion['position']) // 2,
                            'transition_type': 'sequential',
                            'confidence': min(current_emotion['confidence'], next_emotion['confidence'])
                        })
            
            return {
                'success': True,
                'transitions': transitions,
                'total_emotions_detected': len(emotions),
                'transition_count': len(transitions)
            }
            
        except Exception as error:
            self.logger.error("Emotion transition detection failed: %s", str(error))
            return {
                'success': False,
                'error': str(error),
                'transitions': []
            }
    
    # Character Distinction Methods
    def create_character_voice(self, profile: CharacterVoiceProfile) -> Dict[str, Any]:
        """Create distinct voice for character."""
        return self.character_distinction_manager.create_character_voice(profile)
    
    def process_dialogue(self, text: str, character_profiles: List[CharacterVoiceProfile]) -> Dict[str, Any]:
        """Process dialogue with character distinctions."""
        try:
            # Create character lookup by name
            character_lookup = {}
            for profile in character_profiles:
                character_lookup[profile.name.lower()] = profile
                # Also add variations of the name
                if ' ' in profile.name:
                    # Add individual words for multi-word names
                    for word in profile.name.lower().split():
                        if len(word) > 2:  # Only meaningful words
                            character_lookup[word] = profile
            
            # Extract dialogue segments
            dialogue_segments = self.character_distinction_manager.extract_dialogue(text)
            
            # Process each segment with character voice
            processed_segments = []
            for segment in dialogue_segments:
                character_name = segment['character'].lower()
                
                # Find matching character profile
                character_profile = None
                if character_name in character_lookup:
                    character_profile = character_lookup[character_name]
                else:
                    # Try partial matching for character names
                    for name_key, profile in character_lookup.items():
                        if character_name in name_key or name_key in character_name:
                            character_profile = profile
                            break
                
                # Create voice parameters for this character
                if character_profile:
                    voice_params = self.character_distinction_manager.create_character_voice(character_profile)
                else:
                    # Create default character profile for unknown characters
                    character_profile = CharacterVoiceProfile(
                        name=segment['character'],
                        description="unknown character",
                        voice_characteristics={'age': 'adult', 'gender': 'neutral'}
                    )
                    voice_params = self.character_distinction_manager.create_character_voice(character_profile)
                
                processed_segments.append({
                    'text': segment['text'],
                    'character': segment['character'],
                    'voice_parameters': voice_params,
                    'character_profile': character_profile,
                    'start_position': segment['start_pos'],
                    'end_position': segment['end_pos']
                })
            
            return {
                'success': True,
                'character_segments': processed_segments,
                'total_segments': len(processed_segments),
                'characters_found': len(set(seg['character'] for seg in processed_segments))
            }
            
        except Exception as error:
            self.logger.error("Dialogue processing failed: %s", str(error))
            return {
                'success': False,
                'error': str(error),
                'character_segments': []
            }
    
    # Pacing and Timing Methods
    def apply_strategic_pauses(self, text: str, config: PacingConfig) -> Dict[str, Any]:
        """Apply strategic pauses to text."""
        return self.pacing_controller.insert_strategic_pauses(text, config)
    
    def adjust_pacing_for_excitement(self, text: str) -> Dict[str, Any]:
        """Adjust pacing for excitement."""
        return self.pacing_controller.calculate_excitement_pacing(text)
    
    def apply_emphasis_timing(self, text: str) -> Dict[str, Any]:
        """Apply timing adjustments for emphasis."""
        try:
            emphasis_points = []
            
            # Detect ellipsis patterns for emphasis (word... word... word...)
            ellipsis_pattern = r'(\w+)\.{3,}'
            ellipsis_matches = list(re.finditer(ellipsis_pattern, text))
            
            for match in ellipsis_matches:
                word = match.group(1)
                position = match.start()
                emphasis_points.append({
                    'position': position,
                    'word': word,
                    'type': 'ellipsis_emphasis',
                    'pause_duration': 0.8,  # Longer pause after each emphasized word
                    'speed_reduction': 0.7   # Slower speech for emphasis
                })
            
            # Detect repeated punctuation for emphasis
            repeated_punct_pattern = r'(\w+)[!]{2,}|(\w+)[?]{2,}'
            punct_matches = list(re.finditer(repeated_punct_pattern, text))
            
            for match in punct_matches:
                word = match.group(1) or match.group(2)
                position = match.start()
                emphasis_points.append({
                    'position': position,
                    'word': word,
                    'type': 'punctuation_emphasis',
                    'pause_duration': 0.5,
                    'volume_increase': 1.2
                })
            
            # Detect CAPS words for emphasis
            caps_pattern = r'\b([A-Z]{2,})\b'
            caps_matches = list(re.finditer(caps_pattern, text))
            
            for match in caps_matches:
                word = match.group(1)
                position = match.start()
                emphasis_points.append({
                    'position': position,
                    'word': word,
                    'type': 'caps_emphasis',
                    'volume_increase': 1.3,
                    'pitch_increase': 1.1
                })
            
            # Detect words surrounded by emphasis markers (*word*, _word_, etc.)
            emphasis_marker_pattern = r'[\*_](\w+)[\*_]'
            marker_matches = list(re.finditer(emphasis_marker_pattern, text))
            
            for match in marker_matches:
                word = match.group(1)
                position = match.start()
                emphasis_points.append({
                    'position': position,
                    'word': word,
                    'type': 'marker_emphasis',
                    'pitch_increase': 1.05,
                    'speed_reduction': 0.9
                })
            
            # Detect words with emphasis keywords before them
            emphasis_keywords = ['very', 'really', 'extremely', 'absolutely', 'most']
            for keyword in emphasis_keywords:
                pattern = rf'\b{keyword}\s+(\w+)'
                keyword_matches = list(re.finditer(pattern, text, re.IGNORECASE))
                
                for match in keyword_matches:
                    word = match.group(1)
                    position = match.start(1)  # Position of the emphasized word
                    emphasis_points.append({
                        'position': position,
                        'word': word,
                        'type': 'keyword_emphasis',
                        'emphasis_keyword': keyword,
                        'volume_increase': 1.1,
                        'pause_before': 0.2
                    })
            
            # Sort emphasis points by position
            emphasis_points.sort(key=lambda x: x['position'])
            
            # Calculate overall emphasis metrics
            emphasis_density = len(emphasis_points) / max(len(text.split()), 1)
            
            return {
                'success': True,
                'emphasis_points': emphasis_points,
                'total_emphasis_points': len(emphasis_points),
                'emphasis_density': emphasis_density,
                'text_length': len(text)
            }
            
        except Exception as error:
            self.logger.error("Emphasis timing failed: %s", str(error))
            return {
                'success': False,
                'error': str(error),
                'emphasis_points': []
            }
    
    # Story Analysis Methods
    def analyze_story_context(self, text: str) -> Dict[str, Any]:
        """Analyze overall story context."""
        return self.story_emotion_analyzer.analyze_story_context(text)
    
    def detect_narrative_arc(self, text_segments: List[str]) -> Dict[str, Any]:
        """Detect narrative story arc."""
        return self.story_emotion_analyzer.detect_narrative_phases(text_segments)
    
    # Expressive Elements Methods
    def enhance_vowel_expression(self, text: str) -> Dict[str, Any]:
        """Enhance expressive vowels."""
        # Minimal implementation - will fail initially
        return {
            'success': False,
            'vowel_enhancements': {},
            'enhanced_words': []
        }
    
    def enhance_consonant_clarity(self, text: str) -> Dict[str, Any]:
        """Enhance consonant clarity."""
        # Minimal implementation - will fail initially
        return {
            'success': False,
            'clarity_adjustments': {}
        }
    
    # Adaptability Methods
    def adapt_for_audience(self, text: str, audience_type: str) -> Dict[str, Any]:
        """Adapt voice for different audiences."""
        # Minimal implementation - will fail initially
        return {
            'success': False,
            'voice_adjustments': {'energy_level': 0.5}
        }
    
    def adapt_for_genre(self, text: str, genre: str) -> Dict[str, Any]:
        """Adapt voice for different genres."""
        # Minimal implementation - will fail initially
        return {
            'success': False,
            'genre_adjustments': {'lightness_factor': 0.5}
        }
    
    # Integration Methods
    def process_story(self, text: str, config: Dict[str, Any]) -> StorytellingResult:
        """Process complete story with all storytelling features."""
        # Minimal implementation - will fail initially
        return StorytellingResult(
            success=False,
            error_message="Not implemented yet"
        )
