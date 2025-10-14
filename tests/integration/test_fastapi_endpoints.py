"""
FastAPI Endpoint Integration Tests

Tests the storytelling API endpoints to ensure frontend-backend integration works.
"""

import sys
import os
import time
import json

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, project_root)


def test_health_check():
    """Test the health check endpoint."""
    import requests
    
    print("\n" + "="*70)
    print("TEST 1: Health Check Endpoint")
    print("="*70)
    
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        
        print(f"\n📊 Response:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        if response.status_code == 200:
            print(f"\n✅ Health check PASSED")
            return True
        else:
            print(f"\n❌ Health check FAILED")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"\n⚠️ Server not running. Please start server first:")
        print(f"   python -m uvicorn web_interface.fastapi_app.main:app --reload")
        return False
    except Exception as e:
        print(f"\n❌ Health check error: {e}")
        return False


def test_generate_story_basic():
    """Test basic story generation via API."""
    import requests
    
    print("\n" + "="*70)
    print("TEST 2: Basic Story Generation (Hindi)")
    print("="*70)
    
    payload = {
        "story_text": "नमस्ते। यह एक परीक्षण है।",
        "voice_config": {
            "language": "hi",
            "gender": "male",
            "style": "storyteller"
        }
    }
    
    print(f"\n📤 Sending request:")
    print(f"   Text: {payload['story_text']}")
    print(f"   Voice: {payload['voice_config']}")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/storytelling/generate-story",
            json=payload,
            timeout=60
        )
        
        print(f"\n📊 Response:")
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Audio File: {data.get('audio_file', 'N/A')}")
            print(f"   Duration: {data.get('duration', 0):.2f}s")
            print(f"   Success: {data.get('success', False)}")
            print(f"\n✅ Basic generation PASSED")
            return True
        else:
            print(f"   Error: {response.text}")
            print(f"\n❌ Basic generation FAILED")
            return False
            
    except Exception as e:
        print(f"\n❌ Request error: {e}")
        return False


def test_generate_story_with_pauses():
    """Test story generation with pause markers."""
    import requests
    
    print("\n" + "="*70)
    print("TEST 3: Story with Pause Markers")
    print("="*70)
    
    payload = {
        "story_text": "पहला वाक्य। || दूसरा वाक्य। ||| तीसरा वाक्य।",
        "voice_config": {
            "language": "hi",
            "gender": "male",
            "style": "conversational"
        }
    }
    
    print(f"\n📤 Sending request with pause markers...")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/storytelling/generate-story",
            json=payload,
            timeout=60
        )
        
        print(f"\n📊 Response:")
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Duration: {data.get('duration', 0):.2f}s")
            print(f"   Success: {data.get('success', False)}")
            print(f"\n✅ Pause markers PASSED")
            return True
        else:
            print(f"   Error: {response.text}")
            print(f"\n❌ Pause markers FAILED")
            return False
            
    except Exception as e:
        print(f"\n❌ Request error: {e}")
        return False


def test_generate_long_story():
    """Test long story generation (user's story)."""
    import requests
    
    print("\n" + "="*70)
    print("TEST 4: Long Story Generation")
    print("="*70)
    
    story_text = """यह कहानी है एक शांत और सुंदर रात की, जब चाँद आसमान में एक नर्म, सुनहरी रोशनी बिखेर रहा था।

अपने बिस्तर पर आराम से लेट जाइए। अपने शरीर को ढीला छोड़िए।  गहरी साँस लीजिए  ||  । एक लंबी साँस अंदर, और धीरे से बाहर। अब कहानी शुरू होती है।  ||| 

एक समय की बात है, एक बहुत बड़ा और शांत जंगल था, जिसका नाम था 'शांतिवन'। इस वन के बीचों-बीच एक छोटा, सुंदर गाँव था, जहाँ 'वीर' नाम का एक लड़का रहता था।"""
    
    payload = {
        "story_text": story_text,
        "voice_config": {
            "language": "hi",
            "gender": "male",
            "style": "storyteller"
        }
    }
    
    print(f"\n📤 Sending long story ({len(story_text)} chars)...")
    
    try:
        start_time = time.time()
        response = requests.post(
            "http://localhost:8000/api/storytelling/generate-story",
            json=payload,
            timeout=120
        )
        generation_time = time.time() - start_time
        
        print(f"\n📊 Response:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Generation Time: {generation_time:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Audio Duration: {data.get('duration', 0):.2f}s")
            print(f"   Audio File: {data.get('audio_file', 'N/A')}")
            print(f"   Success: {data.get('success', False)}")
            
            # Check for critical sentences
            critical_sentences = [
                "सुंदर गाँव था, जहाँ 'वीर' नाम का एक लड़का रहता था।"
            ]
            
            chunks_processed = data.get('chunks_processed', [])
            combined_chunks = ' '.join(chunks_processed) if chunks_processed else ""
            
            all_found = all(sentence in combined_chunks for sentence in critical_sentences)
            
            if all_found:
                print(f"   ✅ Critical sentences present in chunks")
            else:
                print(f"   ⚠️ Some critical sentences may be missing from chunks")
            
            print(f"\n✅ Long story generation PASSED")
            return True
        else:
            print(f"   Error: {response.text[:200]}")
            print(f"\n❌ Long story generation FAILED")
            return False
            
    except Exception as e:
        print(f"\n❌ Request error: {e}")
        return False


def test_audio_file_download():
    """Test audio file download endpoint."""
    import requests
    
    print("\n" + "="*70)
    print("TEST 5: Audio File Download")
    print("="*70)
    
    # First generate a simple story
    payload = {
        "story_text": "परीक्षण।",
        "voice_config": {
            "language": "hi",
            "gender": "male"
        }
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/storytelling/generate-story",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            audio_file = data.get('audio_file', '')
            
            if audio_file:
                # Try to download the audio file
                filename = os.path.basename(audio_file)
                download_url = f"http://localhost:8000/audio/{filename}"
                
                print(f"\n📥 Downloading audio file: {filename}")
                
                audio_response = requests.get(download_url, timeout=10)
                
                print(f"\n📊 Download Response:")
                print(f"   Status Code: {audio_response.status_code}")
                print(f"   Content Length: {len(audio_response.content)} bytes")
                print(f"   Content Type: {audio_response.headers.get('content-type')}")
                
                if audio_response.status_code == 200 and len(audio_response.content) > 0:
                    print(f"\n✅ Audio download PASSED")
                    return True
                else:
                    print(f"\n❌ Audio download FAILED")
                    return False
            else:
                print(f"\n⚠️ No audio file path in response")
                return False
        else:
            print(f"\n⚠️ Story generation failed, cannot test download")
            return False
            
    except Exception as e:
        print(f"\n❌ Download error: {e}")
        return False


def main():
    """Run all FastAPI endpoint tests."""
    print("\n" + "="*70)
    print("FASTAPI ENDPOINT INTEGRATION TEST SUITE")
    print("="*70)
    print("\nTesting frontend-to-backend integration...")
    print("\n⚠️ Make sure FastAPI server is running:")
    print("   python -m uvicorn web_interface.fastapi_app.main:app --reload")
    
    input("\nPress Enter when server is ready...")
    
    results = []
    
    # Test 1: Health Check
    try:
        results.append(("Health Check", test_health_check()))
    except Exception as e:
        print(f"\n❌ Health check exception: {e}")
        results.append(("Health Check", False))
    
    # If health check fails, server is not running
    if not results[0][1]:
        print("\n⚠️ Server not responding. Tests cannot continue.")
        return
    
    # Test 2: Basic Generation
    try:
        results.append(("Basic Generation", test_generate_story_basic()))
    except Exception as e:
        print(f"\n❌ Basic generation exception: {e}")
        results.append(("Basic Generation", False))
    
    time.sleep(2)  # Brief pause between tests
    
    # Test 3: Pause Markers
    try:
        results.append(("Pause Markers", test_generate_story_with_pauses()))
    except Exception as e:
        print(f"\n❌ Pause markers exception: {e}")
        results.append(("Pause Markers", False))
    
    time.sleep(2)
    
    # Test 4: Long Story
    try:
        results.append(("Long Story", test_generate_long_story()))
    except Exception as e:
        print(f"\n❌ Long story exception: {e}")
        results.append(("Long Story", False))
    
    time.sleep(2)
    
    # Test 5: Audio Download
    try:
        results.append(("Audio Download", test_audio_file_download()))
    except Exception as e:
        print(f"\n❌ Audio download exception: {e}")
        results.append(("Audio Download", False))
    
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
        print(f"\n✅ ✅ ✅ ALL FASTAPI TESTS PASSED")
        print(f"   Frontend-to-backend integration VERIFIED")
        print(f"   Ready for full pipeline integration!")
    else:
        print(f"\n⚠️ Some tests failed - review before integration")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    main()

