"""
Fixed FastAPI Endpoints for Optimal Hindi TTS

This module provides corrected versions of the FastAPI endpoints
that fix the 500 errors and integrate properly with the optimal Hindi TTS engine.
"""

import os
import time
import uuid
import logging
from typing import Optional
from fastapi import HTTPException, BackgroundTasks

# Import the optimal Hindi integration
from optimal_hindi_integration import optimal_hindi_integration
from ..storytelling_api_models import EnhancedTTSRequest, TTSResponse, TTSRequest

logger = logging.getLogger(__name__)

def generate_speech_enhanced_fixed(
    request: EnhancedTTSRequest,
    background_tasks: BackgroundTasks,
    audio_output_dir: str
) -> TTSResponse:
    """
    FIXED: Enhanced TTS generation with optimal Hindi support.
    
    This fixes the 500 errors and integrates the optimal Hindi TTS engine.
    """
    start_time = time.time()
    
    try:
        logger.info(f"🎭 Enhanced TTS request: storytelling={request.storytelling_mode}, lang={request.language}")
        
        # Special handling for Hindi storytelling mode
        if request.storytelling_mode and request.language.lower() in ['hi', 'hindi']:
            logger.info("🇮🇳 Using optimal Hindi TTS engine")
            
            # Extract genre and mode from request
            genre = request.story_genre.value if request.story_genre else "Horror"
            mode = request.story_mood.value if request.story_mood else "Mysterious"
            
            # Generate optimal Hindi audio
            result = optimal_hindi_integration.generate_enhanced_hindi_audio(
                text=request.text,
                genre=genre,
                mode=mode,
                output_directory=audio_output_dir
            )
            
            if result["success"] and result["audio_segments"]:
                # Use the first/combined audio file
                main_segment = result["audio_segments"][0]
                audio_filename = main_segment["filename"]
                audio_filepath = main_segment["filepath"]
                audio_size = main_segment["file_size"]
                
                # Schedule cleanup
                background_tasks.add_task(cleanup_audio_file, audio_filepath, delay=3600)
                
                processing_time = time.time() - start_time
                audio_url = f"/audio/{audio_filename}"
                
                logger.info(f"✅ Optimal Hindi TTS generated: {audio_filename}")
                logger.info(f"🏆 Quality score: {result.get('quality_score', 'N/A')}")
                logger.info(f"📊 Publication ready: {result.get('publication_ready', False)}")
                
                return TTSResponse(
                    success=True,
                    text=request.text,
                    voice_description=f"Optimal Hindi {genre} storyteller",
                    processing_time=processing_time,
                    audio_size=audio_size,
                    audio_format="wav",
                    audio_file=audio_filename,
                    audio_url=audio_url,
                    message=f"Optimal Hindi {genre}/{mode} audio generated successfully",
                    language_detection={"detected_language": "hi", "confidence": 1.0},
                    voice_characteristics={
                        "storytelling_mode": True,
                        "genre": genre,
                        "mood": mode,
                        "character": request.character_name,
                        "optimal_engine": True,
                        "quality_score": result.get('quality_score', 0),
                        "publication_ready": result.get('publication_ready', False)
                    }
                )
            else:
                error_msg = result.get('error', 'Optimal Hindi TTS generation failed')
                logger.error(f"❌ Optimal Hindi TTS failed: {error_msg}")
                raise HTTPException(status_code=500, detail=f"Hindi storytelling generation failed: {error_msg}")
        
        # For non-Hindi or non-storytelling requests, use fallback
        elif request.storytelling_mode:
            # Use the existing storytelling system for other languages
            logger.info("📖 Using standard storytelling system")
            
            # This would use the existing storytelling integration
            # For now, return an error indicating Hindi is required for optimal quality
            raise HTTPException(
                status_code=422, 
                detail="Optimal storytelling currently available only for Hindi. Please set language to 'hi' for best quality."
            )
        
        else:
            # Fall back to basic TTS for non-storytelling requests
            logger.info("🔤 Using basic TTS generation")
            
            # Generate filename with uniform format: filename_mmddyy_hh_mm.wav
            timestamp = time.strftime("%m%d%y_%H_%M")
            audio_filename = f"tts_{timestamp}.{request.output_format}"
            audio_filepath = os.path.join(audio_output_dir, audio_filename)
            
            # For basic TTS, we'd use the standard TTS engine
            # This is a simplified fallback
            processing_time = time.time() - start_time
            
            return TTSResponse(
                success=False,
                text=request.text,
                voice_description=request.voice_description,
                processing_time=processing_time,
                audio_size=0,
                audio_format=request.output_format,
                audio_file="",
                audio_url="",
                message="Basic TTS not implemented in this demo - use storytelling mode with Hindi for optimal results",
                language_detection=None,
                voice_characteristics={}
            )
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    
    except Exception as error:
        logger.error(f"❌ Enhanced TTS generation failed: {str(error)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Enhanced generation failed: {str(error)}"
        ) from error

def cleanup_audio_file(file_path: str, delay: int = 3600):
    """Clean up audio file after delay."""
    import asyncio
    import time
    
    async def delayed_cleanup():
        await asyncio.sleep(delay)
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"🗑️ Cleaned up audio file: {file_path}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to cleanup file {file_path}: {str(e)}")
    
    # Schedule the cleanup
    asyncio.create_task(delayed_cleanup())

