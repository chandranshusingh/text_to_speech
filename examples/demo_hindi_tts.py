#!/usr/bin/env python3
"""
Hindi TTS Demonstration Script

This script demonstrates the automatic Hindi voice sample selection feature
integrated with language detection for multilingual TTS generation.

Features demonstrated:
- Automatic language detection for Hindi text
- Automatic selection of Hindi voice samples based on detected language
- Fallback to English samples for English text
- Gender-based voice sample selection (male/female Hindi samples)

Usage:
    python demo_hindi_tts.py
"""

import time
import os
from src.tts_storytelling.main import TTSStorytellingApp


def main():
    """Demonstrate Hindi TTS with automatic voice sample selection."""
    
    print("🎯 Hindi TTS Demonstration Script")
    print("=" * 50)
    
    # Initialize TTS app
    print("🔄 Initializing TTS application...")
    app = TTSStorytellingApp()
    
    # Test cases: Hindi and English text with different genders
    test_cases = [
        {
            "text": "नमस्ते दोस्तों, यह एक परीक्षण है।",  # "Hello friends, this is a test"
            "voice_description": "male storyteller",
            "expected_language": "hi",
            "expected_sample": "hindi_male_storyteller.wav",
            "description": "Hindi text with male voice"
        },
        {
            "text": "मेरा नाम राहुल है और मैं एक कहानी सुनाने वाला हूं।",  # "My name is Rahul and I am a storyteller"
            "voice_description": "female storyteller", 
            "expected_language": "hi",
            "expected_sample": "hindi_female_storyteller.wav",
            "description": "Hindi text with female voice"
        },
        {
            "text": "Hello everyone, this is a test in English.",
            "voice_description": "male storyteller",
            "expected_language": "en", 
            "expected_sample": "male_sample_high_quality.wav",
            "description": "English text with male voice"
        },
        {
            "text": "Hi there दोस्तों, this is mixed content यहाँ।",  # Mixed English-Hindi
            "voice_description": "female storyteller",
            "expected_language": "hi",  # Should detect Hindi as primary
            "expected_sample": "hindi_female_storyteller.wav",
            "description": "Mixed language text (English + Hindi)"
        }
    ]
    
    results = []
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}: {case['description']}")
        print(f"   Text: {case['text']}")
        print(f"   Voice: {case['voice_description']}")
        print(f"   Expected Language: {case['expected_language']}")
        print(f"   Expected Sample: {case['expected_sample']}")
        
        try:
            # Generate speech
            start_time = time.time()
            result = app.generate_speech(
                text=case['text'],
                voice_description=case['voice_description'],
                use_cache=False  # Ensure fresh generation
            )
            generation_time = time.time() - start_time
            
            if result.get('success'):
                # Extract results
                detected_lang = result.get('language_detection', {}).get('primary_language', 'unknown')
                confidence = result.get('language_detection', {}).get('confidence', 0.0)
                voice_params = result.get('voice_params', {})
                used_language = voice_params.get('language', 'unknown')
                
                # Check if correct voice sample was used (we can't directly verify this without more logging)
                success = detected_lang == case['expected_language']
                
                print(f"   ✅ SUCCESS: Generation completed in {generation_time:.2f}s")
                print(f"   🌐 Detected Language: {detected_lang} (confidence: {confidence:.3f})")
                print(f"   🎭 Voice Language Used: {used_language}")
                print(f"   📊 Quality Metrics: SNR={result.get('quality_metrics', {}).get('snr_db', 'N/A')}dB")
                
                if success:
                    print(f"   🎯 PASSED: Language detection matches expectation")
                else:
                    print(f"   ⚠️  PARTIAL: Expected {case['expected_language']}, got {detected_lang}")
                
                results.append({
                    'case': case['description'],
                    'success': True,
                    'detected_language': detected_lang,
                    'expected_language': case['expected_language'],
                    'confidence': confidence,
                    'generation_time': generation_time,
                    'language_match': success
                })
                
            else:
                error = result.get('error', 'Unknown error')
                print(f"   ❌ FAILED: {error}")
                results.append({
                    'case': case['description'],
                    'success': False,
                    'error': error
                })
                
        except Exception as e:
            print(f"   ❌ EXCEPTION: {str(e)}")
            results.append({
                'case': case['description'],
                'success': False,
                'error': str(e)
            })
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 DEMONSTRATION SUMMARY")
    print("=" * 50)
    
    successful_cases = [r for r in results if r['success']]
    language_matches = [r for r in successful_cases if r.get('language_match', False)]
    
    print(f"✅ Successful Generations: {len(successful_cases)}/{len(test_cases)}")
    print(f"🎯 Correct Language Detection: {len(language_matches)}/{len(successful_cases)}")
    
    if successful_cases:
        avg_time = sum(r['generation_time'] for r in successful_cases) / len(successful_cases)
        avg_confidence = sum(r['confidence'] for r in successful_cases) / len(successful_cases)
        print(f"⏱️  Average Generation Time: {avg_time:.2f}s")
        print(f"🔍 Average Confidence: {avg_confidence:.3f}")
    
    print("\n🎉 Hindi Voice Sample Integration Demonstration Complete!")
    
    # Verify voice sample files exist
    print("\n🔍 Voice Sample File Verification:")
    voice_samples = [
        "media/voice_samples/hindi_male_storyteller.wav",
        "media/voice_samples/hindi_female_storyteller.wav",
        "media/voice_samples/male_sample_high_quality.wav",
        "media/voice_samples/female_sample_high_quality.wav"
    ]
    
    for sample in voice_samples:
        exists = os.path.exists(sample)
        size = os.path.getsize(sample) if exists else 0
        status = "✅ EXISTS" if exists else "❌ MISSING"
        print(f"   {sample}: {status} ({size} bytes)")


if __name__ == "__main__":
    main()
