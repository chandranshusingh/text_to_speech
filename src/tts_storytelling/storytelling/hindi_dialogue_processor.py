"""
Hindi Dialogue Processing System

This module provides specialized dialogue detection and character recognition 
specifically for Hindi language stories, including:
- Hindi attribution patterns ("ने कहा", "ने उत्तर दिया", etc.)
- Devanagari character name recognition
- Mixed Hindi-English dialogue patterns (Hinglish)
- Proper pause insertion between characters
- Enhanced voice distinction for Hindi characters
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
import time


class HindiDialogueProcessor:
    """Advanced Hindi dialogue detection and processing system."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize Hindi dialogue processor."""
        self.logger = logger or logging.getLogger(__name__)
        
        # Hindi attribution patterns - comprehensive set
        self.hindi_patterns = [
            # Pattern: "dialogue" ने कहा character
            (r'"([^"]+)"\s*([^"]*?)\s*ने\s+(कहा|बोला|उत्तर दिया|पूछा|चिल्लाया|फुसफुसाया|घोषणा की|समझाया|जवाब दिया|सवाल किया)\s+([^\.\।\n]+)', 
             lambda m: (m.group(1), m.group(4).strip(), "hindi_post")),
            
            # Pattern: character ने कहा "dialogue"
            (r'([^\.\।\n]+?)\s+ने\s+(कहा|बोला|उत्तर दिया|पूछा|चिल्लाया|फुसफुसाया|घोषणा की|समझाया|जवाब दिया|सवाल किया)\s*[,:]?\s*"([^"]+)"',
             lambda m: (m.group(3), m.group(1).strip(), "hindi_pre")),
            
            # Pattern: "dialogue," character ने कहा (with comma)
            (r'"([^"]+)",?\s*([^\.\।\n]+?)\s*ने\s+(कहा|बोला|उत्तर दिया|पूछा|चिल्लाया|फुसफुसाया|घोषणा की|समझाया|जवाब दिया|सवाल किया)',
             lambda m: (m.group(1), m.group(2).strip(), "hindi_post_comma")),
             
            # Pattern: character ने emotion से कहा "dialogue"
            (r'([^\.\।\n]+?)\s*ने\s+([^\s]+\s+से\s+)?(कहा|बोला|उत्तर दिया|पूछा|चिल्लाया|फुसफुसाया|घोषणा की|समझाया|जवाब दिया|सवाल किया)\s*[,:]?\s*"([^"]+)"',
             lambda m: (m.group(4), m.group(1).strip(), "hindi_emotion")),
        ]
        
        # Mixed Hindi-English patterns
        self.hinglish_patterns = [
            # Pattern: English name with Hindi attribution
            (r'([A-Z][a-zA-Z\s]+?)\s+ने\s+(कहा|बोला|पूछा|reply किया|जवाब दिया)\s*[,:]?\s*"([^"]+)"',
             lambda m: (m.group(3), m.group(1).strip(), "hinglish_pre")),
             
            # Pattern: "dialogue" English name ने कहा
            (r'"([^"]+)"\s*[,:]?\s*([A-Z][a-zA-Z\s]+?)\s*ने\s+(कहा|बोला|पूछा|reply किया|जवाब दिया)',
             lambda m: (m.group(1), m.group(2).strip(), "hinglish_post")),
        ]
        
        # English patterns with Hindi context
        self.english_patterns = [
            # Standard English patterns but in Hindi story context
            (r'"([^"]+)"\s*[,:]?\s*said\s+([A-Za-z\s]+?)(?:\s+(गुस्से से|खुशी से|चिंता से|प्यार से))?[.\।]',
             lambda m: (m.group(1), m.group(2).strip(), "english_in_hindi")),
             
            (r'([A-Za-z\s]+?)\s+said\s*[,:]?\s*"([^"]+)"',
             lambda m: (m.group(2), m.group(1).strip(), "english_said")),
        ]
        
        # Common Hindi character name patterns
        self.hindi_character_indicators = [
            r'\b(राम|लक्ष्मण|सीता|हनुमान|कृष्ण|अर्जुन|भीम|युधिष्ठिर|द्रौपदी)\b',
            r'\b(राजा|महाराज|मंत्री|प्रजा|गुरुजी|पिता|माता|बेटा|बेटी)\b',
            r'\b([A-Z][a-z]+जी|[A-Z][a-z]+लाल|[A-Z][a-z]+चंद)\b',  # Names ending with जी, लाल, चंद
        ]
        
        self.logger.info("🇮🇳 Hindi Dialogue Processor initialized with comprehensive patterns")
    
    def extract_hindi_dialogue_segments(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract dialogue segments with Hindi character recognition and proper pausing.
        
        Args:
            text: Story text with Hindi dialogue
            
        Returns:
            List of dialogue segments with character info and pause requirements
        """
        segments = []
        
        self.logger.info("🎭 Extracting Hindi dialogue segments from text")
        
        # Try Hindi patterns first (most important)
        hindi_segments = self._extract_with_patterns(text, self.hindi_patterns, "hindi")
        segments.extend(hindi_segments)
        
        # Try Hinglish patterns
        hinglish_segments = self._extract_with_patterns(text, self.hinglish_patterns, "hinglish")
        segments.extend(hinglish_segments)
        
        # Try English patterns as fallback
        english_segments = self._extract_with_patterns(text, self.english_patterns, "english")
        segments.extend(english_segments)
        
        # If no dialogue found, treat entire text as narration
        if not segments:
            segments = [{
                'text': text.strip(),
                'character': 'Narrator',
                'type': 'narration',
                'pattern_type': 'fallback',
                'start_pos': 0,
                'end_pos': len(text),
                'requires_pause_before': False,
                'requires_pause_after': True
            }]
        
        # Sort segments by position and add pause requirements
        segments = sorted(segments, key=lambda x: x.get('start_pos', 0))
        segments = self._add_pause_requirements(segments)
        
        self.logger.info(f"🎭 Extracted {len(segments)} dialogue segments")
        for i, seg in enumerate(segments):
            self.logger.info(f"   Segment {i+1}: '{seg['character']}' ({seg['pattern_type']}) - '{seg['text'][:50]}...'")
        
        return segments
    
    def _extract_with_patterns(self, text: str, patterns: List[Tuple], pattern_type: str) -> List[Dict[str, Any]]:
        """Extract segments using specific pattern set."""
        segments = []
        
        for pattern, handler in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
            
            for match in matches:
                try:
                    dialogue, character, sub_type = handler(match)
                    
                    # Clean and validate character name
                    character = self._clean_character_name(character)
                    if not character or len(character) < 2:
                        continue
                    
                    # Skip if dialogue is too short
                    if len(dialogue.strip()) < 3:
                        continue
                    
                    segments.append({
                        'text': dialogue.strip(),
                        'character': character,
                        'type': 'dialogue',
                        'pattern_type': f"{pattern_type}_{sub_type}",
                        'start_pos': match.start(),
                        'end_pos': match.end(),
                        'requires_pause_before': True,
                        'requires_pause_after': True
                    })
                    
                    self.logger.debug(f"🎭 Found {pattern_type} dialogue: '{character}' - '{dialogue[:30]}...'")
                    
                except Exception as e:
                    self.logger.warning(f"🎭 Pattern matching error: {e}")
                    continue
        
        return segments
    
    def _clean_character_name(self, character: str) -> str:
        """Clean and standardize character names."""
        if not character:
            return ""
        
        # Remove extra whitespace
        character = re.sub(r'\s+', ' ', character).strip()
        
        # Remove common prefixes/suffixes that aren't part of names
        character = re.sub(r'^(the|a|an)\s+', '', character, flags=re.IGNORECASE)
        character = re.sub(r'\s+(said|replied|asked|कहा|बोला|ने).*$', '', character, flags=re.IGNORECASE)
        
        # Handle Hindi honorifics and titles
        character = re.sub(r'\s+(साहब|जी|महाराज)$', 'जी', character)
        
        # Capitalize properly
        if re.match(r'^[a-zA-Z\s]+$', character):  # English name
            character = ' '.join(word.capitalize() for word in character.split())
        elif re.match(r'.*[A-Za-z].*', character):  # Mixed name
            # Keep Hindi parts as-is, capitalize English parts
            words = character.split()
            cleaned_words = []
            for word in words:
                if re.match(r'^[a-zA-Z]+$', word):
                    cleaned_words.append(word.capitalize())
                else:
                    cleaned_words.append(word)
            character = ' '.join(cleaned_words)
        
        # Filter out invalid character names
        invalid_names = {'the', 'a', 'an', 'said', 'replied', 'asked', 'और', 'या', 'के', 'में', 'से', 'को'}
        if character.lower() in invalid_names or len(character) < 2:
            return ""
        
        return character
    
    def _add_pause_requirements(self, segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Add pause requirements between different characters and segments."""
        if len(segments) <= 1:
            return segments
        
        enhanced_segments = []
        previous_character = None
        
        for i, segment in enumerate(segments):
            current_character = segment['character']
            
            # Determine pause requirements
            needs_pause_before = False
            needs_pause_after = False
            
            if i > 0:  # Not the first segment
                if previous_character and current_character != previous_character:
                    needs_pause_before = True  # Different character speaking
                    segment['pause_reason'] = f"Character change: {previous_character} → {current_character}"
            
            if i < len(segments) - 1:  # Not the last segment
                next_character = segments[i + 1]['character']
                if current_character != next_character:
                    needs_pause_after = True  # Character will change next
            
            # Enhanced segment with pause info
            enhanced_segment = segment.copy()
            enhanced_segment['requires_pause_before'] = needs_pause_before
            enhanced_segment['requires_pause_after'] = needs_pause_after
            enhanced_segment['pause_duration_before'] = 0.8 if needs_pause_before else 0.2  # seconds
            enhanced_segment['pause_duration_after'] = 0.6 if needs_pause_after else 0.3   # seconds
            
            enhanced_segments.append(enhanced_segment)
            previous_character = current_character
        
        return enhanced_segments
    
    def create_descriptive_filename(self, segments: List[Dict[str, Any]], story_type: str = "hindi_story") -> str:
        """
        Create descriptive filename with timestamp and character info.
        
        Args:
            segments: Dialogue segments
            story_type: Type of story (hindi_story, hinglish_story, etc.)
            
        Returns:
            Descriptive filename with timestamp
        """
        import time
        from datetime import datetime
        
        # Get unique characters
        characters = list(set(seg['character'] for seg in segments if seg['character'] != 'Narrator'))
        characters = [char for char in characters if char and len(char) > 1]
        
        # Limit characters in filename
        if len(characters) > 3:
            character_part = f"{len(characters)}chars"
        else:
            # Clean character names for filename
            clean_chars = []
            for char in characters:
                # Remove invalid filename characters more thoroughly
                clean_char = re.sub(r'[<>:"/\\|?*।,!]', '', char)
                clean_char = clean_char.replace('"', '').replace("'", '')
                clean_char = re.sub(r'\s+', '_', clean_char)
                clean_char = clean_char.strip('_')
                if clean_char and len(clean_char) > 1:
                    clean_chars.append(clean_char)
            character_part = "_".join(clean_chars) if clean_chars else "characters"
        
        # Create timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Determine language type
        has_hindi = any('hindi' in seg.get('pattern_type', '') for seg in segments)
        has_english = any('english' in seg.get('pattern_type', '') for seg in segments)
        
        if has_hindi and has_english:
            lang_type = "HINGLISH"
        elif has_hindi:
            lang_type = "HINDI"
        else:
            lang_type = "ENGLISH"
        
        # Calculate estimated duration
        total_chars = sum(len(seg['text']) for seg in segments)
        estimated_duration = max(10, int(total_chars / 8))  # ~8 chars per second
        
        filename = f"{lang_type}_{story_type}_{character_part}_{timestamp}_{estimated_duration}s.wav"
        
        # Ensure filename isn't too long
        if len(filename) > 120:
            filename = f"{lang_type}_{story_type}_{len(characters)}chars_{timestamp}_{estimated_duration}s.wav"
        
        self.logger.info(f"📁 Created descriptive filename: {filename}")
        return filename
    
    def add_character_pauses(self, audio_segments: List[bytes], segments: List[Dict[str, Any]], sample_rate: int = 22050) -> List[bytes]:
        """
        Add pauses between character dialogues for better distinction.
        
        Args:
            audio_segments: List of audio data as bytes
            segments: Corresponding dialogue segments with pause info
            sample_rate: Audio sample rate
            
        Returns:
            List of audio segments with pauses added
        """
        if len(audio_segments) != len(segments):
            self.logger.warning("🔊 Audio segments and dialogue segments count mismatch")
            return audio_segments
        
        enhanced_segments = []
        
        for i, (audio, segment) in enumerate(zip(audio_segments, segments)):
            # Add pause before if required
            if segment.get('requires_pause_before', False):
                pause_duration = segment.get('pause_duration_before', 0.6)
                pause_audio = self._create_silence(pause_duration, sample_rate)
                enhanced_segments.append(pause_audio)
                
                self.logger.debug(f"🔊 Added {pause_duration}s pause before '{segment['character']}'")
            
            # Add the actual audio segment
            enhanced_segments.append(audio)
            
            # Add pause after if required
            if segment.get('requires_pause_after', False):
                pause_duration = segment.get('pause_duration_after', 0.4)
                pause_audio = self._create_silence(pause_duration, sample_rate)
                enhanced_segments.append(pause_audio)
                
                self.logger.debug(f"🔊 Added {pause_duration}s pause after '{segment['character']}'")
        
        self.logger.info(f"🔊 Enhanced {len(audio_segments)} segments with character pauses")
        return enhanced_segments
    
    def _create_silence(self, duration_seconds: float, sample_rate: int = 22050) -> bytes:
        """Create silence audio data."""
        import numpy as np
        
        num_samples = int(duration_seconds * sample_rate)
        silence = np.zeros(num_samples, dtype=np.float32)
        
        # Convert to bytes (assuming 32-bit float format)
        return silence.tobytes()
    
    def get_character_voice_suggestions(self, segments: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Get voice configuration suggestions for each character based on Hindi context.
        
        Args:
            segments: Dialogue segments
            
        Returns:
            Dictionary mapping character names to voice configurations
        """
        character_voices = {}
        
        for segment in segments:
            character = segment['character']
            if character == 'Narrator' or character in character_voices:
                continue
            
            # Determine voice characteristics based on Hindi character patterns
            voice_config = self._get_hindi_character_voice_config(character, segment)
            character_voices[character] = voice_config
        
        self.logger.info(f"🎭 Generated voice suggestions for {len(character_voices)} characters")
        return character_voices
    
    def _get_hindi_character_voice_config(self, character: str, segment: Dict[str, Any]) -> Dict[str, Any]:
        """Get voice configuration for Hindi character."""
        config = {
            'temperature': 0.006,  # Slightly higher for character distinction
            'repetition_penalty': 7.0,
            'top_p': 0.8,
            'top_k': 45
        }
        
        character_lower = character.lower()
        
        # Traditional Hindu character voice mapping
        if any(name in character_lower for name in ['राम', 'कृष्ण', 'राजा', 'महाराज']):
            config.update({
                'gender': 'male',
                'age_group': 'adult', 
                'emotion': 'authoritative',
                'style': 'noble',
                'temperature': 0.005  # More stable for authority figures
            })
        elif any(name in character_lower for name in ['सीता', 'द्रौपदी', 'माता', 'रानी']):
            config.update({
                'gender': 'female',
                'age_group': 'adult',
                'emotion': 'gentle',
                'style': 'graceful'
            })
        elif any(name in character_lower for name in ['अर्जुन', 'भीम', 'लक्ष्मण']):
            config.update({
                'gender': 'male',
                'age_group': 'young_adult',
                'emotion': 'energetic',
                'style': 'heroic'
            })
        elif any(name in character_lower for name in ['गुरुजी', 'पंडित', 'आचार्य']):
            config.update({
                'gender': 'male',
                'age_group': 'elderly',
                'emotion': 'wise',
                'style': 'teaching'
            })
        elif 'प्रजा' in character_lower:
            config.update({
                'gender': 'neutral',
                'age_group': 'adult',
                'emotion': 'respectful',
                'style': 'collective'
            })
        else:
            # Modern/generic character
            config.update({
                'gender': 'neutral',
                'age_group': 'adult',
                'emotion': 'neutral',
                'style': 'conversational'
            })
        
        return config
