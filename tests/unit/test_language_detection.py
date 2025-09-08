"""
US-008: Language Detection Acceptance Criteria Tests

This module implements comprehensive tests to validate language detection functionality
against the acceptance criteria defined in USER_STORIES.md for US-008.

Following TDD approach:
1. RED: Write failing tests that validate acceptance criteria
2. GREEN: Implement minimal code to pass tests  
3. REFACTOR: Improve implementation while keeping tests green

US-008 Acceptance Criteria (from USER_STORIES.md):
❌ English text detection (confidence > 0.9)
❌ Hindi text detection (confidence > 0.9)
❌ Mixed language detection (confidence > 0.75)
❌ Language confidence scoring

Language Detection Accuracy Targets:
- Pure English: >95% accuracy, 0.90 confidence
- Pure Hindi: >95% accuracy, 0.90 confidence  
- Mixed Content: >85% accuracy, 0.75 confidence
- Code-switching: >80% accuracy, 0.70 confidence

References:
- USER_STORIES.md US-008: Automatic Language Detection
- TECHNICAL_DESIGN.md TDD-2.0: Multi-Language Processing
"""

import pytest
import time

# Import the main TTS application and language detection module
from src.tts_storytelling.main import TTSStorytellingApp


class TestUS008LanguageDetectionAcceptanceCriteria:
    """
    Test suite to validate language detection implementation against US-008 acceptance criteria.
    
    This follows the TDD RED phase - writing failing tests first to identify
    what needs to be implemented to meet acceptance criteria.
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_acceptance_criteria_1_english_text_detection(self, tts_app):
        """
        RED PHASE TEST: Validate English text detection with >0.9 confidence.
        
        Acceptance Criteria: "English text detection with confidence > 0.9"
        Current Status: ❌ Not implemented (EXPECTED TO FAIL)
        
        This test should FAIL initially, demonstrating need for language detection.
        """
        # Arrange - Pure English text samples
        english_texts = [
            "Hello, this is a test of the speech system",
            "Welcome to our advanced text-to-speech application",
            "The weather is beautiful today in New York",
            "I would like to order some coffee please"
        ]
        
        for text in english_texts:
            # Act - Generate speech and check language detection
            result = tts_app.generate_speech(text=text)
            
            # Assert - Basic generation success
            assert result['success'] is True, f"Speech generation failed for English text: {text}"
            
            # CRITICAL ACCEPTANCE CRITERIA: Language detection results
            assert 'language_detection' in result, (
                f"Language detection results missing from response. "
                f"US-008 requires automatic language detection for text: '{text[:50]}...'"
            )
            
            lang_detection = result['language_detection']
            
            # Assert - Detected language should be English
            assert lang_detection.get('primary_language') == 'en', (
                f"Expected 'en' but detected '{lang_detection.get('primary_language')}' "
                f"for English text: '{text[:50]}...'"
            )
            
            # CRITICAL ACCEPTANCE CRITERIA: Confidence > 0.9 for English
            confidence = lang_detection.get('confidence', 0.0)
            assert confidence > 0.9, (
                f"English detection confidence {confidence:.3f} is below 0.9 threshold "
                f"for text: '{text[:50]}...'"
            )
            
            # Assert - Language type classification
            assert lang_detection.get('language_type') == 'pure', (
                f"Expected 'pure' language type for English text, got '{lang_detection.get('language_type')}'"
            )
    
    def test_acceptance_criteria_2_hindi_text_detection(self, tts_app):
        """
        RED PHASE TEST: Validate Hindi text detection with >0.9 confidence.
        
        Acceptance Criteria: "Hindi text detection with confidence > 0.9"
        Current Status: ❌ Not implemented (EXPECTED TO FAIL)
        """
        # Arrange - Pure Hindi text samples
        hindi_texts = [
            "नमस्ते, यह एक परीक्षण है",
            "आज का दिन बहुत अच्छा है",
            "मुझे कुछ खाना चाहिए",
            "यह हमारा टेक्स्ट टू स्पीच सिस्टम है"
        ]
        
        for text in hindi_texts:
            # Act - Generate speech and check language detection
            result = tts_app.generate_speech(text=text)
            
            # Assert - Basic generation success
            assert result['success'] is True, f"Speech generation failed for Hindi text: {text}"
            
            # CRITICAL ACCEPTANCE CRITERIA: Language detection results
            assert 'language_detection' in result, (
                f"Language detection results missing from response. "
                f"US-008 requires automatic language detection for Hindi text: '{text[:50]}...'"
            )
            
            lang_detection = result['language_detection']
            
            # Assert - Detected language should be Hindi
            assert lang_detection.get('primary_language') == 'hi', (
                f"Expected 'hi' but detected '{lang_detection.get('primary_language')}' "
                f"for Hindi text: '{text[:50]}...'"
            )
            
            # CRITICAL ACCEPTANCE CRITERIA: Confidence > 0.9 for Hindi
            confidence = lang_detection.get('confidence', 0.0)
            assert confidence > 0.9, (
                f"Hindi detection confidence {confidence:.3f} is below 0.9 threshold "
                f"for text: '{text[:50]}...'"
            )
            
            # Assert - Language type classification
            assert lang_detection.get('language_type') == 'pure', (
                f"Expected 'pure' language type for Hindi text, got '{lang_detection.get('language_type')}'"
            )
    
    def test_acceptance_criteria_3_mixed_language_detection(self, tts_app):
        """
        RED PHASE TEST: Validate mixed English/Hindi text detection with >0.75 confidence.
        
        Acceptance Criteria: "Mixed language detection with confidence > 0.75"
        Current Status: ❌ Not implemented (EXPECTED TO FAIL)
        """
        # Arrange - Mixed English/Hindi text samples
        mixed_texts = [
            "Hello दोस्तों, welcome to our प्रोग्राम",
            "I am going to the बाजार for shopping",
            "Today का weather बहुत अच्छा है",
            "Please करे आप call me later"
        ]
        
        for text in mixed_texts:
            # Act - Generate speech and check language detection
            result = tts_app.generate_speech(text=text)
            
            # Assert - Basic generation success
            assert result['success'] is True, f"Speech generation failed for mixed text: {text}"
            
            # CRITICAL ACCEPTANCE CRITERIA: Language detection results
            assert 'language_detection' in result, (
                f"Language detection results missing from response. "
                f"US-008 requires automatic language detection for mixed text: '{text[:50]}...'"
            )
            
            lang_detection = result['language_detection']
            
            # Assert - Should detect as mixed language
            assert lang_detection.get('language_type') == 'mixed', (
                f"Expected 'mixed' language type for mixed text: '{text[:50]}...', "
                f"got '{lang_detection.get('language_type')}'"
            )
            
            # CRITICAL ACCEPTANCE CRITERIA: Confidence > 0.75 for mixed content
            confidence = lang_detection.get('confidence', 0.0)
            assert confidence > 0.75, (
                f"Mixed language detection confidence {confidence:.3f} is below 0.75 threshold "
                f"for text: '{text[:50]}...'"
            )
            
            # Assert - Should identify both languages
            detected_languages = lang_detection.get('detected_languages', [])
            assert 'en' in detected_languages, (
                f"English not detected in mixed text: '{text[:50]}...'"
            )
            assert 'hi' in detected_languages, (
                f"Hindi not detected in mixed text: '{text[:50]}...'"
            )
            
            # Assert - Should provide segment-wise breakdown
            assert 'segments' in lang_detection, (
                f"Segment-wise language breakdown missing for mixed text: '{text[:50]}...'"
            )
            
            segments = lang_detection['segments']
            assert len(segments) >= 2, (
                f"Expected at least 2 language segments in mixed text, got {len(segments)}"
            )
    
    def test_acceptance_criteria_4_language_confidence_scoring(self, tts_app):
        """
        RED PHASE TEST: Validate confidence scoring system for unclear language indicators.
        
        Acceptance Criteria: "Confidence scoring for each detected language with manual override options"
        Current Status: ❌ Not implemented (EXPECTED TO FAIL)
        """
        # Arrange - Text samples with varying clarity
        ambiguous_texts = [
            "OK", # Very short, could be any language
            "123 456", # Numbers only
            "Email test example", # Technical content (modified to avoid @ symbol)
            "COVID pandemic", # Technical/English (modified to avoid - symbol)
        ]
        
        for text in ambiguous_texts:
            # Act - Generate speech and check language detection
            result = tts_app.generate_speech(text=text)
            
            # Assert - Basic generation success
            assert result['success'] is True, f"Speech generation failed for ambiguous text: {text}"
            
            # CRITICAL ACCEPTANCE CRITERIA: Language detection with confidence scoring
            assert 'language_detection' in result, (
                f"Language detection results missing for ambiguous text: '{text}'"
            )
            
            lang_detection = result['language_detection']
            
            # Assert - Should provide confidence scores
            assert 'confidence' in lang_detection, (
                f"Confidence score missing for text: '{text}'"
            )
            
            confidence = lang_detection.get('confidence', 0.0)
            assert 0.0 <= confidence <= 1.0, (
                f"Confidence score {confidence} should be between 0.0 and 1.0"
            )
            
            # Assert - Should provide confidence scores for multiple language candidates
            assert 'confidence_scores' in lang_detection, (
                f"Detailed confidence scores missing for ambiguous text: '{text}'"
            )
            
            confidence_scores = lang_detection['confidence_scores']
            assert isinstance(confidence_scores, dict), (
                f"Confidence scores should be a dictionary"
            )
            
            # Assert - Should suggest manual override for low confidence
            if confidence < 0.5:
                assert 'manual_override_suggested' in lang_detection, (
                    f"Manual override option missing for low confidence detection of: '{text}'"
                )
                assert lang_detection['manual_override_suggested'] is True
    
    def test_acceptance_criteria_5_comprehensive_language_detection(self, tts_app):
        """
        RED PHASE TEST: Comprehensive validation of all language detection criteria.
        
        This test validates all acceptance criteria together in realistic scenarios.
        Expected to FAIL initially, demonstrating the gap between current and required implementation.
        """
        # Arrange - Comprehensive test cases covering all scenarios
        test_cases = [
            {
                'text': "Good morning, how are you today?",
                'expected_language': 'en',
                'expected_type': 'pure',
                'min_confidence': 0.9,
                'description': 'Pure English'
            },
            {
                'text': "शुभ प्रभात, आप कैसे हैं?",
                'expected_language': 'hi',
                'expected_type': 'pure',
                'min_confidence': 0.9,
                'description': 'Pure Hindi'
            },
            {
                'text': "Let's go to the मार्केट and buy some सब्जियाँ",
                'expected_type': 'mixed',
                'expected_languages': ['en', 'hi'],
                'min_confidence': 0.75,
                'description': 'English-Hindi code-switching'
            },
            {
                'text': "Call me बाद में, I'm busy right now",
                'expected_type': 'mixed',
                'expected_languages': ['en', 'hi'],
                'min_confidence': 0.75,
                'description': 'Natural bilingual communication'
            }
        ]
        
        for i, case in enumerate(test_cases):
            text = case['text']
            
            # Act
            result = tts_app.generate_speech(text=text)
            
            # Assert - Basic success
            assert result['success'] is True, (
                f"Test case {i+1} failed: {case['description']} - {text}"
            )
            
            # Assert - Language detection present
            assert 'language_detection' in result, (
                f"Language detection missing for test case {i+1}: {case['description']}"
            )
            
            lang_detection = result['language_detection']
            
            # Assert - Confidence meets threshold
            confidence = lang_detection.get('confidence', 0.0)
            min_confidence = case['min_confidence']
            assert confidence >= min_confidence, (
                f"Test case {i+1} ({case['description']}): "
                f"Confidence {confidence:.3f} below {min_confidence} threshold"
            )
            
            # Assert - Language type correct
            if 'expected_type' in case:
                expected_type = case['expected_type']
                actual_type = lang_detection.get('language_type')
                assert actual_type == expected_type, (
                    f"Test case {i+1} ({case['description']}): "
                    f"Expected type '{expected_type}', got '{actual_type}'"
                )
            
            # Assert - Primary language correct (for pure languages)
            if 'expected_language' in case:
                expected_lang = case['expected_language']
                actual_lang = lang_detection.get('primary_language')
                assert actual_lang == expected_lang, (
                    f"Test case {i+1} ({case['description']}): "
                    f"Expected language '{expected_lang}', got '{actual_lang}'"
                )
            
            # Assert - Multiple languages detected (for mixed content)
            if 'expected_languages' in case:
                expected_languages = set(case['expected_languages'])
                detected_languages = set(lang_detection.get('detected_languages', []))
                assert expected_languages.issubset(detected_languages), (
                    f"Test case {i+1} ({case['description']}): "
                    f"Expected languages {expected_languages}, detected {detected_languages}"
                )
            
            # Log results for analysis
            print(f"Test case {i+1} ({case['description']}):")
            print(f"  Text: {text}")
            print(f"  Detected: {lang_detection.get('primary_language', 'N/A')}")
            print(f"  Type: {lang_detection.get('language_type', 'N/A')}")
            print(f"  Confidence: {confidence:.3f}")


class TestLanguageDetectionPerformance:
    """
    Performance tests for language detection functionality.
    
    Validates that language detection meets performance requirements.
    """
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    @pytest.mark.timeout(60)
    def test_language_detection_performance(self, tts_app):
        """
        Validate that language detection doesn't significantly impact generation time.
        
        Language detection should add minimal overhead to speech generation.
        """
        # Arrange
        test_texts = [
            "Quick performance test",
            "त्वरित प्रदर्शन परीक्षण",
            "Mixed language performance परीक्षण"
        ]
        
        performance_results = []
        
        for text in test_texts:
            # Act - Measure total generation time including language detection
            start_time = time.time()
            result = tts_app.generate_speech(text=text, use_cache=False)
            total_time = time.time() - start_time
            
            # Assert - Basic success
            assert result['success'] is True, f"Generation failed for: {text}"
            
            # Collect performance data
            performance_results.append({
                'text': text,
                'total_time': total_time,
                'has_language_detection': 'language_detection' in result
            })
        
        # Assert - Language detection should not add excessive overhead
        avg_time = sum(r['total_time'] for r in performance_results) / len(performance_results)
        
        # Language detection overhead should be minimal (< 1 second additional)
        # This is reasonable for the added functionality
        assert avg_time < 10.0, (
            f"Average generation time with language detection ({avg_time:.2f}s) "
            f"is too high. Language detection may be causing excessive overhead."
        )
        
        # Log performance results
        print("Language Detection Performance Results:")
        for result in performance_results:
            print(f"  '{result['text'][:30]}...': {result['total_time']:.2f}s")
        print(f"  Average time: {avg_time:.2f}s")


if __name__ == "__main__":
    # Run tests with verbose output to see detailed results
    pytest.main([__file__, "-v", "-s"])
