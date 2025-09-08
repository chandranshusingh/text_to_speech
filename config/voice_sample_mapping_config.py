"""
Voice Sample Mapping Configuration - MVP Version

Provides basic voice mapping functionality for the TTS application.
Simplified for MVP prototype.

Author: TTS Team
Version: MVP-1.0.0
"""

class VoiceMapper:
    """Simple voice mapper for MVP prototype."""
    
    def __init__(self):
        """Initialize voice mapper with basic mappings."""
        self.default_characteristics = {
            'gender': 'male',
            'age': 'adult',
            'accent': 'neutral',
            'style': 'neutral',
            'emotion': 'neutral',
            'voice_id': 'default',
            'speaker': 'default'
        }
        
        # Basic voice templates for MVP
        self.voice_templates = {
            'default': self.default_characteristics.copy(),
            'male': {'gender': 'male', 'speaker': 'male_speaker'},
            'female': {'gender': 'female', 'speaker': 'female_speaker'},
            'neutral': self.default_characteristics.copy(),
            'storyteller': {
                'gender': 'male', 
                'age': 'adult',
                'style': 'storyteller', 
                'emotion': 'neutral',
                'speaker': 'male_speaker',
                'speed': 0.85  # Slower for storytelling
            },
            'conversational': {
                'gender': 'male',
                'age': 'adult', 
                'style': 'conversational',
                'emotion': 'neutral',
                'speaker': 'male_speaker',
                'speed': 1.0  # Normal speed
            },
            # Hindi storyteller templates
            'hindi storyteller': {
                'gender': 'male',
                'age': 'adult', 
                'style': 'storyteller',
                'emotion': 'neutral',
                'speaker': 'hindi_male_speaker',
                'speed': 0.85  # Slower for Hindi storytelling
            },
            'hindi male storyteller': {
                'gender': 'male',
                'age': 'adult',
                'style': 'storyteller', 
                'emotion': 'neutral',
                'speaker': 'hindi_male_speaker',
                'speed': 0.85  # Slower for Hindi storytelling
            },
            'hindi female storyteller': {
                'gender': 'female',
                'age': 'adult',
                'style': 'storyteller',
                'emotion': 'neutral', 
                'speaker': 'hindi_female_speaker',
                'speed': 0.85  # Slower for Hindi storytelling
            }
        }
    
    def get_voice_characteristics(self, voice_description: str):
        """Get voice characteristics for a given description."""
        description = str(voice_description).strip().lower()
        
        # Return template if it exists
        if description in self.voice_templates:
            result = self.default_characteristics.copy()
            result.update(self.voice_templates[description])
            return result
        
        # Basic parsing for common terms
        characteristics = self.default_characteristics.copy()
        
        if 'female' in description:
            characteristics['gender'] = 'female'
            characteristics['speaker'] = 'female_speaker'
        elif 'male' in description:
            characteristics['gender'] = 'male'
            characteristics['speaker'] = 'male_speaker'
        
        if 'young' in description:
            characteristics['age'] = 'young'
        elif 'old' in description:
            characteristics['age'] = 'old'
        
        if 'happy' in description:
            characteristics['emotion'] = 'happy'
        elif 'sad' in description:
            characteristics['emotion'] = 'sad'
        elif 'angry' in description:
            characteristics['emotion'] = 'angry'
        
        # Ensure speaker is always set for XTTS
        if 'speaker' not in characteristics or not characteristics['speaker']:
            characteristics['speaker'] = 'default_speaker'
        
        return characteristics

# Create global instance
voice_mapper = VoiceMapper()

# Export for compatibility
__all__ = ['voice_mapper', 'VoiceMapper']
