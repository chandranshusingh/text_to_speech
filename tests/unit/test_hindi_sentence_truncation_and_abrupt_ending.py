"""
TEST: Hindi Sentence Truncation and Abrupt Ending Fix (TDD Approach)

This test module addresses the remaining issues after the initial glitch fix:
1. Some sentences still getting truncated in generated audio
2. Ending of speech is very abrupt and glitchy

TDD Flow:
1. RED: Write failing tests that reproduce the specific truncation and abrupt ending issues
2. GREEN: Fix the implementation to pass the tests  
3. REFACTOR: Improve the solution while keeping tests green

Issues to Address:
- Hindi sentences being cut off mid-word or mid-sentence
- Final chunk ending abruptly without proper fade-out
- XTTS engine internal truncation of sentences
"""

import os
import time
import tempfile
import pytest
import numpy as np
from src.tts_storytelling.main import TTSStorytellingApp


class TestHindiSentenceTruncationAndAbruptEndingFix:
    """
    TDD tests for fixing remaining Hindi audio issues:
    - Sentence truncation in chunks
    - Abrupt and glitchy endings
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    @pytest.fixture
    def temp_output_dir(self):
        """Fixture providing temporary directory for test outputs."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def hindi_text_with_truncation_prone_sentences(self):
        """
        Hindi text designed to trigger sentence truncation issues.
        
        Contains sentences that are likely to be cut off inappropriately.
        """
        return """पहला वाक्य यहाँ है और यह काफी लंबा है। दूसरा वाक्य भी लंबा है जिसमें कई शब्द हैं। तीसरा वाक्य अंत में आता है और इसे पूरा सुनाई देना चाहिए।"""
    
    def test_RED_sentence_truncation_in_chunks(
        self, tts_app, temp_output_dir, hindi_text_with_truncation_prone_sentences
    ):
        """
        RED PHASE TEST: Reproduce sentence truncation within chunks.
        
        This test should FAIL initially, showing that sentences are being
        cut off mid-way through chunks, not just at boundaries.
        
        Expected to FAIL: Sentences truncated within chunks
        """
        # Arrange
        output_path = os.path.join(temp_output_dir, "sentence_truncation_test.wav")
        
        # Act - Generate speech with text prone to truncation
        result = tts_app.generate_speech(
            text=hindi_text_with_truncation_prone_sentences,
            output_path=output_path,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        # Assert - Basic success
        assert result['success'] is True, f"Generation failed: {result.get('error')}"
        assert os.path.exists(output_path), "Audio file was not created"
        
        # SENTENCE COMPLETENESS TEST: Check that each sentence is complete in chunks
        chunks_processed = result.get('chunks_processed', [])
        original_sentences = [
            "पहला वाक्य यहाँ है और यह काफी लंबा है।",
            "दूसरा वाक्य भी लंबा है जिसमें कई शब्द हैं।", 
            "तीसरा वाक्य अंत में आता है और इसे पूरा सुनाई देना चाहिए।"
        ]
        
        # Check that all original sentences are preserved in chunks
        all_chunk_text = " ".join(chunks_processed)
        
        for i, sentence in enumerate(original_sentences):
            # THIS ASSERTION SHOULD FAIL initially - indicating sentence truncation
            assert sentence in all_chunk_text, (
                f"Sentence {i+1} '{sentence}' is missing or truncated in processed chunks. "
                f"This indicates that Hindi sentence processing is cutting sentences inappropriately. "
                f"Processed chunks: {chunks_processed}"
            )
        
        print(f"✓ All {len(original_sentences)} sentences preserved in {len(chunks_processed)} chunks")
    
    def test_RED_abrupt_ending_detection(
        self, tts_app, temp_output_dir, hindi_text_with_truncation_prone_sentences
    ):
        """
        RED PHASE TEST: Detect abrupt and glitchy ending of speech.
        
        This test should FAIL initially, showing that the final audio
        chunk ends abruptly without proper fade-out.
        
        Expected to FAIL: Final audio chunk has abrupt ending
        """
        # Arrange
        output_path = os.path.join(temp_output_dir, "abrupt_ending_test.wav") 
        
        # Act
        result = tts_app.generate_speech(
            text=hindi_text_with_truncation_prone_sentences,
            output_path=output_path,
            voice_description="hindi female storyteller",
            use_cache=False
        )
        
        # Assert - Basic success
        assert result['success'] is True
        
        # ABRUPT ENDING DETECTION: Check audio data for smooth ending
        audio_data = result.get('audio_data')
        assert audio_data is not None, "No audio data returned"
        
        # Convert to numpy array for analysis
        if hasattr(audio_data, 'numpy'):
            audio_array = audio_data.numpy()
        elif isinstance(audio_data, bytes):
            # Skip analysis for byte data in this test
            audio_array = None
        else:
            audio_array = np.asarray(audio_data)
        
        if audio_array is not None and len(audio_array) > 1000:
            # Check the last 500 samples for proper fade-out
            ending_samples = audio_array[-500:]
            
            # A proper fade-out should show decreasing amplitude toward the end
            first_half_rms = np.sqrt(np.mean(ending_samples[:250] ** 2))
            second_half_rms = np.sqrt(np.mean(ending_samples[250:] ** 2))
            
            # THIS ASSERTION SHOULD FAIL initially - indicating abrupt ending
            assert second_half_rms < first_half_rms * 0.8, (
                f"Audio ending is abrupt: final RMS {second_half_rms:.4f} should be "
                f"significantly less than initial RMS {first_half_rms:.4f} (ratio: {second_half_rms/first_half_rms:.2f}). "
                f"This indicates the final chunk is not properly faded out, creating glitchy abrupt ending."
            )
            
            # Check that the very last samples approach silence
            final_samples_rms = np.sqrt(np.mean(audio_array[-50:] ** 2))
            
            # THIS ASSERTION SHOULD FAIL initially - indicating no fade to silence
            assert final_samples_rms < 0.01, (
                f"Audio does not fade to silence: final 50 samples RMS {final_samples_rms:.4f} "
                f"should be near zero. This creates an abrupt cutoff instead of natural ending."
            )
        
        print("✓ Audio ending analysis completed")
    
    def test_RED_hindi_word_boundary_preservation(
        self, tts_app
    ):
        """
        RED PHASE TEST: Ensure Hindi words are not cut at diacritic boundaries.
        
        This test should FAIL initially, showing that Hindi compound characters
        and diacritics are being separated inappropriately.
        
        Expected to FAIL: Hindi diacritics separated from base characters
        """
        # Text with complex Hindi words that have diacritics
        complex_hindi_text = "कृष्णा ने गीता में अर्जुन को उपदेश दिया। वैदिक परंपरा में यह महत्वपूर्ण है।"
        
        # Act
        result = tts_app.generate_speech(
            text=complex_hindi_text,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        # Assert - Basic success
        assert result['success'] is True
        
        chunks_processed = result.get('chunks_processed', [])
        
        # DIACRITIC PRESERVATION TEST: Check for dangling diacritics
        problematic_endings = ['्', 'ि', 'ी', 'ु', 'ू', 'े', 'ै', 'ो', 'ौ', 'ं', 'ः']
        
        for i, chunk in enumerate(chunks_processed):
            # Check that no chunk ends with a dangling diacritic
            if chunk.endswith(tuple(problematic_endings)):
                # THIS ASSERTION SHOULD FAIL initially - indicating diacritic separation
                assert False, (
                    f"Chunk {i+1} ends with dangling diacritic '{chunk[-1]}': '{chunk}' "
                    f"This indicates Hindi word boundaries are not properly preserved, "
                    f"causing incomplete words and poor pronunciation."
                )
        
        # Check for specific complex words preservation
        complex_words = ["कृष्णा", "अर्जुन", "उपदेश", "वैदिक", "परंपरा", "महत्वपूर्ण"]
        all_chunks_text = " ".join(chunks_processed)
        
        for word in complex_words:
            # THIS ASSERTION SHOULD FAIL initially - indicating word fragmentation
            assert word in all_chunks_text, (
                f"Complex Hindi word '{word}' is missing or fragmented in chunks. "
                f"This indicates improper handling of compound Hindi characters. "
                f"Chunks: {chunks_processed}"
            )
        
        print(f"✓ All {len(complex_words)} complex Hindi words preserved")


class TestHindiAudioQualityAnalysis:
    """
    Analysis tests to understand the current audio processing behavior
    after our initial fix.
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_analyze_current_fade_implementation(self, tts_app):
        """
        Analysis test to understand how fade-in/fade-out is currently working.
        
        This test PASSES and provides insight into the fade processing.
        """
        test_text = "यह पहला वाक्य है। यह दूसरा वाक्य है।"
        
        result = tts_app.generate_speech(
            text=test_text,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        chunks_processed = result.get('chunks_processed', [])
        print(f"\nFade analysis for {len(chunks_processed)} chunks:")
        
        # This should show our smooth concatenation in action
        for i, chunk in enumerate(chunks_processed):
            print(f"  Chunk {i+1}: '{chunk}' (length: {len(chunk)})")
        
        # Check what the logs show about our smooth concatenation
        print("Check the logs for 'SMOOTH CONCATENATION' messages")
        
        assert True, "Fade analysis complete"
    
    def test_analyze_sentence_splitting_behavior(self, tts_app):
        """
        Analysis test to understand current sentence splitting for Hindi.
        
        This test PASSES and shows how sentences are being processed.
        """
        test_text = "पहला वाक्य। दूसरा वाक्य जो लंबा है। तीसरा छोटा वाक्य।"
        
        # Test sentence splitting directly
        sentences = tts_app._split_sentences_by_language(test_text)
        print(f"\nDirect sentence splitting results:")
        for i, sentence in enumerate(sentences):
            print(f"  Sentence {i+1}: '{sentence}'")
        
        # Test chunking
        chunks = tts_app._chunk_long_text(test_text, max_chunk_size=50)
        print(f"\nChunking results (max 50 chars):")
        for i, chunk in enumerate(chunks):
            print(f"  Chunk {i+1}: '{chunk}' (length: {len(chunk)})")
        
        assert True, "Sentence splitting analysis complete"
