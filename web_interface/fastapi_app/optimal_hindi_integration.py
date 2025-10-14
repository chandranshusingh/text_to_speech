"""
Optimal Hindi TTS Integration for FastAPI

This module provides a clean integration of the optimal Hindi TTS engine
with the existing FastAPI infrastructure, fixing the 500 errors and
ensuring proper Hindi language support.
"""

import os
import time
import tempfile
import logging
from typing import Dict, Any, Optional

# Import the optimal engine
import sys
sys.path.append('../../src')
from src.tts_storytelling.core.optimal_hindi_tts import OptimalHindiTTSEngine

logger = logging.getLogger(__name__)

class OptimalHindiTTSIntegration:
    """Integration layer for optimal Hindi TTS with FastAPI."""
    
    def __init__(self):
        """Initialize the integration with optimal engine."""
        self.optimal_engine = OptimalHindiTTSEngine()
        logger.info("🏆 Optimal Hindi TTS Integration initialized")
    
    def generate_enhanced_hindi_audio(
        self, 
        text: str, 
        genre: str = "Horror", 
        mode: str = "Mysterious",
        output_directory: str = "."
    ) -> Dict[str, Any]:
        """
        Generate enhanced Hindi audio using the optimal engine.
        
        Args:
            text: Hindi text to convert
            genre: Story genre
            mode: Story mode  
            output_directory: Directory to save audio files
            
        Returns:
            Result compatible with FastAPI response format
        """
        try:
            logger.info(f"🎭 Generating optimal Hindi audio for {genre}/{mode}")
            
            # Generate optimal audio
            result = self.optimal_engine.generate_optimal_hindi_audio(
                text=text,
                genre=genre,
                mode=mode
            )
            
            if not result['success']:
                return {
                    'success': False,
                    'error': result.get('error', 'Hindi TTS generation failed'),
                    'audio_segments': []
                }
            
            # Move the generated file to the output directory with uniform format: filename_mmddyy_hh_mm.wav
            original_path = result['audio_file_path']
            timestamp = time.strftime("%m%d%y_%H_%M")
            filename = f"optimal_hindi_{timestamp}.wav"
            final_path = os.path.join(output_directory, filename)
            
            # Copy file to final location
            if os.path.exists(original_path):
                import shutil
                shutil.move(original_path, final_path)
                
                # Get file size
                file_size = os.path.getsize(final_path)
                
                # Return format compatible with storytelling integration
                return {
                    'success': True,
                    'audio_segments': [{
                        'segment_index': 0,
                        'filename': filename,
                        'filepath': final_path,
                        'character': None,
                        'segment_type': 'story',
                        'processing_time': result['generation_time'],
                        'file_size': file_size
                    }],
                    'combined_audio': final_path,
                    'total_segments': 1,
                    'total_processing_time': result['generation_time'],
                    'quality_score': result['quality_score'],
                    'publication_ready': result['publication_ready']
                }
            else:
                return {
                    'success': False,
                    'error': 'Audio file generation failed - file not found',
                    'audio_segments': []
                }
                
        except Exception as e:
            logger.error(f"❌ Optimal Hindi TTS integration failed: {str(e)}")
            return {
                'success': False,
                'error': f'Optimal Hindi TTS error: {str(e)}',
                'audio_segments': []
            }

# Global instance for FastAPI integration
optimal_hindi_integration = OptimalHindiTTSIntegration()

