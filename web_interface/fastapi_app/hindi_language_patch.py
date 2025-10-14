"""
Hindi Language Support Patch for FastAPI

This module provides a quick patch to add Hindi language support
to the FastAPI endpoints without major system changes.
"""

import sys
import os
sys.path.append('../../src')

from src.tts_storytelling.core.optimal_hindi_tts import OptimalHindiTTSEngine

class HindiLanguagePatch:
    """Patch to add Hindi language support to the existing system."""
    
    def __init__(self):
        """Initialize the Hindi language patch."""
        self.optimal_engine = OptimalHindiTTSEngine()
        self.supported = True
        
    def is_hindi_request(self, language: str) -> bool:
        """Check if this is a Hindi language request."""
        return language.lower() in ['hi', 'hindi']
    
    def generate_hindi_audio(self, text: str, genre: str = "Horror", mode: str = "Mysterious") -> dict:
        """Generate Hindi audio using the optimal engine."""
        try:
            result = self.optimal_engine.generate_optimal_hindi_audio(
                text=text,
                genre=genre,
                mode=mode
            )
            
            if result['success']:
                return {
                    'success': True,
                    'audio_file_path': result['audio_file_path'],
                    'quality_score': result['quality_score'],
                    'publication_ready': result['publication_ready'],
                    'generation_time': result['generation_time'],
                    'sample_rate': result['sample_rate'],
                    'voice_sample_used': result['voice_sample_used']
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Hindi TTS generation failed')
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Hindi language patch error: {str(e)}'
            }

# Global instance
hindi_patch = HindiLanguagePatch()

