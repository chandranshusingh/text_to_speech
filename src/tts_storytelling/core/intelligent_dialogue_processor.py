"""
Intelligent Universal Dialogue Processing System

This module provides smart, adaptive dialogue detection and processing 
that works universally across languages with intelligent parameter adaptation:

- Automatic language detection and adaptation
- Configurable parameters based on context
- Universal dialogue patterns with language-specific extensions
- Smart character voice assignment
- Adaptive pause calculation
- Context-aware processing
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
from datetime import datetime


class LanguageType(Enum):
    """Detected language types for adaptive processing."""
    HINDI = "hi"
    ENGLISH = "en" 
    HINGLISH = "mixed"
    URDU = "ur"
    TAMIL = "ta"
    BENGALI = "bn"
    UNKNOWN = "unknown"


@dataclass
class DialogueConfig:
    """Configuration for dialogue processing with intelligent defaults."""
    
    # Adaptive pause settings (calculated based on language and context)
    base_pause_before: float = 0.5
    base_pause_after: float = 0.3
    character_change_multiplier: float = 1.2
    language_speed_multiplier: Dict[str, float] = field(default_factory=lambda: {
        "hi": 1.0,      # Hindi needs standard timing
        "en": 0.8,      # English can be faster
        "mixed": 1.1,   # Mixed languages need more time
        "ur": 1.0,      # Urdu similar to Hindi
        "ta": 0.9,      # Tamil can be slightly faster
        "bn": 1.0       # Bengali standard timing
    })
    
    # Voice parameter adaptations
    voice_adaptation: Dict[str, Dict[str, float]] = field(default_factory=lambda: {
        "hi": {"temperature": 0.005, "repetition_penalty": 8.0, "top_p": 0.75},
        "en": {"temperature": 0.01, "repetition_penalty": 5.0, "top_p": 0.85}, 
        "mixed": {"temperature": 0.008, "repetition_penalty": 7.0, "top_p": 0.8},
        "ur": {"temperature": 0.006, "repetition_penalty": 7.5, "top_p": 0.78},
        "ta": {"temperature": 0.007, "repetition_penalty": 6.5, "top_p": 0.82},
        "bn": {"temperature": 0.006, "repetition_penalty": 7.0, "top_p": 0.8}
    })
    
    # Context-based adjustments
    story_length_factors: Dict[str, float] = field(default_factory=lambda: {
        "short": 0.8,    # < 200 chars: shorter pauses
        "medium": 1.0,   # 200-800 chars: standard pauses
        "long": 1.2      # > 800 chars: longer pauses for clarity
    })
    
    character_count_factors: Dict[str, float] = field(default_factory=lambda: {
        "single": 0.7,   # 1 character: minimal pauses
        "dual": 1.0,     # 2 characters: standard pauses
        "multi": 1.3     # 3+ characters: longer pauses for clarity
    })


class IntelligentDialogueProcessor:
    """Universal intelligent dialogue processor with adaptive behavior."""
    
    def __init__(self, 
                 config: Optional[DialogueConfig] = None,
                 logger: Optional[logging.Logger] = None):
        """Initialize intelligent dialogue processor."""
        self.config = config or DialogueConfig()
        self.logger = logger or logging.getLogger(__name__)
        
        # Language detection patterns (expandable)
        self.language_patterns = self._initialize_language_patterns()
        
        # Universal dialogue patterns (language-agnostic templates)
        self.universal_patterns = self._initialize_universal_patterns()
        
        # Character role detection patterns
        self.character_role_patterns = self._initialize_character_roles()
        
        self.logger.info("🧠 Intelligent Dialogue Processor initialized with adaptive language support")
    
    def _initialize_language_patterns(self) -> Dict[str, List[str]]:
        """Initialize language detection patterns."""
        return {
            "hi": [
                r'[अ-ह]',  # Devanagari characters
                r'\b(ने|का|की|के|में|से|को|पर|है|हैं|था|थे|कहा|बोला|पूछा)\b',  # Common Hindi words
                r'[।॥]'     # Hindi punctuation
            ],
            "en": [
                r'\b(said|replied|asked|shouted|whispered|exclaimed|declared|the|and|is|are|was|were)\b',
                r'[a-zA-Z]{3,}'  # English words
            ],
            "ur": [
                r'[آ-ے]',  # Urdu characters
                r'\b(نے|کا|کی|کے|میں|سے|کو|پر|ہے|ہیں|کہا|بولا)\b'
            ],
            "ta": [
                r'[அ-ஹ]',  # Tamil characters
                r'\b(என்று|சொன்னார்|கேட்டார்)\b'
            ],
            "bn": [
                r'[অ-হ]',  # Bengali characters
                r'\b(বলল|বলে|জিজ্ঞেস|করল)\b'
            ]
        }
    
    def _initialize_universal_patterns(self) -> List[Dict[str, Any]]:
        """Initialize universal dialogue patterns that adapt to different languages."""
        return [
            {
                "name": "quote_before_attribution",
                "template": r'"([^"]+)"\s*[,:]?\s*{attribution}\s+({character_pattern})',
                "languages": ["hi", "en", "ur", "mixed"],
                "attribution_patterns": {
                    "hi": r'(ने\s+)?(कहा|बोला|उत्तर\s+दिया|पूछा|चिल्लाया|फुसफुसाया|घोषणा\s+की|समझाया|जवाब\s+दिया)',
                    "en": r'(said|replied|asked|shouted|whispered|exclaimed|declared|explained)',
                    "ur": r'(نے\s+)?(کہا|بولا|جواب\s+دیا|پوچھا)',
                    "mixed": r'(ने\s+)?(कहा|said|reply\s+किया|asked|बोला)'
                },
                "character_patterns": {
                    "hi": r'([^\.\।\n]+)',
                    "en": r'([A-Za-z\s]+)',
                    "ur": r'([^\.\n]+)',
                    "mixed": r'([A-Za-z\u0900-\u097F\s]+)'
                }
            },
            {
                "name": "attribution_before_quote", 
                "template": r'({character_pattern})\s+{attribution}\s*[,:]?\s*"([^"]+)"',
                "languages": ["hi", "en", "ur", "mixed"],
                "attribution_patterns": {
                    "hi": r'ने\s+(कहा|बोला|उत्तर\s+दिया|पूछा|चिल्लाया|फुसफुसाया|घोषणा\s+की|समझाया|जवाब\s+दिया)',
                    "en": r'(said|replied|asked|shouted|whispered|exclaimed|declared|explained)',
                    "ur": r'نے\s+(کہا|بولا|جواب\s+دیا|پوچھا)',
                    "mixed": r'ने\s+(कहा|said|reply\s+किया|asked|बोला)'
                },
                "character_patterns": {
                    "hi": r'([^\.\।\n]+?)',
                    "en": r'([A-Za-z\s]+?)',
                    "ur": r'([^\.\n]+?)',
                    "mixed": r'([A-Za-z\u0900-\u097F\s]+?)'
                }
            }
        ]
    
    def _initialize_character_roles(self) -> Dict[str, Dict[str, Any]]:
        """Initialize character role detection patterns with voice configurations."""
        return {
            "authority": {
                "patterns": {
                    "hi": [r'राजा|महाराज|राज[ा]?|नेता|अधिकारी|मुखिया', r'CEO|Boss|Manager|Director|Chief'],
                    "en": [r'King|Queen|CEO|Boss|Manager|Director|Chief|President|Leader'],
                    "ur": [r'بادشاہ|راجا|سی ای او'],
                    "mixed": [r'राजा|CEO|Boss|Manager|महाराज']
                },
                "voice_config": {
                    "gender": "male",
                    "age_group": "adult",
                    "emotion": "authoritative",
                    "style": "commanding",
                    "pitch_adjustment": -0.1,
                    "pace_adjustment": 0.9
                }
            },
            "wise": {
                "patterns": {
                    "hi": [r'गुरु|गुरुजी|पंडित|आचार्य|ज्ञानी|बुद्धिमान', r'Teacher|Professor|Guru'],
                    "en": [r'Teacher|Professor|Guru|Sage|Wise|Elder|Master'],
                    "ur": [r'استاد|گرو|پنڈت'],
                    "mixed": [r'गुरुजी|Teacher|Professor|आचार्य']
                },
                "voice_config": {
                    "gender": "neutral",
                    "age_group": "elderly", 
                    "emotion": "wise",
                    "style": "teaching",
                    "pace_adjustment": 0.8
                }
            },
            "young": {
                "patterns": {
                    "hi": [r'अर्जुन|भीम|लड़का|युवक|बच्चा', r'Student|Kid|Boy|Youth'],
                    "en": [r'Student|Kid|Boy|Girl|Youth|Young|Child'],
                    "ur": [r'لڑکا|بچہ|نوجوان'],
                    "mixed": [r'अर्जुन|Student|लड़का|Kid']
                },
                "voice_config": {
                    "gender": "neutral",
                    "age_group": "young_adult",
                    "emotion": "energetic",
                    "style": "enthusiastic",
                    "pitch_adjustment": 0.1,
                    "pace_adjustment": 1.1
                }
            },
            "noble": {
                "patterns": {
                    "hi": [r'सीता|द्रौपदी|रानी|राजकुमारी|माता', r'Lady|Princess|Queen'],
                    "en": [r'Lady|Princess|Queen|Duchess|Noble|Madam'],
                    "ur": [r'ملکہ|شہزادی|بیگم'],
                    "mixed": [r'सीता|Lady|रानी|Princess']
                },
                "voice_config": {
                    "gender": "female",
                    "age_group": "adult",
                    "emotion": "graceful",
                    "style": "dignified",
                    "pitch_adjustment": 0.05
                }
            }
        }
    
    def detect_language(self, text: str) -> Tuple[LanguageType, float]:
        """
        Intelligently detect the primary language of the text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Tuple of (detected language, confidence score)
        """
        language_scores = {}
        
        for lang, patterns in self.language_patterns.items():
            score = 0
            total_matches = 0
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                score += len(matches)
                total_matches += len(matches)
            
            # Normalize score by text length
            normalized_score = score / max(len(text.split()), 1)
            language_scores[lang] = normalized_score
        
        if not language_scores:
            return LanguageType.UNKNOWN, 0.0
        
        # Detect mixed languages
        sorted_scores = sorted(language_scores.items(), key=lambda x: x[1], reverse=True)
        top_score = sorted_scores[0][1] 
        second_score = sorted_scores[1][1] if len(sorted_scores) > 1 else 0
        
        # If two languages have similar scores, it's likely mixed
        if second_score > 0 and (second_score / top_score) > 0.4:
            primary_lang = sorted_scores[0][0]
            secondary_lang = sorted_scores[1][0] 
            if (primary_lang == "hi" and secondary_lang == "en") or (primary_lang == "en" and secondary_lang == "hi"):
                return LanguageType.HINGLISH, min(top_score, 0.9)
        
        detected_lang = sorted_scores[0][0]
        confidence = min(top_score, 1.0)
        
        try:
            lang_type = LanguageType(detected_lang)
        except ValueError:
            lang_type = LanguageType.UNKNOWN
            
        self.logger.info(f"🌐 Detected language: {lang_type.value} (confidence: {confidence:.2f})")
        return lang_type, confidence
    
    def extract_dialogue_segments(self, text: str, 
                                 language_hint: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Intelligently extract dialogue segments with adaptive processing.
        
        Args:
            text: Story text with dialogue
            language_hint: Optional language hint to improve detection
            
        Returns:
            List of dialogue segments with intelligent pause and voice settings
        """
        # Detect language if not hinted
        if language_hint:
            try:
                detected_lang = LanguageType(language_hint.lower())
                confidence = 0.9
            except ValueError:
                detected_lang, confidence = self.detect_language(text)
        else:
            detected_lang, confidence = self.detect_language(text)
        
        if confidence < 0.3:
            self.logger.warning(f"⚠️ Low language confidence ({confidence:.2f}), using universal patterns")
        
        # Extract segments using language-appropriate patterns
        segments = self._extract_with_adaptive_patterns(text, detected_lang)
        
        if not segments:
            # Fallback to universal patterns
            segments = self._extract_with_universal_fallback(text)
        
        # Apply intelligent enhancements
        enhanced_segments = self._enhance_segments_intelligently(
            segments, detected_lang, text
        )
        
        self.logger.info(f"🎭 Extracted {len(enhanced_segments)} dialogue segments using {detected_lang.value} processing")
        return enhanced_segments
    
    def _extract_with_adaptive_patterns(self, text: str, language: LanguageType) -> List[Dict[str, Any]]:
        """Extract dialogue using language-adaptive patterns."""
        segments = []
        lang_code = language.value
        
        for pattern_config in self.universal_patterns:
            if lang_code not in pattern_config["languages"]:
                continue
            
            attribution_pattern = pattern_config["attribution_patterns"].get(lang_code, "")
            character_pattern = pattern_config["character_patterns"].get(lang_code, r'([^\n]+)')
            
            if not attribution_pattern:
                continue
            
            # Build the complete pattern
            template = pattern_config["template"]
            full_pattern = template.format(
                attribution=attribution_pattern,
                character_pattern=character_pattern
            )
            
            matches = re.finditer(full_pattern, text, re.IGNORECASE | re.DOTALL)
            
            for match in matches:
                groups = match.groups()
                if len(groups) >= 2:
                    # Pattern-specific group extraction
                    if pattern_config["name"] == "quote_before_attribution":
                        dialogue, character = groups[0], groups[-1]
                    else:  # attribution_before_quote
                        character, dialogue = groups[0], groups[-1]
                    
                    character = self._clean_character_name(character, language)
                    if character and len(dialogue.strip()) > 2:
                        segments.append({
                            'text': dialogue.strip(),
                            'character': character,
                            'type': 'dialogue',
                            'pattern_type': f"{lang_code}_{pattern_config['name']}",
                            'start_pos': match.start(),
                            'end_pos': match.end(),
                            'language': language
                        })
        
        return segments
    
    def _extract_with_universal_fallback(self, text: str) -> List[Dict[str, Any]]:
        """Fallback extraction using universal quote patterns."""
        segments = []
        
        # Simple universal pattern: any quoted text
        quote_pattern = r'"([^"]{3,})"'
        matches = re.finditer(quote_pattern, text)
        
        for i, match in enumerate(matches):
            dialogue = match.group(1).strip()
            segments.append({
                'text': dialogue,
                'character': f'Speaker_{i+1}',
                'type': 'dialogue',
                'pattern_type': 'universal_fallback',
                'start_pos': match.start(),
                'end_pos': match.end(),
                'language': LanguageType.UNKNOWN
            })
        
        # If still no segments, treat entire text as narration
        if not segments:
            segments.append({
                'text': text.strip(),
                'character': 'Narrator',
                'type': 'narration',
                'pattern_type': 'full_text_fallback',
                'start_pos': 0,
                'end_pos': len(text),
                'language': LanguageType.UNKNOWN
            })
        
        return segments
    
    def _clean_character_name(self, character: str, language: LanguageType) -> str:
        """Intelligently clean character names based on language."""
        if not character:
            return ""
        
        # Remove extra whitespace
        character = re.sub(r'\s+', ' ', character).strip()
        
        # Language-specific cleaning
        if language == LanguageType.HINDI or language == LanguageType.HINGLISH:
            # Remove common Hindi suffixes that aren't part of names
            character = re.sub(r'\s+(ने|का|की|के|से|में|को|पर).*$', '', character)
            # Handle honorifics
            character = re.sub(r'\s+(साहब|जी|महाराज)$', 'जी', character)
        elif language == LanguageType.ENGLISH:
            # Remove common English suffixes
            character = re.sub(r'\s+(said|replied|asked|with|in|on|the).*$', '', character, flags=re.IGNORECASE)
        
        # Universal cleaning
        character = re.sub(r'^(the|a|an)\s+', '', character, flags=re.IGNORECASE)
        
        # Remove punctuation and quotes
        character = re.sub(r'[<>:"|?*\\\/!.,;]', '', character)
        character = character.replace('"', '').replace("'", '')
        
        # Capitalize appropriately based on language
        if re.match(r'^[a-zA-Z\s]+$', character):  # English name
            character = ' '.join(word.capitalize() for word in character.split())
        elif language == LanguageType.HINGLISH:
            # Mixed name - capitalize English parts
            words = character.split()
            cleaned_words = []
            for word in words:
                if re.match(r'^[a-zA-Z]+$', word):
                    cleaned_words.append(word.capitalize())
                else:
                    cleaned_words.append(word)
            character = ' '.join(cleaned_words)
        
        # Validate result
        invalid_names = {'the', 'a', 'an', 'said', 'replied', 'asked', 'और', 'या', 'के', 'में', 'से', 'को'}
        if character.lower() in invalid_names or len(character) < 2:
            return ""
        
        return character
    
    def _enhance_segments_intelligently(self, segments: List[Dict[str, Any]], 
                                      language: LanguageType, 
                                      full_text: str) -> List[Dict[str, Any]]:
        """Apply intelligent enhancements to segments based on context."""
        if not segments:
            return segments
        
        # Calculate context factors
        text_length = len(full_text)
        character_count = len(set(seg['character'] for seg in segments))
        
        # Determine context categories
        length_category = "short" if text_length < 200 else "medium" if text_length < 800 else "long"
        character_category = "single" if character_count == 1 else "dual" if character_count == 2 else "multi"
        
        # Get adaptive multipliers
        length_factor = self.config.story_length_factors[length_category]
        character_factor = self.config.character_count_factors[character_category]
        language_factor = self.config.language_speed_multiplier.get(language.value, 1.0)
        
        enhanced_segments = []
        previous_character = None
        
        for i, segment in enumerate(segments):
            enhanced_segment = segment.copy()
            character = segment['character']
            
            # Calculate intelligent pause durations
            base_before = self.config.base_pause_before
            base_after = self.config.base_pause_after
            
            # Apply context multipliers
            pause_before = base_before * length_factor * character_factor * language_factor
            pause_after = base_after * length_factor * character_factor * language_factor
            
            # Character change detection
            character_changed = previous_character is not None and character != previous_character
            if character_changed:
                pause_before *= self.config.character_change_multiplier
                enhanced_segment['pause_reason'] = f"Character change: {previous_character} → {character}"
            
            # Apply pause settings
            enhanced_segment['requires_pause_before'] = i > 0 and character_changed
            enhanced_segment['requires_pause_after'] = i < len(segments) - 1
            enhanced_segment['pause_duration_before'] = pause_before
            enhanced_segment['pause_duration_after'] = pause_after
            
            # Detect and apply character role
            character_role = self._detect_character_role(character, language)
            if character_role:
                enhanced_segment['character_role'] = character_role
                enhanced_segment['voice_config'] = self._get_role_voice_config(character_role, language)
            
            enhanced_segments.append(enhanced_segment)
            previous_character = character
        
        return enhanced_segments
    
    def _detect_character_role(self, character: str, language: LanguageType) -> Optional[str]:
        """Detect character role based on name and language context."""
        character_lower = character.lower()
        lang_code = language.value
        
        for role, config in self.character_role_patterns.items():
            patterns = config["patterns"].get(lang_code, [])
            for pattern in patterns:
                if re.search(pattern, character_lower, re.IGNORECASE):
                    self.logger.debug(f"🎭 Detected role '{role}' for character '{character}'")
                    return role
        
        return None
    
    def _get_role_voice_config(self, role: str, language: LanguageType) -> Dict[str, Any]:
        """Get voice configuration for character role and language."""
        base_config = self.character_role_patterns[role]["voice_config"].copy()
        
        # Apply language-specific adaptations
        lang_adaptations = self.config.voice_adaptation.get(language.value, {})
        base_config.update(lang_adaptations)
        
        return base_config
    
    def create_intelligent_filename(self, segments: List[Dict[str, Any]], 
                                   story_type: str = "story") -> str:
        """Create intelligent filename based on content analysis."""
        if not segments:
            return f"{story_type}_{int(time.time())}.wav"
        
        # Detect primary language from segments
        languages = [seg.get('language', LanguageType.UNKNOWN) for seg in segments]
        primary_language = max(set(languages), key=languages.count)
        
        # Get unique characters (sanitized)
        characters = list(set(seg['character'] for seg in segments if seg['character'] != 'Narrator'))
        characters = [self._sanitize_for_filename(char) for char in characters if char and len(char) > 1]
        
        # Determine language prefix
        lang_prefix = {
            LanguageType.HINDI: "HINDI",
            LanguageType.HINGLISH: "HINGLISH", 
            LanguageType.ENGLISH: "ENGLISH",
            LanguageType.URDU: "URDU",
            LanguageType.TAMIL: "TAMIL",
            LanguageType.BENGALI: "BENGALI"
        }.get(primary_language, "MULTILANG")
        
        # Character part
        if len(characters) > 3:
            character_part = f"{len(characters)}chars"
        else:
            character_part = "_".join(characters[:3]) if characters else "narrator"
        
        # Timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Estimate duration based on text length and language
        total_chars = sum(len(seg['text']) for seg in segments)
        chars_per_second = {
            LanguageType.HINDI: 6, LanguageType.ENGLISH: 8, LanguageType.HINGLISH: 7,
            LanguageType.URDU: 6, LanguageType.TAMIL: 7, LanguageType.BENGALI: 6
        }.get(primary_language, 7)
        
        estimated_duration = max(5, int(total_chars / chars_per_second))
        
        filename = f"{lang_prefix}_{story_type}_{character_part}_{timestamp}_{estimated_duration}s.wav"
        
        # Ensure filename isn't too long
        if len(filename) > 100:
            filename = f"{lang_prefix}_{story_type}_{len(characters)}chars_{timestamp}_{estimated_duration}s.wav"
        
        self.logger.info(f"📁 Generated intelligent filename: {filename}")
        return filename
    
    def _sanitize_for_filename(self, text: str) -> str:
        """Sanitize text for use in filenames."""
        # Remove invalid characters
        sanitized = re.sub(r'[<>:"|?*\\\/!.,;।॥]', '', text)
        sanitized = sanitized.replace('"', '').replace("'", '')
        
        # Replace spaces with underscores
        sanitized = re.sub(r'\s+', '_', sanitized)
        
        # Remove consecutive underscores
        sanitized = re.sub(r'_{2,}', '_', sanitized)
        
        # Clean up
        sanitized = sanitized.strip('_')
        
        # Limit length
        if len(sanitized) > 20:
            sanitized = sanitized[:20].rstrip('_')
        
        return sanitized if sanitized else "character"
    
    def should_process_with_intelligence(self, text: str, language_hint: Optional[str] = None) -> bool:
        """
        Determine if text should be processed with intelligent dialogue detection.
        
        Args:
            text: Input text
            language_hint: Optional language hint
            
        Returns:
            True if intelligent processing is beneficial
        """
        # Always use intelligence if dialogue is detected
        has_quotes = '"' in text and text.count('"') >= 2
        if has_quotes:
            return True
        
        # Check for language-specific dialogue markers
        detected_lang, confidence = self.detect_language(text)
        
        if confidence > 0.5:
            lang_code = detected_lang.value
            attribution_indicators = {
                "hi": [r'ने\s+(कहा|बोला|पूछा)', r'[।॥]'],
                "en": [r'\b(said|replied|asked)\b', r'[.!?]'],
                "mixed": [r'ने\s+(कहा|said|reply)', r'[।.!?]']
            }
            
            patterns = attribution_indicators.get(lang_code, [])
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return True
        
        # For longer texts, intelligence is always beneficial
        return len(text) > 150
