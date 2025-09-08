"""
Test for Hindi sentence truncation with longer texts that require multiple chunks.

This will help identify if sentence truncation occurs when text is split into multiple chunks.
"""

import os
import tempfile
import pytest
from src.tts_storytelling.main import TTSStorytellingApp


class TestLongerHindiTextTruncation:
    """Test Hindi sentence truncation with longer texts."""
    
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
    def long_hindi_text_with_multiple_chunks(self):
        """Hindi text that will definitely require multiple chunks and may show truncation."""
        return """यह एक बहुत लंबी हिंदी कहानी है जो कई चंक्स में बंटेगी। पहला वाक्य यहाँ है और यह काफी लंबा है जिसमें कई शब्द हैं। दूसरा वाक्य भी बहुत लंबा है और इसमें जटिल शब्द हैं जैसे कि राजा-महाराजा, रानी-महारानी। तीसरा वाक्य में हम बात करेंगे उन चीजों की जो बहुत महत्वपूर्ण हैं हमारे जीवन में। चौथा वाक्य यह है कि हमें हमेशा अपने आप पर गर्व करना चाहिए। पांचवां वाक्य कहता है कि शिक्षा सबसे महत्वपूर्ण चीज है। छठा वाक्य यह बताता है कि परिवार का साथ सबसे जरूरी है। सातवां वाक्य यह है कि दोस्ती सबसे मधुर रिश्ता है। आठवां वाक्य कहता है कि मेहनत का फल मीठा होता है। नवां वाक्य यह बताता है कि समय बहुत कीमती है। दसवां और अंतिम वाक्य यह है कि हमें हमेशा आशावादी रहना चाहिए।"""
    
    def test_long_text_sentence_preservation(
        self, tts_app, temp_output_dir, long_hindi_text_with_multiple_chunks
    ):
        """
        Test that longer Hindi text preserves all sentences even when split into multiple chunks.
        
        This should reveal if sentence truncation occurs in multi-chunk scenarios.
        """
        # Arrange
        output_path = os.path.join(temp_output_dir, "long_text_test.wav")
        
        # Act
        result = tts_app.generate_speech(
            text=long_hindi_text_with_multiple_chunks,
            output_path=output_path,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        # Assert - Basic success
        assert result['success'] is True, f"Generation failed: {result.get('error')}"
        assert os.path.exists(output_path), "Audio file was not created"
        
        # Check chunking occurred
        chunks_processed = result.get('chunks_processed', [])
        print(f"\nProcessed {len(chunks_processed)} chunks:")
        for i, chunk in enumerate(chunks_processed):
            print(f"  Chunk {i+1}: {chunk[:100]}..." if len(chunk) > 100 else f"  Chunk {i+1}: {chunk}")
        
        # Verify multiple chunks were created (this long text should require chunking)
        assert len(chunks_processed) > 1, f"Expected multiple chunks for long text, got {len(chunks_processed)}"
        
        # Key sentences to check for preservation
        key_sentences = [
            "पहला वाक्य यहाँ है और यह काफी लंबा है जिसमें कई शब्द हैं।",
            "तीसरा वाक्य में हम बात करेंगे उन चीजों की जो बहुत महत्वपूर्ण हैं हमारे जीवन में।",
            "पांचवां वाक्य कहता है कि शिक्षा सबसे महत्वपूर्ण चीज है।",
            "दसवां और अंतिम वाक्य यह है कि हमें हमेशा आशावादी रहना चाहिए।"
        ]
        
        # Combine all chunks to check sentence preservation
        all_chunks_text = " ".join(chunks_processed)
        
        missing_sentences = []
        for sentence in key_sentences:
            if sentence not in all_chunks_text:
                missing_sentences.append(sentence)
        
        # Report any missing sentences
        if missing_sentences:
            print(f"\nMISSING SENTENCES ({len(missing_sentences)}):")
            for sentence in missing_sentences:
                print(f"  - {sentence}")
            
            # This assertion might fail if sentences are being truncated
            assert len(missing_sentences) == 0, (
                f"Found {len(missing_sentences)} missing/truncated sentences in processed chunks. "
                f"This indicates sentence truncation is occurring during multi-chunk processing."
            )
        
        print(f"✓ All key sentences preserved across {len(chunks_processed)} chunks")
        
        return result
    
    def test_chunk_boundary_sentence_integrity(self, tts_app, long_hindi_text_with_multiple_chunks):
        """
        Test that sentences are not cut off at chunk boundaries.
        """
        # Act
        result = tts_app.generate_speech(
            text=long_hindi_text_with_multiple_chunks,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        # Assert
        assert result['success'] is True
        chunks_processed = result.get('chunks_processed', [])
        
        # Check each chunk for proper sentence boundaries
        problematic_chunks = []
        
        for i, chunk in enumerate(chunks_processed):
            chunk_text = chunk.strip()
            
            # Check that chunk doesn't start mid-word (except first chunk)
            if i > 0 and chunk_text and not chunk_text[0].isupper() and chunk_text[0] not in '।।':
                # Starting with lowercase might indicate mid-sentence start
                if not any(chunk_text.startswith(word) for word in ['और', 'या', 'तो', 'की', 'का', 'के']):
                    problematic_chunks.append(f"Chunk {i+1} starts mid-sentence: '{chunk_text[:50]}...'")
            
            # Check that chunk doesn't end mid-word  
            if chunk_text and chunk_text[-1] in ['्', 'ि', 'ी', 'ु', 'ू', 'े', 'ै', 'ो', 'ौ']:
                problematic_chunks.append(f"Chunk {i+1} ends with incomplete word: '...{chunk_text[-20:]}'")
        
        if problematic_chunks:
            print(f"\nPROBLEMATIC CHUNK BOUNDARIES ({len(problematic_chunks)}):")
            for problem in problematic_chunks:
                print(f"  - {problem}")
            
            # This might fail if chunk boundaries are cutting sentences inappropriately
            assert len(problematic_chunks) == 0, (
                f"Found {len(problematic_chunks)} problematic chunk boundaries. "
                f"This indicates sentences are being cut inappropriately at chunk boundaries."
            )
        
        print(f"✓ All {len(chunks_processed)} chunk boundaries are clean")
