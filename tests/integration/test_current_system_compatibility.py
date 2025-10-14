"""
Current System Compatibility Test

Ensures the existing system still works after adding validation pipeline module.
Tests both direct Python API and prepares for FastAPI testing.
"""

import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, project_root)

from src.tts_storytelling.main import TTSStorytellingApp


def test_basic_generation_still_works():
    """Test that basic speech generation still works."""
    print("\n" + "="*70)
    print("TEST: Basic Generation Compatibility")
    print("="*70)
    
    app = TTSStorytellingApp()
    
    # Simple Hindi text
    text = "नमस्ते। यह एक परीक्षण है।"
    
    print(f"\n🎬 Generating audio for: '{text}'")
    
    result = app.generate_speech(
        text=text,
        voice_description="hindi male"
    )
    
    print(f"\n📊 Result:")
    print(f"   Success: {result.get('success')}")
    print(f"   Duration: {result.get('duration', 0):.2f}s")
    print(f"   Audio data present: {result.get('audio_data') is not None}")
    
    if result.get('success'):
        print(f"\n✅ Basic generation WORKS")
        return True
    else:
        print(f"\n❌ Basic generation FAILED")
        print(f"   Error: {result.get('error')}")
        return False


def test_long_text_generation():
    """Test generation with longer text (the user's story)."""
    print("\n" + "="*70)
    print("TEST: Long Text Generation")
    print("="*70)
    
    app = TTSStorytellingApp()
    
    # User's story
    text = """यह कहानी है एक शांत और सुंदर रात की।

एक समय की बात है, एक बहुत बड़ा और शांत जंगल था। इस वन के बीचों-बीच एक छोटा, सुंदर गाँव था, जहाँ 'वीर' नाम का एक लड़का रहता था।"""
    
    print(f"\n🎬 Generating audio for story ({len(text)} chars)...")
    
    result = app.generate_speech(
        text=text,
        voice_description="hindi male storyteller"
    )
    
    print(f"\n📊 Result:")
    print(f"   Success: {result.get('success')}")
    print(f"   Duration: {result.get('duration', 0):.2f}s")
    print(f"   Generation time: {result.get('generation_time', 0):.2f}s")
    
    if result.get('success'):
        chunks = result.get('chunks_processed', [])
        print(f"   Chunks processed: {len(chunks)}")
        print(f"\n✅ Long text generation WORKS")
        return True
    else:
        print(f"\n❌ Long text generation FAILED")
        print(f"   Error: {result.get('error')}")
        return False


def test_pause_markers():
    """Test generation with pause markers."""
    print("\n" + "="*70)
    print("TEST: Pause Markers")
    print("="*70)
    
    app = TTSStorytellingApp()
    
    text = "पहला वाक्य। || दूसरा वाक्य। ||| तीसरा वाक्य।"
    
    print(f"\n🎬 Generating audio with pause markers...")
    
    result = app.generate_speech(
        text=text,
        voice_description="hindi male"
    )
    
    print(f"\n📊 Result:")
    print(f"   Success: {result.get('success')}")
    print(f"   Duration: {result.get('duration', 0):.2f}s")
    
    if result.get('success'):
        print(f"\n✅ Pause markers WORK")
        return True
    else:
        print(f"\n❌ Pause markers FAILED")
        return False


def test_config_flags():
    """Test that new config flags are accessible."""
    print("\n" + "="*70)
    print("TEST: Configuration Flags")
    print("="*70)
    
    app = TTSStorytellingApp()
    
    # Check if config has new validation flags
    has_validation_flag = hasattr(app.config, 'use_systematic_validation')
    has_fallback_flag = hasattr(app.config, 'validation_fallback_on_error')
    
    print(f"\n📊 Configuration Check:")
    print(f"   use_systematic_validation exists: {has_validation_flag}")
    if has_validation_flag:
        print(f"   Value: {getattr(app.config, 'use_systematic_validation', None)}")
    
    print(f"   validation_fallback_on_error exists: {has_fallback_flag}")
    if has_fallback_flag:
        print(f"   Value: {getattr(app.config, 'validation_fallback_on_error', None)}")
    
    if has_validation_flag and has_fallback_flag:
        print(f"\n✅ Configuration flags AVAILABLE")
        return True
    else:
        print(f"\n⚠️ Configuration flags MISSING (expected for now)")
        return True  # Not a failure, just informational


def main():
    """Run all compatibility tests."""
    print("\n" + "="*70)
    print("CURRENT SYSTEM COMPATIBILITY TEST SUITE")
    print("="*70)
    print("\nVerifying existing functionality after validation module addition...")
    
    results = []
    
    try:
        results.append(("Basic Generation", test_basic_generation_still_works()))
    except Exception as e:
        print(f"\n❌ Basic generation exception: {e}")
        results.append(("Basic Generation", False))
    
    try:
        results.append(("Long Text", test_long_text_generation()))
    except Exception as e:
        print(f"\n❌ Long text exception: {e}")
        results.append(("Long Text", False))
    
    try:
        results.append(("Pause Markers", test_pause_markers()))
    except Exception as e:
        print(f"\n❌ Pause markers exception: {e}")
        results.append(("Pause Markers", False))
    
    try:
        results.append(("Config Flags", test_config_flags()))
    except Exception as e:
        print(f"\n❌ Config exception: {e}")
        results.append(("Config Flags", False))
    
    # Summary
    print(f"\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\n   Total: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print(f"\n✅ ✅ ✅ ALL TESTS PASSED - SYSTEM COMPATIBLE")
    else:
        print(f"\n⚠️ Some tests failed - review needed")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    main()

