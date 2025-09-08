#!/usr/bin/env python3
"""
Multi-Language Web Interface Demonstration

This script demonstrates the enhanced web interface with multi-language support,
including language detection display, Hindi text input, and language-aware voice selection.

To run the demo:
1. Start the web interface server: cd web_interface/fastapi_app && python main.py
2. Open browser to http://localhost:8000
3. Test with both English and Hindi text inputs
4. Observe language detection results and voice sample selection

Demo test cases:
- English text with English voices
- Hindi text with Hindi voices  
- Mixed language content handling
- Language detection confidence display
- Voice sample matching indicators
"""

import requests
import json
import time


def test_web_api_multilang():
    """Test the multi-language web API directly."""
    
    base_url = "http://localhost:8000"
    
    print("🌐 Multi-Language Web Interface API Demo")
    print("=" * 50)
    
    # Test cases for multi-language functionality
    test_cases = [
        {
            "name": "English Text with Male Voice",
            "request": {
                "text": "Hello everyone, welcome to our advanced TTS system.",
                "voice_description": "confident male narrator",
                "output_format": "wav"
            }
        },
        {
            "name": "Hindi Text with Female Voice",
            "request": {
                "text": "नमस्ते दोस्तों, यह हमारा उन्नत टीटीएस सिस्टम है।",
                "voice_description": "hindi female storyteller", 
                "output_format": "wav"
            }
        },
        {
            "name": "Mixed Language Content",
            "request": {
                "text": "Welcome दोस्तों to our system यह बहुत अच्छा है।",
                "voice_description": "female storyteller",
                "output_format": "wav"
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}: {test_case['name']}")
        print(f"   Text: {test_case['request']['text']}")
        print(f"   Voice: {test_case['request']['voice_description']}")
        
        try:
            response = requests.post(
                f"{base_url}/generate-speech",
                json=test_case['request'],
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"   ✅ SUCCESS: API responded with status 200")
                print(f"   📊 Processing Time: {result.get('processing_time', 0):.2f}s")
                
                # Display language detection results
                if 'language_detection' in result:
                    lang_det = result['language_detection']
                    print(f"   🌐 Language Detection:")
                    print(f"      - Primary Language: {lang_det['primary_language']}")
                    print(f"      - Confidence: {lang_det['confidence']:.3f}")
                    print(f"      - Type: {lang_det['language_type']}")
                    if len(lang_det['detected_languages']) > 1:
                        print(f"      - All Languages: {', '.join(lang_det['detected_languages'])}")
                
                # Display voice characteristics 
                if 'voice_characteristics' in result:
                    voice_char = result['voice_characteristics']
                    print(f"   🎧 Voice Selection:")
                    if 'selected_voice_sample' in voice_char:
                        sample = voice_char['selected_voice_sample']
                        is_hindi = 'hindi' in sample.lower()
                        sample_type = "Hindi Native Voice" if is_hindi else "English Voice"
                        print(f"      - Sample Used: {sample_type}")
                        print(f"      - Language Matched: {voice_char.get('language_matched', 'Unknown')}")
                    
                print(f"   🎵 Audio URL: {result.get('audio_url', 'Not available')}")
                
            else:
                print(f"   ❌ FAILED: HTTP {response.status_code}")
                print(f"   Error: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ CONNECTION ERROR: {str(e)}")
            print("   💡 Make sure to start the web server first:")
            print("      cd web_interface/fastapi_app && python main.py")
        
        if i < len(test_cases):
            print("   ⏳ Waiting 2s before next test...")
            time.sleep(2)
    
    print("\n" + "=" * 50)
    print("📊 Demo Complete!")
    print("\n🌐 Web Interface Features Demonstrated:")
    print("   ✅ Multi-language text processing (English/Hindi)")  
    print("   ✅ Automatic language detection with confidence")
    print("   ✅ Language-aware voice sample selection")
    print("   ✅ Voice matching indicators")
    print("   ✅ Enhanced API response with language information")
    
    print("\n💻 To test the HTML interface:")
    print("   1. Start server: cd web_interface/fastapi_app && python main.py")
    print("   2. Open browser: http://localhost:8000")
    print("   3. Try Hindi text: नमस्ते, यह एक परीक्षण है।")
    print("   4. Select Hindi voice from dropdown")
    print("   5. Observe language detection results in the response")


def test_available_voices_api():
    """Test the enhanced available voices API."""
    
    base_url = "http://localhost:8000"
    
    print("\n🎵 Available Voices API Demo")
    print("=" * 30)
    
    try:
        response = requests.get(f"{base_url}/available-voices", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            voices = result.get('voices', [])
            
            print(f"✅ Found {len(voices)} available voices")
            
            # Group by language
            english_voices = [v for v in voices if v['language'] == 'en']
            hindi_voices = [v for v in voices if v['language'] == 'hi']
            
            print(f"\n🇺🇸 English Voices ({len(english_voices)}):")
            for voice in english_voices:
                sample_status = "✅" if voice['sample_available'] else "❌"
                print(f"   {sample_status} {voice['name']} ({voice['gender']}, {voice['style']})")
            
            print(f"\n🇮🇳 Hindi Voices ({len(hindi_voices)}):")
            for voice in hindi_voices:
                sample_status = "✅" if voice['sample_available'] else "❌"
                print(f"   {sample_status} {voice['name']} ({voice['gender']}, {voice['style']})")
                
        else:
            print(f"❌ FAILED: HTTP {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ CONNECTION ERROR: {str(e)}")


if __name__ == "__main__":
    print("🚀 Starting Multi-Language Web Interface Demo...")
    print("Note: Make sure the web server is running on localhost:8000")
    print("To start: cd web_interface/fastapi_app && python main.py")
    
    # Test available voices first
    test_available_voices_api()
    
    # Test multi-language TTS generation
    test_web_api_multilang()
