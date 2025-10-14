"""
Storytelling Integration Layer for Web Interface

This module provides a clean separation between the web interface and
the storytelling backend. It acts as an adapter/bridge that:

- Translates web requests to storytelling configurations
- Manages storytelling sessions and character voices
- Handles error translation and response formatting
- Provides backward compatibility with existing TTS functionality
- Enables easy testing and regression handling

Architecture:
Web Interface -> Integration Layer -> Storytelling Backend
                    ^
            (This module - isolated & testable)
"""

import logging
import os
import re
import time
import uuid
from typing import Dict, List, Optional, Any, NamedTuple

# Third-party imports
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    AudioSegment = None
    PYDUB_AVAILABLE = False

# Import our storytelling customizations
from src.tts_storytelling.storytelling import (
    XTTSStoryCustomizer,
    XTTSStoryConfig,
    XTTSLanguage,
    StoryGenre,
    StoryMood
)

# Import existing TTS app for integration
from src.tts_storytelling.main import (
    TTSStorytellingApp,
    TTSException,
    TTSValidationError
)

# Import configuration management
from src.tts_storytelling.utils.config_manager import (
    ConfigurationManager,
    TTSConfiguration
)
from dataclasses import asdict

# Import intelligent dialogue processor
from src.tts_storytelling.core.intelligent_dialogue_processor import IntelligentDialogueProcessor


class AudioParams(NamedTuple):
    """Audio parameter configuration."""
    sample_rate: int
    channels: int
    sample_width: int


class StoryGenerationConfig(NamedTuple):
    """Configuration for story generation."""
    session_id: str
    story_text: str
    output_directory: str
    genre: Optional[str] = None
    mood: Optional[str] = None
    language: str = "en"
    custom_params: Optional[Dict[str, Any]] = None


class StorytellingIntegrationError(Exception):
    """Custom exception for storytelling integration issues."""


class StorytellingSession:
    """
    Represents a storytelling session with configuration and state.

    This keeps session data separate from the web interface,
    making it easy to test and manage.
    """

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.created_at = time.time()
        self.config: Optional[XTTSStoryConfig] = None
        self.character_voices: Dict[str, List[str]] = {}
        self.last_used = time.time()
        self.customizer = XTTSStoryCustomizer()

    def update_last_used(self):
        """Update the last used timestamp."""
        self.last_used = time.time()

    def is_expired(self, max_age_seconds: int = 3600) -> bool:
        """Check if session has expired."""
        return (time.time() - self.last_used) > max_age_seconds

    def set_story_config(self, *,
                         genre: Optional[str] = None,
                         mood: Optional[str] = None,
                         language: str = "en",
                         custom_params: Optional[Dict[str, Any]] = None
                         ) -> Dict[str, Any]:
        """
        Configure the story settings for this session.

        Returns:
            Dictionary with configuration status and details
        """
        try:
            # Convert string parameters to enums
            genre_enum = self._convert_genre(genre)
            mood_enum = self._convert_mood(mood)
            language_enum = self._convert_language(language)

            # Create configuration
            self.config = self.customizer.create_story_config(
                genre=genre_enum,
                mood=mood_enum,
                language=language_enum,
                custom_params=custom_params
            )

            self.update_last_used()

            return {
                "success": True,
                "message": "Story configuration updated successfully",
                "config_summary": {
                    "genre": genre,
                    "mood": mood,
                    "language": language,
                    "temperature": self.config.temperature,
                    "repetition_penalty": self.config.repetition_penalty,
                    "top_p": self.config.top_p
                }
            }

        except (ValueError, StorytellingIntegrationError) as error:
            raise StorytellingIntegrationError(
                f"Configuration failed: {error}"
            ) from error

    def _convert_genre(self, genre: Optional[str]) -> Optional[StoryGenre]:
        """Convert string genre to enum."""
        if not genre:
            return None
        try:
            return StoryGenre(genre.lower())
        except ValueError as exc:
            available_genres = [g.value for g in StoryGenre]
            raise StorytellingIntegrationError(
                f"Invalid genre '{genre}'. Available: {available_genres}"
            ) from exc

    def _convert_mood(self, mood: Optional[str]) -> Optional[StoryMood]:
        """Convert string mood to enum."""
        if not mood:
            return None
        try:
            return StoryMood(mood.lower())
        except ValueError as exc:
            available_moods = [m.value for m in StoryMood]
            raise StorytellingIntegrationError(
                f"Invalid mood '{mood}'. Available: {available_moods}"
            ) from exc

    def _convert_language(self, language: str) -> XTTSLanguage:
        """Convert string language to enum."""
        try:
            return XTTSLanguage(language.lower())
        except ValueError as exc:
            available_languages = [lang.value for lang in XTTSLanguage]
            raise StorytellingIntegrationError(
                f"Invalid language '{language}'. Available: {available_languages}"
            ) from exc

    def add_character_voice(self,
                            character_name: str,
                            voice_file_paths: List[str]) -> Dict[str, Any]:
        """
        Add character voice to the session.

        Returns:
            Dictionary with operation status and details
        """
        try:
            if not self.config:
                raise StorytellingIntegrationError(
                    "Story configuration required before adding character voices"
                )

            # Add to XTTS configuration
            success = self.customizer.add_character_voice(
                self.config, character_name, voice_file_paths
            )

            if success:
                # Keep track in session
                self.character_voices[character_name] = voice_file_paths
                self.update_last_used()

                return {
                    "success": True,
                    "message": f"Character voice added: {character_name}",
                    "character_name": character_name,
                    "voice_files_count": len(voice_file_paths)
                }

            raise StorytellingIntegrationError(
                f"Failed to add voice for character: {character_name}"
            )

        except (StorytellingIntegrationError, RuntimeError) as error:
            raise StorytellingIntegrationError(
                f"Character voice addition failed: {error}"
            ) from error

    def set_narrator_voice(self, voice_file_path: str) -> Dict[str, Any]:
        """
        Set the narrator voice for the session.

        Returns:
            Dictionary with operation status
        """
        try:
            if not self.config:
                raise StorytellingIntegrationError(
                    "Story configuration required before setting narrator voice"
                )

            success = self.customizer.set_narrator_voice(self.config, voice_file_path)

            if success:
                self.update_last_used()
                return {
                    "success": True,
                    "message": "Narrator voice set successfully",
                    "narrator_voice_file": voice_file_path
                }

            raise StorytellingIntegrationError("Failed to set narrator voice")

        except (StorytellingIntegrationError, RuntimeError) as error:
            raise StorytellingIntegrationError(
                f"Narrator voice setting failed: {error}"
            ) from error

    def get_xtts_parameters(self) -> Dict[str, Any]:
        """Get XTTS parameters for this session's configuration."""
        if not self.config:
            raise StorytellingIntegrationError("No story configuration set")

        return self.customizer.get_xtts_generation_params(self.config)

    def process_story_text(self, story_text: str) -> Dict[str, Any]:
        """
        Process story text with character assignment and dialogue extraction.

        Returns:
            Processed story segments with XTTS parameters
        """
        try:
            if not self.config:
                raise StorytellingIntegrationError("Story configuration required")

            result = self.customizer.generate_story_with_characters(story_text, self.config)
            self.update_last_used()

            return {
                "success": True,
                "processed_story": result,
                "segments_count": result["total_segments"],
                "has_dialogue": any(
                    segment["segment_type"] == "dialogue"
                    for segment in result["segments"]
                )
            }

        except (StorytellingIntegrationError, RuntimeError) as error:
            raise StorytellingIntegrationError(
                f"Story processing failed: {error}"
            ) from error


class StorytellingIntegrationManager:
    """
    Manages storytelling sessions and provides integration services.

    This class isolates all storytelling logic from the web interface,
    making it easy to test, modify, and maintain.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger(__name__)
        self.sessions: Dict[str, StorytellingSession] = {}
        self.tts_app: Optional[TTSStorytellingApp] = None

        # Initialize processors
        self.intelligent_dialogue_processor = IntelligentDialogueProcessor(
            logger=self.logger
        )

        self.logger.info(
            "Storytelling Integration Manager initialized with supreme quality "
            "enhancement capabilities"
        )

    def set_tts_app(self, tts_app: TTSStorytellingApp):
        """Set the TTS application instance."""
        self.tts_app = tts_app
        self.logger.info("TTS application connected to storytelling integration")

    def create_session(self, session_id: Optional[str] = None) -> str:
        """
        Create a new storytelling session.

        Returns:
            Session ID
        """
        if not session_id:
            session_id = f"story_{uuid.uuid4().hex[:12]}"

        # Clean up expired sessions first
        self._cleanup_expired_sessions()

        session = StorytellingSession(session_id)
        self.sessions[session_id] = session

        self.logger.info("Created storytelling session: %s", session_id)
        return session_id

    def get_session(self, session_id: str) -> StorytellingSession:
        """Get session by ID, raise error if not found."""
        if session_id not in self.sessions:
            raise StorytellingIntegrationError(f"Session not found: {session_id}")

        session = self.sessions[session_id]
        if session.is_expired():
            del self.sessions[session_id]
            raise StorytellingIntegrationError(f"Session expired: {session_id}")

        return session

    def _cleanup_expired_sessions(self):
        """Remove expired sessions."""
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if session.is_expired()
        ]

        for session_id in expired_sessions:
            del self.sessions[session_id]
            self.logger.info("Cleaned up expired session: %s", session_id)

    def configure_story_session(  # pylint: disable=too-many-arguments
            self,
            session_id: str,
            *,
            genre: Optional[str] = None,
            mood: Optional[str] = None,
            language: str = "en",
            custom_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Configure storytelling for a session."""
        try:
            session = self.get_session(session_id)
            return session.set_story_config(
                genre=genre, mood=mood, language=language, custom_params=custom_params
            )
        except (StorytellingIntegrationError, RuntimeError) as error:
            self.logger.error("Session configuration failed: %s", error)
            raise

    def add_session_character(self,
                              session_id: str,
                              character_name: str,
                              voice_files: List[str]) -> Dict[str, Any]:
        """Add character voice to a session."""
        try:
            session = self.get_session(session_id)
            return session.add_character_voice(character_name, voice_files)
        except (StorytellingIntegrationError, RuntimeError) as error:
            self.logger.error("Character addition failed: %s", error)
            raise

    def set_session_narrator(self,
                             session_id: str,
                             voice_file: str) -> Dict[str, Any]:
        """Set narrator voice for a session."""
        try:
            session = self.get_session(session_id)
            return session.set_narrator_voice(voice_file)
        except (StorytellingIntegrationError, RuntimeError) as error:
            self.logger.error("Narrator setting failed: %s", error)
            raise

    def generate_story_audio(self,
                             session_id: str,
                             story_text: str,
                             output_directory: str) -> Dict[str, Any]:
        """
        Generate story audio using the configured session.
        """
        try:
            if not self.tts_app:
                # Load configuration with validation pipeline enabled
                config_manager = ConfigurationManager(logger=self.logger)
                tts_config = config_manager.load_configuration()
                
                # Convert dataclass to dict for compatibility
                config_dict = asdict(tts_config)
                
                self.logger.info(
                    f"🔷 Loaded configuration with use_systematic_validation = "
                    f"{config_dict.get('use_systematic_validation', False)}"
                )
                
                self.tts_app = TTSStorytellingApp(config=config_dict)
                self.logger.warning(
                    "TTS app auto-initialized - should be connected at startup"
                )

            session = self.get_session(session_id)
            config = StoryGenerationConfig(
                session_id=session_id,
                story_text=story_text,
                output_directory=output_directory
            )
            return self._process_story_generation(session, config)

        except (StorytellingIntegrationError, RuntimeError) as error:
            self.logger.error("Story audio generation failed: %s", error)
            raise StorytellingIntegrationError(
                f"Audio generation failed: {error}"
            ) from error

    def _process_story_generation(self,
                                  session: StorytellingSession,
                                  config: StoryGenerationConfig) -> Dict[str, Any]:
        """Process story generation with intelligent dialogue handling."""
        # Extract language information
        language_hint = self._get_language_hint(session)

        # Process story segments
        dialogue_segments, story_processing_result = self._extract_story_segments(
            config.story_text, session, language_hint
        )

        # Convert to processed story format
        processed_story = self._prepare_processed_story(
            dialogue_segments, story_processing_result
        )

        # Generate audio segments
        return self._generate_audio_segments(
            processed_story, story_processing_result, config.output_directory, dialogue_segments
        )

    def _get_language_hint(self, session: StorytellingSession) -> str:
        """Extract language hint from session configuration."""
        session_language = getattr(session.config, 'language', None)
        if session_language is None:
            return 'en'
        return (session_language.value
                if hasattr(session_language, 'value')
                else str(session_language))

    def _extract_story_segments(self,
                                story_text: str,
                                session: StorytellingSession,
                                language_hint: str) -> tuple:
        """Extract story segments using intelligent dialogue processing."""
        # Use intelligent dialogue processor for all stories (simplified)
        self.logger.info("Using intelligent dialogue processing for %s", language_hint)
        dialogue_segments = self.intelligent_dialogue_processor.extract_dialogue_segments(
            story_text, language_hint=language_hint
        )

        # Convert to expected format
        if isinstance(dialogue_segments, dict):
            dialogue_segments = dialogue_segments.get('segments', [])
            self.logger.info(
                "Complete processing extracted %d segments", len(dialogue_segments)
            )

            if dialogue_segments:
                # Create processing result for complete method
                detected_languages = list(set(
                    seg.get('language') for seg in dialogue_segments if seg.get('language')
                ))
                primary_language = detected_languages[0] if detected_languages else 'unknown'

                story_processing_result = {
                    "success": True,
                    "has_dialogue": any(
                        seg.get('type') == 'dialogue' for seg in dialogue_segments
                    ),
                    "processing_method": "complete_story_processing",
                    "detected_language": primary_language
                }
                return dialogue_segments, story_processing_result

        # Fallback to session processing
        self.logger.info("Using standard session processing")
        story_processing_result = session.process_story_text(story_text)
        if not story_processing_result["success"]:
            raise StorytellingIntegrationError("Story processing failed")

        processed_story = story_processing_result["processed_story"]
        return processed_story["segments"], story_processing_result

    def _prepare_processed_story(self,
                                 dialogue_segments: List[Dict[str, Any]],
                                 story_processing_result: Dict[str, Any]
                                 ) -> Dict[str, Any]:
        """Prepare processed story structure from dialogue segments."""
        if story_processing_result.get("processing_method") == "complete_story_processing":
            return self._convert_dialogue_segments_to_story(
                dialogue_segments, story_processing_result
            )

        # Already processed by session, return as-is
        return {"segments": dialogue_segments, "total_segments": len(dialogue_segments)}

    def _convert_dialogue_segments_to_story(self,
                                            dialogue_segments: List[Dict[str, Any]],
                                            story_processing_result: Dict[str, Any]
                                            ) -> Dict[str, Any]:
        """Convert dialogue segments to story format with enhancements."""
        primary_language = story_processing_result.get("detected_language", "unknown")
        unique_characters = list(set(seg['character'] for seg in dialogue_segments))

        processed_story = {
            "segments": [],
            "total_segments": len(dialogue_segments),
            "characters_detected": unique_characters,
            "has_intelligent_dialogue": True,
            "primary_language": primary_language
        }

        for segment in dialogue_segments:
            enhanced_segment = self._enhance_segment_with_quality(
                segment, primary_language, unique_characters
            )
            processed_story["segments"].append(enhanced_segment)

        return processed_story

    def _enhance_segment_with_quality(self,
                                      segment: Dict[str, Any],
                                      primary_language: str,
                                      unique_characters: List[str]) -> Dict[str, Any]:
        """Enhance segment with quality parameters."""
        character = segment['character']

        # Use default XTTS parameters (simplified)
        xtts_params = {
            'temperature': 0.75,
            'speed': 0.90,
            'repetition_penalty': 5.0,
            'top_p': 0.85,
            'top_k': 50
        }

        # Apply voice configuration if available
        voice_config = segment.get('voice_config', {})
        if voice_config:
            xtts_params.update(voice_config)

        # Apply Hindi-specific adjustments if needed
        if str(primary_language).lower() in ['hi', 'hindi', 'mixed', 'hinglish']:
            character_index = (unique_characters.index(character)
                               if character in unique_characters else 0)
            # Add Hindi-specific parameters
            xtts_params['speed'] = 0.85 if character_index % 2 == 0 else 0.88
            xtts_params['temperature'] = 0.70 + (character_index * 0.05)

        return {
            "text": segment["text"],
            "character": character,
            "segment_type": segment.get("type", "dialogue"),
            "xtts_params": xtts_params,
            "requires_pause_before": segment.get("requires_pause_before", False),
            "requires_pause_after": segment.get("requires_pause_after", False),
            "pause_duration_before": segment.get("pause_duration_before", 0.6),
            "pause_duration_after": segment.get("pause_duration_after", 0.4),
            "character_role": segment.get("character_role", None),
            "language": segment.get("language", 'unknown'),
            "character_index": (unique_characters.index(character)
                                if character in unique_characters else 0)
        }

    def _generate_audio_segments(self,
                                 processed_story: Dict[str, Any],
                                 story_processing_result: Dict[str, Any],
                                 output_directory: str,
                                 dialogue_segments: List[Dict[str, Any]]
                                 ) -> Dict[str, Any]:
        """Generate audio for all story segments."""
        # Generate filename
        story_filename = self.intelligent_dialogue_processor.create_intelligent_filename(
            dialogue_segments, "dialogue_story"
        )

        # Process segments
        audio_files, total_time = self._process_all_segments(
            processed_story["segments"], output_directory
        )

        # Combine if needed
        combined_audio_path = self._combine_segments_if_needed(
            audio_files, output_directory, story_filename
        )

        return self._create_generation_result(
            processed_story, story_processing_result, audio_files,
            total_time=total_time, combined_path=combined_audio_path
        )

    def _process_all_segments(self,
                              segments: List[Dict[str, Any]],
                              output_directory: str) -> tuple:
        """Process all segments and return audio files and total time."""
        audio_files = []
        total_processing_time = 0

        for i, segment in enumerate(segments):
            result = self._generate_single_segment(i, segment, output_directory)
            total_processing_time += result["processing_time"]

            if result["success"]:
                audio_files.append(result["audio_info"])
            else:
                self.logger.warning(
                    "Segment %d generation failed: %s", i, result.get('error')
                )

        return audio_files, total_processing_time

    def _combine_segments_if_needed(self,
                                    audio_files: List[Dict[str, Any]],
                                    output_directory: str,
                                    story_filename: str) -> Optional[str]:
        """Combine audio segments if there are multiple."""
        if len(audio_files) <= 1:
            return None

        combined_audio_path = os.path.join(output_directory, story_filename)
        try:
            success = self._attempt_supreme_concatenation(
                audio_files, combined_audio_path
            )

            if success:
                self._update_audio_files_for_combined(
                    audio_files, combined_audio_path, story_filename
                )
                return combined_audio_path

        except OSError as error:
            self.logger.error("Audio concatenation failed: %s", error)

        return None

    def _attempt_supreme_concatenation(self,
                                       audio_files: List[Dict[str, Any]],
                                       combined_audio_path: str) -> bool:
        """Attempt concatenation using basic audio processing."""
        filepaths = [af.get('filepath', '') for af in audio_files if af.get('filepath')]

        if not filepaths:
            return False

        if not PYDUB_AVAILABLE or AudioSegment is None:
            return False

        try:
            # Use basic audio concatenation (supreme quality enhancer removed)
            combined = AudioSegment.empty()
            for filepath in filepaths:
                audio_segment = AudioSegment.from_wav(filepath)
                combined += audio_segment
            combined.export(combined_audio_path, format="wav")
            return True
        except OSError:
            return False

    def _update_audio_files_for_combined(self,
                                         audio_files: List[Dict[str, Any]],
                                         combined_audio_path: str,
                                         story_filename: str):
        """Update audio files list with combined file information."""
        combined_size = (os.path.getsize(combined_audio_path)
                         if os.path.exists(combined_audio_path) else 0)
        total_time = sum(af.get("processing_time", 0) for af in audio_files)

        audio_files[0] = {
            "segment_index": 0,
            "filename": story_filename,
            "filepath": combined_audio_path,
            "character": "combined_story",
            "segment_type": "combined",
            "processing_time": total_time,
            "file_size": combined_size
        }
        audio_files[:] = [audio_files[0]]

    def _create_generation_result(  # pylint: disable=too-many-arguments
            self,
            processed_story: Dict[str, Any],
            story_processing_result: Dict[str, Any],
            audio_files: List[Dict[str, Any]],
            *,
            total_time: float,
            combined_path: Optional[str]
    ) -> Dict[str, Any]:
        """Create the final generation result dictionary."""
        return {
            "success": True,
            "session_id": processed_story.get("session_id"),
            "segments_generated": len(audio_files),
            "total_processing_time": total_time,
            "audio_segments": audio_files,
            "combined_audio": combined_path,
            "story_metadata": {
                "total_segments": len(processed_story["segments"]),
                "has_dialogue": story_processing_result["has_dialogue"],
                "characters_used": processed_story.get("characters_detected", []),
                "genre": None,
                "language": processed_story.get("primary_language", "en")
            }
        }

    def _generate_single_segment(
            self,
            segment_index: int,
            segment: Dict[str, Any],
            output_directory: str
    ) -> Dict[str, Any]:
        """Generate audio for a single segment."""
        character = segment.get("character", "Unknown")
        segment_text = segment["text"]

        # Create filename with uniform format: filename_mmddyy_hh_mm.wav
        safe_character = self._sanitize_filename(character)
        safe_text = self._sanitize_filename(segment_text[:30])
        timestamp = time.strftime("%m%d%y_%H_%M")
        filename = f"segment_{segment_index:03d}_{safe_character}_{safe_text}_{timestamp}.wav"
        filepath = os.path.join(output_directory, filename)

        # Generate audio
        start_time = time.time()
        result = self._generate_segment_audio(
            text=segment_text,
            output_path=filepath,
            xtts_params=segment["xtts_params"],
            segment_info=segment
        )
        processing_time = time.time() - start_time

        if result["success"]:
            return {
                "success": True,
                "processing_time": processing_time,
                "audio_info": {
                    "segment_index": segment_index,
                    "filename": filename,
                    "filepath": filepath,
                    "character": character,
                    "segment_type": segment["segment_type"],
                    "processing_time": processing_time,
                    "file_size": (os.path.getsize(filepath)
                                  if os.path.exists(filepath) else 0)
                }
            }

        return {
            "success": False,
            "error": result.get("error", "Unknown error"),
            "processing_time": processing_time
        }

    def _generate_segment_audio(self,
                                text: str,
                                output_path: str,
                                xtts_params: Dict[str, Any],
                                segment_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate audio for a single story segment."""
        try:
            if self.tts_app is None:
                raise TTSException("TTS app not initialized")

            character = segment_info.get("character")
            voice_description = f"storytelling-{character}" if character else "narrator"

            # Sanitize XTTS parameters
            clean_params = self._sanitize_xtts_params(xtts_params)

            result = self.tts_app.generate_speech(
                text=text,
                voice_description=voice_description,
                output_path=output_path,
                speed=1.0,
                voice_params=clean_params
            )
            return result

        except (TTSException, TTSValidationError) as error:
            self.logger.error("Segment audio generation failed: %s", error)
            return {"success": False, "error": str(error)}

    def _sanitize_xtts_params(self, xtts_params: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize XTTS parameters for TTS engine compatibility."""
        clean_params = {}
        for key, value in xtts_params.items():
            try:
                if isinstance(value, (str, int, float, bool)):
                    clean_params[key] = value
                elif hasattr(value, 'value'):
                    clean_params[key] = str(value.value)
                elif isinstance(value, (list, tuple)):
                    clean_list = [
                        str(item.value) if hasattr(item, 'value') else str(item)
                        for item in value
                    ]
                    clean_params[key] = clean_list
                else:
                    clean_params[key] = str(value)
            except (AttributeError, TypeError) as param_error:
                self.logger.warning(
                    "Skipping problematic XTTS param %s: %s", key, param_error
                )
        return clean_params

    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for filesystem compatibility."""
        # Handle None or empty values
        if not filename:
            return "unknown"
        
        # Convert to string if not already
        filename = str(filename)
        
        # Remove invalid characters
        sanitized = re.sub(r'[<>:"|?*\\\/]', '', filename)
        sanitized = sanitized.replace('"', '').replace("'", '')
        sanitized = sanitized.replace('।', '').replace(',', '_')
        sanitized = sanitized.replace('?', '').replace('!', '')

        # Replace spaces and clean up
        sanitized = re.sub(r'\s+', '_', sanitized)
        sanitized = re.sub(r'_{2,}', '_', sanitized)
        sanitized = sanitized.strip('_')

        # Ensure valid filename
        if not sanitized or len(sanitized) < 2:
            sanitized = "segment"

        if len(sanitized) > 50:
            sanitized = sanitized[:50].rstrip('_')

        return sanitized

    def get_available_presets(self) -> Dict[str, Any]:
        """Get available storytelling presets."""
        return {
            "genres": {
                genre.value: {
                    "name": genre.name.title(),
                    "description": f"Optimized for {genre.value} storytelling"
                }
                for genre in StoryGenre
            },
            "moods": {
                mood.value: {
                    "name": mood.name.title(),
                    "description": f"Emotional tone: {mood.value}"
                }
                for mood in StoryMood
            },
            "languages": [
                {"code": lang.value, "name": lang.name.title()}
                for lang in XTTSLanguage
            ]
        }

    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """Get current session status and configuration."""
        try:
            session = self.get_session(session_id)
            return {
                "success": True,
                "session_id": session_id,
                "created_at": session.created_at,
                "last_used": session.last_used,
                "has_config": session.config is not None,
                "character_count": len(session.character_voices),
                "characters": list(session.character_voices.keys()),
                "has_narrator": (session.config and
                                 session.config.narrator_voice is not None),
                "language": (session.config.language.value
                             if session.config else None),
                "xtts_params": (session.get_xtts_parameters()
                                if session.config else None)
            }
        except (StorytellingIntegrationError, RuntimeError) as error:
            raise StorytellingIntegrationError(
                f"Session status check failed: {error}"
            ) from error


# Singleton instance for the web interface
_INTEGRATION_MANAGER = None


def get_integration_manager(
        logger: Optional[logging.Logger] = None
) -> StorytellingIntegrationManager:
    """Get the singleton integration manager instance."""
    global _INTEGRATION_MANAGER  # pylint: disable=global-statement
    if _INTEGRATION_MANAGER is None:
        _INTEGRATION_MANAGER = StorytellingIntegrationManager(logger)
    return _INTEGRATION_MANAGER
