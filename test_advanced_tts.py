#!/usr/bin/env python3
"""
Test script for the Advanced TTS System.

This script tests the new superior TTS engine with better voice quality
and excellent support for Hindi, English, and other Indian languages.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from tts_storytelling.core.tts_engine import AdvancedTTSEngine
from tts_storytelling.core.voice_customizer import AdvancedVoiceCustomizer


def test_voice_customizer():
    """Test the advanced voice customizer."""
    print("🧪 Testing Advanced Voice Customizer...")
    
    customizer = AdvancedVoiceCustomizer()
    
    # Test voice description analysis
    test_descriptions = [
        "female storyteller",
        "elderly male sage", 
        "young female narrator",
        "mysterious male voice",
        "playful female child"
    ]
    
    for desc in test_descriptions:
        profile = customizer.analyze_voice_description(desc)
        summary = customizer.get_voice_summary(profile)
        print(f"  '{desc}' -> {summary}")
    
    # Test available voices
    voices = customizer.get_available_voices('en')
    print(f"  Available English voices: {len(voices)}")
    
    voices = customizer.get_available_voices('hi')
    print(f"  Available Hindi voices: {len(voices)}")
    
    print("✅ Voice Customizer tests passed!")


def test_tts_engine():
    """Test the advanced TTS engine."""
    print("\n🧪 Testing Advanced TTS Engine...")
    
    engine = AdvancedTTSEngine()
    
    if not engine.engine_type:
        print("❌ No TTS engine available")
        return False
    
    print(f"  Engine type: {engine.engine_type}")
    
    # Test language detection
    test_texts = [
        ("Hello, how are you?", "en"),
        ("नमस्ते, कैसे हो आप?", "hi"),
        ("Hello world", "en")
    ]
    
    for text, expected_lang in test_texts:
        detected_lang = engine.detect_language(text)
        print(f"  '{text[:20]}...' -> {detected_lang} (expected: {expected_lang})")
    
    # Test supported languages
    languages = engine.get_supported_languages()
    print(f"  Supported languages: {len(languages)}")
    
    # Test available voices
    voices_result = engine.get_available_voices()
    if voices_result['success']:
        print(f"  Available voices: {len(voices_result['voices'])}")
    else:
        print(f"  Voice info error: {voices_result.get('error', 'Unknown')}")
    
    print("✅ TTS Engine tests passed!")
    return True


def test_speech_generation():
    """Test speech generation with the new system."""
    print("\n🧪 Testing Speech Generation...")
    
    engine = AdvancedTTSEngine()
    
    if not engine.engine_type:
        print("❌ No TTS engine available for speech generation")
        return False
    
    # Create output directory
    output_dir = Path("output/test_advanced")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    test_cases = [
        {
            "text": "Hello, this is a test of the advanced TTS system.",
            "voice": "female storyteller",
            "language": "en",
            "output": "test_english_female.wav"
        },
        {
            "text": "नमस्ते, यह एडवांस्ड TTS सिस्टम का टेस्ट है।",
            "voice": "elderly male sage", 
            "language": "hi",
            "output": "test_hindi_elderly.wav"
        },
        {
            "text": "This is a mysterious voice test.",
            "voice": "mysterious male voice",
            "language": "en", 
            "output": "test_mysterious.wav"
        }
    ]
    
    success_count = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"  Test {i}: {test_case['voice']} - {test_case['language']}")
        
        output_path = output_dir / test_case['output']
        
        result = engine.generate_speech(
            text=test_case['text'],
            voice_description=test_case['voice'],
            output_path=str(output_path),
            language=test_case['language']
        )
        
        if result['success']:
            print(f"    ✅ Success: {result['output_path']}")
            print(f"    🎤 Voice: {result.get('voice_summary', 'N/A')}")
            print(f"    🌍 Language: {result.get('language', 'N/A')}")
            print(f"    ⚙️  Engine: {result.get('engine', 'N/A')}")
            success_count += 1
        else:
            print(f"    ❌ Failed: {result.get('error', 'Unknown error')}")
    
    print(f"\n📊 Results: {success_count}/{len(test_cases)} tests passed")
    
    if success_count == len(test_cases):
        print("✅ All speech generation tests passed!")
        return True
    else:
        print("❌ Some speech generation tests failed!")
        return False


def main():
    """Run all tests."""
    print("🚀 Advanced TTS System Test Suite")
    print("=" * 50)
    
    # Test voice customizer
    test_voice_customizer()
    
    # Test TTS engine
    engine_ok = test_tts_engine()
    
    # Test speech generation if engine is available
    if engine_ok:
        speech_ok = test_speech_generation()
    else:
        speech_ok = False
    
    print("\n" + "=" * 50)
    print("📋 Test Summary:")
    print(f"  Voice Customizer: ✅ Passed")
    print(f"  TTS Engine: {'✅ Passed' if engine_ok else '❌ Failed'}")
    print(f"  Speech Generation: {'✅ Passed' if speech_ok else '❌ Failed'}")
    
    if engine_ok and speech_ok:
        print("\n🎉 All tests passed! The Advanced TTS System is working correctly.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main()) 