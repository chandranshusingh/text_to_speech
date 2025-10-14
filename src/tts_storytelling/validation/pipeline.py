"""
Systematic Validation Pipeline

Implements comprehensive multi-stage validation for TTS generation:
1. Parse and store text chunks with metadata
2. Validate chunks against original text for completeness
3. Generate audio for validated chunks only
4. Validate audio quality (duration, amplitude, speech rate)
5. Smart concatenation with graceful error handling

Uses efficient data structures (OrderedDict, dataclasses, numpy arrays)
for optimal performance and memory usage.
"""

import re
import time
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
from collections import OrderedDict
import numpy as np


@dataclass
class TextChunk:
    """Efficient data structure for storing text chunks with metadata."""
    
    chunk_id: int
    content: str
    start_pos: int
    end_pos: int
    char_count: int
    word_count: int
    validated: bool = False
    validation_errors: List[str] = field(default_factory=list)
    
    def validate_against_original(self, original_text: str) -> bool:
        """
        Validate this chunk's content is represented in original text.
        
        Uses normalized text comparison (removes pause markers, normalizes whitespace)
        and word-level validation for robustness.
        
        Args:
            original_text: The original input text
            
        Returns:
            True if validation passes, False otherwise
        """
        self.validation_errors.clear()
        
        def normalize_text(text: str) -> str:
            """Normalize text by removing pause markers and extra whitespace."""
            # Remove pause markers
            text = re.sub(r'<pause:\d+(?:\.\d+)?(?:s|ms)>', '', text)
            text = re.sub(r'\|{2,4}', '', text)
            # Normalize whitespace
            text = re.sub(r'\s+', ' ', text)
            return text.strip()
        
        normalized_chunk = normalize_text(self.content)
        normalized_original = normalize_text(original_text)
        
        # Check if normalized content is in normalized original
        if normalized_chunk not in normalized_original:
            # Try word-level validation - check if significant words are present
            chunk_words = set(w for w in normalized_chunk.split() if len(w) > 2)
            original_words = set(normalized_original.split())
            
            words_found = chunk_words & original_words
            words_missing = chunk_words - original_words
            
            coverage = (len(words_found) / len(chunk_words) * 100) if len(chunk_words) > 0 else 100
            
            if coverage < 90:  # Require 90% word coverage
                self.validation_errors.append(
                    f"Only {coverage:.1f}% of chunk words found in original"
                )
                if words_missing:
                    sample_missing = list(words_missing)[:3]
                    self.validation_errors.append(f"Missing words: {sample_missing}")
                self.validated = False
                return False
        
        # Check character count matches
        if len(self.content) != self.char_count:
            self.validation_errors.append(
                f"Char count mismatch: {len(self.content)} vs {self.char_count}"
            )
            self.validated = False
            return False
        
        # Check word count matches
        actual_words = len(self.content.split())
        if actual_words != self.word_count:
            self.validation_errors.append(
                f"Word count mismatch: {actual_words} vs {self.word_count}"
            )
            self.validated = False
            return False
        
        self.validated = True
        return True


@dataclass
class AudioChunk:
    """Efficient data structure for storing audio chunks with quality metrics."""
    
    chunk_id: int
    audio_data: np.ndarray
    text_chunk_ref: TextChunk
    duration: float
    sample_rate: int
    amplitude_max: float
    amplitude_mean: float
    validated: bool = False
    validation_errors: List[str] = field(default_factory=list)
    
    def validate_audio_quality(self) -> bool:
        """
        Validate audio quality metrics.
        
        Checks:
        - Audio is not empty
        - Audio is not silent
        - Duration is reasonable
        - Speech rate is within expected range (5-20 chars/sec)
        
        Returns:
            True if validation passes, False otherwise
        """
        self.validation_errors.clear()
        
        # Check audio is not empty
        if len(self.audio_data) == 0:
            self.validation_errors.append("Audio data is empty")
            self.validated = False
            return False
        
        # Check audio is not silent
        if self.amplitude_max < 0.001:
            self.validation_errors.append(
                f"Audio is silent (max amplitude: {self.amplitude_max})"
            )
            self.validated = False
            return False
        
        # Check duration is reasonable (at least 0.1s)
        if self.duration < 0.1:
            self.validation_errors.append(f"Audio too short: {self.duration}s")
            self.validated = False
            return False
        
        # Check text-to-audio ratio is reasonable
        # Typical TTS speech: 8-15 chars per second (varies by language/speaking rate)
        # Hindi TTS with Devanagari script: ~10-12 chars/sec
        chars_per_second = (
            len(self.text_chunk_ref.content) / self.duration 
            if self.duration > 0 else 0
        )
        
        # Valid range: 5-20 chars/sec (permissive to account for pauses, emotion, etc.)
        if chars_per_second < 5 or chars_per_second > 20:
            self.validation_errors.append(
                f"Unusual speech rate: {chars_per_second:.1f} chars/sec "
                f"(expected 5-20 chars/sec for {len(self.text_chunk_ref.content)} chars)"
            )
            self.validated = False
            return False
        
        self.validated = True
        return True


class SystematicValidationPipeline:
    """
    Systematic validation pipeline with comprehensive multi-stage checks.
    
    Pipeline stages:
    1. Parse and store text chunks in OrderedDict
    2. Validate chunks completeness (95%+ required)
    3. Generate audio for validated chunks only
    4. Validate audio quality metrics
    5. Smart concatenation (only validated chunks)
    
    Provides graceful error handling and detailed reporting.
    """
    
    def __init__(self, logger=None):
        """
        Initialize the validation pipeline.
        
        Args:
            logger: Optional logger instance for detailed logging
        """
        self.logger = logger
        self.text_chunks: OrderedDict[int, TextChunk] = OrderedDict()
        self.audio_chunks: OrderedDict[int, AudioChunk] = OrderedDict()
        self.validation_report: Dict[str, Any] = {}
        self._original_text: str = ""
    
    def _log(self, level: str, message: str):
        """Internal logging helper."""
        if self.logger:
            log_func = getattr(self.logger, level, self.logger.info)
            log_func(message)
    
    def validate_and_generate(
        self,
        text: str,
        tts_engine,
        voice_params: Dict[str, Any],
        sample_rate: int = 22050
    ) -> Tuple[bool, Optional[np.ndarray], Dict[str, Any]]:
        """
        Main pipeline execution method.
        
        Runs all 5 validation stages and returns validated audio.
        
        Args:
            text: Original input text
            tts_engine: TTS engine instance for audio generation
            voice_params: Voice parameters for TTS
            sample_rate: Audio sample rate (default 22050 Hz)
            
        Returns:
            Tuple of (success, audio_data, report):
            - success: True if all stages passed
            - audio_data: Concatenated audio numpy array, or None if failed
            - report: Comprehensive validation report
        """
        self._original_text = text
        
        # Stage 1: Parse and extract chunks
        success = self._stage_1_extract_chunks(text, tts_engine, voice_params)
        if not success:
            return False, None, self.validation_report
        
        # Stage 2: Validate completeness
        success = self._stage_2_validate_completeness(text)
        if not success:
            return False, None, self.validation_report
        
        # Stage 3: Generate audio
        success = self._stage_3_generate_audio(tts_engine, voice_params, sample_rate)
        if not success:
            return False, None, self.validation_report
        
        # Stage 4: Validate audio quality
        success = self._stage_4_validate_audio()
        if not success:
            return False, None, self.validation_report
        
        # Stage 5: Concatenate audio
        audio_data = self._stage_5_concatenate_audio()
        if audio_data is None:
            return False, None, self.validation_report
        
        return True, audio_data, self.validation_report
    
    def _stage_1_extract_chunks(
        self,
        text: str,
        tts_engine,
        voice_params: Dict[str, Any]
    ) -> bool:
        """
        Stage 1: Extract and store text chunks.
        
        Uses the TTS engine's existing chunking logic to get processed chunks.
        """
        self._log('info', "🔷 Stage 1: Extracting text chunks...")
        
        try:
            # Use the existing TTS engine to get chunks
            # This leverages the proven chunking logic
            from src.tts_storytelling.utils.pause_handler import PauseHandler
            
            pause_handler = PauseHandler(logger=self.logger)
            text_segments = pause_handler.parse_text_with_pauses(text)
            
            chunk_id = 0
            current_pos = 0
            
            for segment in text_segments:
                if segment['type'] == 'text':
                    content = segment['content']
                    
                    # Remove pause markers for clean content
                    content = re.sub(r'<pause:\d+(?:\.\d+)?(?:s|ms)>', '', content)
                    content = re.sub(r'\|{2,4}', '', content)
                    content = re.sub(r'\s+', ' ', content).strip()
                    
                    if not content:
                        continue
                    
                    chunk = TextChunk(
                        chunk_id=chunk_id,
                        content=content,
                        start_pos=current_pos,
                        end_pos=current_pos + len(content),
                        char_count=len(content),
                        word_count=len(content.split())
                    )
                    
                    self.text_chunks[chunk_id] = chunk
                    current_pos += len(content)
                    chunk_id += 1
            
            self.validation_report['stage_1'] = {
                'status': 'completed',
                'chunks_stored': len(self.text_chunks),
                'total_chars': sum(c.char_count for c in self.text_chunks.values()),
                'total_words': sum(c.word_count for c in self.text_chunks.values())
            }
            
            self._log('info', f"   ✅ {len(self.text_chunks)} chunks extracted")
            return True
            
        except Exception as e:
            self._log('error', f"   ❌ Stage 1 failed: {e}")
            self.validation_report['stage_1'] = {
                'status': 'failed',
                'error': str(e)
            }
            return False
    
    def _stage_2_validate_completeness(self, original_text: str) -> bool:
        """
        Stage 2: Validate chunks completeness.
        
        Requires 95%+ character and word completeness.
        """
        self._log('info', "🔷 Stage 2: Validating completeness...")
        
        # Reconstruct text from chunks
        reconstructed = ''.join(chunk.content for chunk in self.text_chunks.values())
        
        # Calculate metrics
        original_chars = len(original_text)
        reconstructed_chars = len(reconstructed)
        original_words = len(original_text.split())
        reconstructed_words = len(reconstructed.split())
        
        char_completeness = (
            (reconstructed_chars / original_chars * 100) 
            if original_chars > 0 else 0
        )
        word_completeness = (
            (reconstructed_words / original_words * 100) 
            if original_words > 0 else 0
        )
        
        # Validate each chunk
        validation_passed = True
        for chunk in self.text_chunks.values():
            if not chunk.validate_against_original(original_text):
                validation_passed = False
                self._log('warning', f"   ⚠️ Chunk {chunk.chunk_id} validation failed")
        
        # Check completeness thresholds
        if char_completeness < 95.0:
            self._log('error', f"   ❌ Character completeness below 95%: {char_completeness:.2f}%")
            validation_passed = False
        
        if word_completeness < 95.0:
            self._log('error', f"   ❌ Word completeness below 95%: {word_completeness:.2f}%")
            validation_passed = False
        
        self.validation_report['stage_2'] = {
            'status': 'passed' if validation_passed else 'failed',
            'char_completeness': char_completeness,
            'word_completeness': word_completeness,
            'chunks_validated': sum(1 for c in self.text_chunks.values() if c.validated),
            'chunks_failed': sum(1 for c in self.text_chunks.values() if not c.validated)
        }
        
        if validation_passed:
            self._log('info', f"   ✅ Completeness validated: {char_completeness:.1f}% chars, {word_completeness:.1f}% words")
        else:
            self._log('error', "   ❌ Completeness validation failed")
        
        return validation_passed
    
    def _stage_3_generate_audio(
        self,
        tts_engine,
        voice_params: Dict[str, Any],
        sample_rate: int
    ) -> bool:
        """
        Stage 3: Generate audio for validated chunks.
        
        Only generates audio for chunks that passed validation.
        """
        self._log('info', "🔷 Stage 3: Generating audio chunks...")
        
        generation_success = True
        
        for chunk_id, text_chunk in self.text_chunks.items():
            if not text_chunk.validated:
                self._log('warning', f"   ⚠️ Skipping unvalidated chunk {chunk_id}")
                continue
            
            try:
                # Generate audio using the TTS engine's internal method
                audio_data = tts_engine._generate_audio_internal(
                    text_chunk.content,
                    voice_params
                )
                
                if audio_data is None or len(audio_data) == 0:
                    self._log('error', f"   ❌ Chunk {chunk_id}: No audio generated")
                    generation_success = False
                    continue
                
                # Create audio chunk with metadata
                duration = len(audio_data) / sample_rate
                audio_chunk = AudioChunk(
                    chunk_id=chunk_id,
                    audio_data=audio_data,
                    text_chunk_ref=text_chunk,
                    duration=duration,
                    sample_rate=sample_rate,
                    amplitude_max=np.max(np.abs(audio_data)),
                    amplitude_mean=np.mean(np.abs(audio_data))
                )
                
                self.audio_chunks[chunk_id] = audio_chunk
                
            except Exception as e:
                self._log('error', f"   ❌ Chunk {chunk_id} generation failed: {e}")
                generation_success = False
        
        self.validation_report['stage_3'] = {
            'status': 'completed' if generation_success else 'failed',
            'audio_chunks_generated': len(self.audio_chunks),
            'total_duration': sum(a.duration for a in self.audio_chunks.values())
        }
        
        if generation_success:
            self._log('info', f"   ✅ {len(self.audio_chunks)} audio chunks generated")
        else:
            self._log('error', "   ❌ Audio generation failed for some chunks")
        
        return generation_success
    
    def _stage_4_validate_audio(self) -> bool:
        """
        Stage 4: Validate audio quality.
        
        Checks duration, amplitude, and speech rate for each chunk.
        """
        self._log('info', "🔷 Stage 4: Validating audio quality...")
        
        validation_passed = True
        
        for chunk_id, audio_chunk in self.audio_chunks.items():
            if not audio_chunk.validate_audio_quality():
                validation_passed = False
                self._log('warning', f"   ⚠️ Chunk {chunk_id} audio validation failed")
                for error in audio_chunk.validation_errors:
                    self._log('warning', f"      - {error}")
        
        self.validation_report['stage_4'] = {
            'status': 'passed' if validation_passed else 'failed',
            'chunks_validated': sum(1 for a in self.audio_chunks.values() if a.validated),
            'chunks_failed': sum(1 for a in self.audio_chunks.values() if not a.validated)
        }
        
        if validation_passed:
            self._log('info', f"   ✅ All {len(self.audio_chunks)} audio chunks validated")
        else:
            self._log('error', "   ❌ Audio validation failed for some chunks")
        
        return validation_passed
    
    def _stage_5_concatenate_audio(self) -> Optional[np.ndarray]:
        """
        Stage 5: Concatenate validated audio chunks.
        
        Returns:
            Concatenated audio numpy array, or None if failed
        """
        self._log('info', "🔷 Stage 5: Concatenating audio...")
        
        # Only concatenate validated chunks
        validated_chunks = [a for a in self.audio_chunks.values() if a.validated]
        
        if len(validated_chunks) == 0:
            self._log('error', "   ❌ No validated audio chunks to concatenate")
            self.validation_report['stage_5'] = {
                'status': 'failed',
                'error': 'No validated chunks'
            }
            return None
        
        try:
            # Concatenate audio data
            all_audio = [chunk.audio_data for chunk in validated_chunks]
            final_audio = np.concatenate(all_audio)
            final_duration = len(final_audio) / validated_chunks[0].sample_rate
            
            self.validation_report['stage_5'] = {
                'status': 'completed',
                'chunks_concatenated': len(validated_chunks),
                'final_duration': final_duration,
                'final_samples': len(final_audio)
            }
            
            self._log('info', f"   ✅ {len(validated_chunks)} chunks concatenated: {final_duration:.2f}s")
            return final_audio
            
        except Exception as e:
            self._log('error', f"   ❌ Concatenation failed: {e}")
            self.validation_report['stage_5'] = {
                'status': 'failed',
                'error': str(e)
            }
            return None
    
    def get_processed_chunks_text(self) -> List[str]:
        """
        Get list of processed text chunks for result metadata.
        
        Returns:
            List of chunk content strings
        """
        return [chunk.content for chunk in self.text_chunks.values()]

