"""
Hindi Sentence Truncation Fix Tests

This module implements TDD tests to reproduce and fix the specific Hindi sentence
truncation issue reported where certain sentences are missing from generated audio.

Issue: Sentence "कालू निराश होकर अपनी जगह लौट आया।" is missing from audio generation
of the provided Hindi story text.

Following TDD approach:
1. RED: Write failing test that reproduces the truncation issue
2. GREEN: Fix the minimal code to ensure all sentences are included
3. REFACTOR: Optimize text processing while ensuring no truncation

References:
- User-reported truncation issue
- Hindi text processing in src/tts_storytelling/main.py and core/tts_engine.py
"""

import pytest
import os
import tempfile
import time
from typing import List

# Import the main TTS application and core components
from src.tts_storytelling.main import TTSStorytellingApp


class TestHindiSentenceTruncationFix:
    """
    Test suite to reproduce and fix Hindi sentence truncation issues.
    
    This follows TDD RED-GREEN-REFACTOR cycle to ensure all Hindi sentences
    are properly included in generated audio.
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    @pytest.fixture
    def temp_output_dir(self):
        """Fixture to provide temporary output directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def problematic_hindi_text(self):
        """Fixture providing the exact Hindi text that shows truncation issue."""
        return """ यह एक हिंदी कहानी है।

एक घने जंगल में, एक बूढ़ा कौआ रहता था जिसका नाम कालू था। कालू बहुत अकेला था और उसका कोई दोस्त नहीं था। एक दिन, उसने एक गिलहरी को एक बड़े पेड़ पर बैठे देखा। गिलहरी का नाम चिंटू था। चिंटू बहुत चंचल और खुशमिजाज था।

कालू ने चिंटू से दोस्ती करने की कोशिश की, लेकिन चिंटू डर गया और भाग गया। कालू निराश होकर अपनी जगह लौट आया। अगले दिन, चिंटू को एक शिकारी ने पकड़ लिया। चिंटू चिल्लाने लगा, "कोई मेरी मदद करो!"

कालू ने चिंटू की आवाज सुनी और तुरंत उसकी मदद के लिए उड़ गया। उसने शिकारी पर हमला किया और उसे परेशान करने लगा। शिकारी डर गया और चिंटू को छोड़कर भाग गया। चिंटू ने कालू को धन्यवाद दिया और तब से वे सबसे अच्छे दोस्त बन गए।

इस कहानी से हमें यह सीख मिलती है कि हमें कभी भी किसी को अकेला नहीं छोड़ना चाहिए और हमेशा दूसरों की मदद करनी चाहिए।"""
    
    @pytest.fixture 
    def missing_sentence(self):
        """The specific sentence that should be present but is missing from audio."""
        return "कालू निराश होकर अपनी जगह लौट आया।"
    
    def test_RED_hindi_sentence_truncation_issue_reproduction(
        self, tts_app, temp_output_dir, problematic_hindi_text, missing_sentence
    ):
        """
        RED PHASE TEST: Reproduce the exact Hindi sentence truncation issue.
        
        This test should FAIL initially, demonstrating that the specific sentence
        "कालू निराश होकर अपनी जगह लौट आया।" is missing from the generated audio.
        
        Expected to FAIL: Sentence truncation in Hindi text processing
        """
        # Arrange
        output_path = os.path.join(temp_output_dir, "hindi_truncation_test.wav")
        
        # Act - Generate speech from the problematic text
        start_time = time.time()
        result = tts_app.generate_speech(
            text=problematic_hindi_text,
            output_path=output_path,
            use_cache=False,  # Ensure fresh processing
            voice_description="hindi storyteller"
        )
        generation_time = time.time() - start_time
        
        # Assert - Basic generation should succeed
        assert result['success'] is True, f"Speech generation failed: {result.get('error', 'Unknown error')}"
        
        # Assert - Audio file should be created
        assert os.path.exists(output_path), "Audio file was not created"
        
        # CRITICAL TEST: Verify sentence chunking includes all sentences
        chunks_used = result.get('chunks_processed', [])
        
        # Log chunks for debugging
        print("Generated chunks:")
        for i, chunk in enumerate(chunks_used):
            print(f"Chunk {i+1}: {chunk}")
        
        # CRITICAL ASSERTION: The missing sentence should be present in at least one chunk
        sentence_found_in_chunks = any(missing_sentence.strip() in chunk for chunk in chunks_used)
        
        assert sentence_found_in_chunks, (
            f"TRUNCATION ISSUE REPRODUCED: Sentence '{missing_sentence}' is missing from generated chunks. "
            f"Generated {len(chunks_used)} chunks but the specific sentence is not found in any chunk. "
            f"This demonstrates the reported truncation bug."
        )
        
        # Log performance for analysis
        print(f"Generation time: {generation_time:.2f}s")
        print(f"Total chunks processed: {len(chunks_used)}")
    
    def test_RED_verify_sentence_splitting_logic_captures_all_sentences(
        self, tts_app, problematic_hindi_text, missing_sentence
    ):
        """
        RED PHASE TEST: Verify that sentence splitting logic captures all sentences.
        
        This tests the internal sentence splitting to ensure no sentences are lost
        during the text chunking process.
        
        Expected to FAIL: Sentence splitting may be dropping certain sentences
        """
        # Act - Test the sentence splitting function directly
        sentences = tts_app._split_sentences_by_language(problematic_hindi_text)
        
        # Log sentences for debugging
        print("Split sentences:")
        for i, sentence in enumerate(sentences):
            print(f"Sentence {i+1}: '{sentence}'")
        
        # CRITICAL ASSERTION: The missing sentence should be in the split sentences
        sentence_found_in_split = any(missing_sentence.strip() in sentence for sentence in sentences)
        
        assert sentence_found_in_split, (
            f"SENTENCE SPLITTING ISSUE: Sentence '{missing_sentence}' is not found in split sentences. "
            f"Split into {len(sentences)} sentences but the specific sentence is missing. "
            f"This indicates an issue in the sentence splitting logic."
        )
        
        # Additional verification: ensure no empty sentences
        empty_sentences = [s for s in sentences if not s.strip()]
        assert len(empty_sentences) == 0, f"Found {len(empty_sentences)} empty sentences in split result"
        
        # Verify proper Hindi sentence termination handling
        hindi_terminated_sentences = [s for s in sentences if '।' in s]
        print(f"Found {len(hindi_terminated_sentences)} Hindi-terminated sentences")
    
    def test_RED_verify_chunking_logic_preserves_all_sentences(
        self, tts_app, problematic_hindi_text, missing_sentence
    ):
        """
        RED PHASE TEST: Verify that text chunking logic preserves all sentences.
        
        This tests the internal chunking function to ensure no sentences are lost
        during the text chunking process for TTS generation.
        
        Expected to FAIL: Chunking may be dropping certain sentences
        """
        # Act - Test the chunking function directly
        chunks = tts_app._chunk_long_text(problematic_hindi_text, max_chunk_size=250)
        
        # Log chunks for debugging
        print("Generated chunks:")
        for i, chunk in enumerate(chunks):
            print(f"Chunk {i+1} ({len(chunk)} chars): '{chunk}'")
        
        # CRITICAL ASSERTION: The missing sentence should be in at least one chunk
        sentence_found_in_chunks = any(missing_sentence.strip() in chunk for chunk in chunks)
        
        assert sentence_found_in_chunks, (
            f"CHUNKING ISSUE: Sentence '{missing_sentence}' is not found in any chunk. "
            f"Generated {len(chunks)} chunks but the specific sentence is missing. "
            f"This indicates an issue in the text chunking logic."
        )
        
        # Verify all chunks are non-empty
        empty_chunks = [c for c in chunks if not c.strip()]
        assert len(empty_chunks) == 0, f"Found {len(empty_chunks)} empty chunks"
        
        # Verify chunks have reasonable sizes
        oversized_chunks = [c for c in chunks if len(c) > 300]  # Allow some margin
        assert len(oversized_chunks) == 0, (
            f"Found {len(oversized_chunks)} oversized chunks that may cause processing issues"
        )
        
        # Reconstruct text from chunks to verify completeness
        reconstructed_text = " ".join(chunks)
        assert missing_sentence.strip() in reconstructed_text, (
            "Sentence missing from reconstructed text - chunking is losing content"
        )
    
    def test_RED_comprehensive_sentence_preservation_validation(
        self, tts_app, problematic_hindi_text, missing_sentence
    ):
        """
        RED PHASE TEST: Comprehensive validation that all important sentences are preserved.
        
        This test validates that the complete text processing pipeline preserves
        all sentences from input to final audio generation.
        
        Expected to FAIL: Comprehensive validation will reveal truncation points
        """
        # Arrange - Extract all Hindi sentences from the input text
        all_hindi_sentences = []
        for sentence in problematic_hindi_text.split('।'):
            sentence = sentence.strip()
            if sentence and not sentence.isspace():
                all_hindi_sentences.append(sentence + '।' if not sentence.endswith('।') else sentence)
        
        # Remove the last empty element if it exists
        if all_hindi_sentences and not all_hindi_sentences[-1].strip():
            all_hindi_sentences.pop()
        
        print(f"Found {len(all_hindi_sentences)} Hindi sentences to validate:")
        for i, sentence in enumerate(all_hindi_sentences):
            print(f"  {i+1}. '{sentence}'")
        
        # Act - Process the text through the complete pipeline
        result = tts_app.generate_speech(
            text=problematic_hindi_text,
            use_cache=False,
            voice_description="hindi storyteller"
        )
        
        # Assert - Basic success
        assert result['success'] is True, f"Speech generation failed: {result.get('error')}"
        
        # Get the chunks that were actually processed
        chunks_processed = result.get('chunks_processed', [])
        combined_processed_text = " ".join(chunks_processed)
        
        # CRITICAL VALIDATION: Verify each Hindi sentence is preserved
        missing_sentences = []
        for sentence in all_hindi_sentences:
            sentence_clean = sentence.strip()
            if sentence_clean and not any(sentence_clean in chunk for chunk in chunks_processed):
                missing_sentences.append(sentence_clean)
        
        # This assertion should FAIL initially, revealing the truncation
        assert len(missing_sentences) == 0, (
            f"COMPREHENSIVE TRUNCATION DETECTED: {len(missing_sentences)} sentences missing from processed chunks:\n"
            + "\n".join(f"  - '{sentence}'" for sentence in missing_sentences) +
            f"\n\nProcessed {len(chunks_processed)} chunks, but {len(missing_sentences)} sentences were lost."
        )
        
        # Specific check for the reported missing sentence
        assert missing_sentence.strip() in combined_processed_text, (
            f"SPECIFIC ISSUE CONFIRMED: Reported missing sentence '{missing_sentence}' "
            f"is not found in the processed chunks."
        )


class TestHindiSentencePreservationAnalysis:
    """
    Analysis tests to understand the current Hindi text processing behavior.
    
    These tests help identify exactly where and why sentences are being lost
    during the text-to-speech processing pipeline.
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_analyze_current_hindi_sentence_splitting(self, tts_app):
        """
        Analysis test to understand current Hindi sentence splitting behavior.
        
        This test should PASS and help us understand how the current implementation
        handles Hindi sentence terminators.
        """
        # Test sentences with different patterns
        test_cases = [
            "यह एक वाक्य है।",  # Simple sentence
            "पहला वाक्य। दूसरा वाक्य।",  # Two sentences
            "प्रश्न क्या है? उत्तर यह है।",  # Question and statement
            "कालू निराश होकर अपनी जगह लौट आया।",  # The specific problematic sentence
        ]
        
        for test_text in test_cases:
            print(f"\nAnalyzing: '{test_text}'")
            
            # Test sentence splitting
            sentences = tts_app._split_sentences_by_language(test_text)
            print(f"  Split into {len(sentences)} sentences:")
            for i, sentence in enumerate(sentences):
                print(f"    {i+1}. '{sentence}'")
            
            # Test chunking  
            chunks = tts_app._chunk_long_text(test_text)
            print(f"  Chunked into {len(chunks)} chunks:")
            for i, chunk in enumerate(chunks):
                print(f"    {i+1}. '{chunk}'")
        
        # This test should pass to show current behavior
        assert True, "Analysis complete"
    
    def test_analyze_problematic_sentence_context(self, tts_app):
        """
        Analysis test to understand the context around the problematic sentence.
        
        This examines the specific sentence that's being truncated and its surrounding context.
        """
        # The problematic sentence and its context
        problematic_context = """कालू ने चिंटू से दोस्ती करने की कोशिश की, लेकिन चिंटू डर गया और भाग गया। कालू निराश होकर अपनी जगह लौट आया। अगले दिन, चिंटू को एक शिकारी ने पकड़ लिया।"""
        
        print(f"Analyzing problematic context: '{problematic_context}'")
        
        # Test sentence splitting
        sentences = tts_app._split_sentences_by_language(problematic_context)
        print(f"Split into {len(sentences)} sentences:")
        for i, sentence in enumerate(sentences):
            print(f"  {i+1}. '{sentence}'")
            
        # Test chunking
        chunks = tts_app._chunk_long_text(problematic_context)
        print(f"Chunked into {len(chunks)} chunks:")
        for i, chunk in enumerate(chunks):
            print(f"  {i+1}. '{chunk}'")
        
        # Verify the problematic sentence is handled
        missing_sentence = "कालू निराश होकर अपनी जगह लौट आया।"
        sentence_in_split = any(missing_sentence.strip() in sentence for sentence in sentences)
        sentence_in_chunks = any(missing_sentence.strip() in chunk for chunk in chunks)
        
        print(f"Problematic sentence found in split sentences: {sentence_in_split}")
        print(f"Problematic sentence found in chunks: {sentence_in_chunks}")
        
        # This should help us understand where the issue occurs
        assert True, "Analysis complete"


if __name__ == "__main__":
    # Run tests with verbose output to see detailed results
    pytest.main([__file__, "-v", "-s"])
