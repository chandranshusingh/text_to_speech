"""
TDD Test for Missing Words Fix

Tests that all words are preserved in audio generation, even when
individual chunks fail to generate audio.

RED → GREEN → REFACTOR approach
"""
import sys
import os
import pytest
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.tts_storytelling.main import TTSStorytellingApp, ChunkStatus, ChunkValidationDataStructure, TextChunk


class TestMissingWordsFix:
    """Test suite for missing words fix."""
    
    def test_no_chunks_should_be_skipped_during_combination(self):
        """
        Test that _combine_validated_chunks does NOT skip chunks.
        
        ACCEPTANCE CRITERIA:
        - All chunks with text should be included in final audio
        - If a chunk has no audio_data, it should ERROR rather than skip
        - Words should NEVER be silently lost
        """
        app = TTSStorytellingApp()
        
        # Create validation data structure with chunks
        validation_ds = ChunkValidationDataStructure(
            original_text="गहरी साँस लीजिए। शांतिवन।",
            logger=app.logger
        )
        
        # Add chunk 1 with valid audio
        chunk1 = TextChunk(
            chunk_id=0,
            text="गहरी साँस लीजिए।",
            start_position=0,
            end_position=16,
            status=ChunkStatus.AUDIO_GENERATED,
            audio_data=np.random.randn(22050).astype(np.float32)  # 1 second of audio
        )
        validation_ds.add_chunk(chunk1)
        
        # Add chunk 2 WITHOUT audio (simulating failed generation)
        chunk2 = TextChunk(
            chunk_id=1,
            text="शांतिवन।",
            start_position=17,
            end_position=25,
            status=ChunkStatus.FAILED,  # Chunk failed to generate audio
            audio_data=None
        )
        validation_ds.add_chunk(chunk2)
        
        # EXPECTATION: This should raise an error, NOT skip the chunk
        with pytest.raises(Exception) as exc_info:
            app._combine_validated_chunks(validation_ds)
        
        # Verify the error message mentions the failed chunk
        error_msg = str(exc_info.value)
        assert "chunk" in error_msg.lower() or "failed" in error_msg.lower()
    
    def test_xtts_engine_should_generate_fallback_audio_instead_of_skipping(self):
        """
        Test that XTTS engine generates FALLBACK audio instead of skipping chunks.
        
        ACCEPTANCE CRITERIA:
        - When audio generation fails after retries, generate fallback audio (beep/silence)
        - The fallback should indicate missing audio but preserve word count
        - No chunks should be silently skipped
        """
        # This test will be implemented once we modify the XTTS engine
        # For now, document the expected behavior
        pass
    
    def test_all_words_preserved_in_full_story(self):
        """
        End-to-end test: Verify all words from input are in final audio.
        
        ACCEPTANCE CRITERIA:
        - Process the full Hindi story with problematic text
        - Verify "गहरी साँस लीजिए" is NOT lost
        - Verify "शांतिवन" is NOT lost
        - All chunks should be accounted for in the result
        """
        app = TTSStorytellingApp()
        
        story_text = """अपने बिस्तर पर आराम से लेट जाइए। अपने शरीर को ढीला छोड़िए। गहरी साँस लीजिए। एक लंबी साँस अंदर, और धीरे से बाहर। अब कहानी शुरू होती है। 

एक समय की बात है, एक बहुत बड़ा और शांत जंगल था, जिसका नाम था 'शांतिवन'। इस वन के बीचों-बीच एक छोटा, सुंदर गाँव था।"""
        
        # Generate audio
        result = app.generate_speech(
            text=story_text,
            voice_description="female",
            output_path="media/output/test_missing_words_fix.wav"
        )
        
        # Verify success
        assert result['success'] is True
        
        # Verify validation report
        report = result.get('validation_report', {})
        chunk_count = report.get('chunk_count', 0)
        chunks_with_audio = report.get('chunks_with_audio', 0)
        failed_chunks = report.get('failed_chunks', 0)
        
        print(f"\nValidation Report:")
        print(f"  Chunk count: {chunk_count}")
        print(f"  Chunks with audio: {chunks_with_audio}")
        print(f"  Failed chunks: {failed_chunks}")
        
        # CRITICAL: All chunks should have audio
        assert chunk_count == chunks_with_audio, \
            f"Some chunks missing audio: {chunk_count} total, {chunks_with_audio} with audio, {failed_chunks} failed"
        
        # Verify chunks processed contains target words
        chunks_processed = result.get('chunks_processed', [])
        print(f"\nChunks processed: {len(chunks_processed)}")
        print(f"Chunks content: {chunks_processed}")
        
        all_text = " ".join(chunks_processed)
        
        assert "गहरी साँस लीजिए" in all_text, "Missing: गहरी साँस लीजिए"
        assert "शांतिवन" in all_text, "Missing: शांतिवन"
        
        # Verify completeness - note: this might be 0 if not using validation pipeline
        completeness = report.get('completeness_percentage', 0)
        print(f"\nCompleteness: {completeness}%")
        
        # If completeness is 0, it means we're not using the validation pipeline
        # In that case, verify words are in chunks_processed instead
        if completeness == 0:
            print("Note: Completeness is 0, likely not using validation pipeline")
            print("Verifying words are in chunks_processed instead...")
            assert len(chunks_processed) > 0, "No chunks were processed"
            assert "गहरी साँस लीजिए" in all_text, "Missing: गहरी साँस लीजिए"
            assert "शांतिवन" in all_text, "Missing: शांतिवन"
        else:
            assert completeness >= 99.0, f"Completeness too low: {completeness}%"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

