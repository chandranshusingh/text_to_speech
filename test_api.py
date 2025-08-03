#!/usr/bin/env python3
"""
Test script for TTS API
"""

import requests
import json

def test_tts_api():
    """Test the TTS API endpoints."""
    
    base_url = "http://localhost:8001"
    
    # Test API info
    print("Testing API info...")
    try:
        response = requests.get(f"{base_url}/api/info")
        if response.status_code == 200:
            info = response.json()
            print(f"✓ API Info: {info}")
        else:
            print(f"✗ API Info failed: {response.status_code}")
    except Exception as e:
        print(f"✗ API Info error: {e}")
    
    # Test TTS generation
    print("\nTesting TTS generation...")
    try:
        data = {
            "text": "Hello world, this is a test of the TTS system.",
            "voice_description": "A friendly voice",
            "language": "en"
        }
        
        response = requests.post(
            f"{base_url}/api/generate/",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ TTS Generation started: {result}")
            
            # Check status
            generation_id = result.get("id")
            if generation_id:
                print(f"Checking status for generation {generation_id}...")
                
                import time
                for i in range(10):  # Check for up to 20 seconds
                    time.sleep(2)
                    status_response = requests.get(f"{base_url}/api/generations/{generation_id}/status/")
                    if status_response.status_code == 200:
                        status = status_response.json()
                        print(f"Status: {status['status']}")
                        
                        if status['status'] == 'completed':
                            print(f"✓ TTS Generation completed!")
                            print(f"Output file: {status.get('output_file_url')}")
                            break
                        elif status['status'] == 'failed':
                            print(f"✗ TTS Generation failed: {status.get('error_message')}")
                            break
                    else:
                        print(f"✗ Status check failed: {status_response.status_code}")
        else:
            print(f"✗ TTS Generation failed: {response.status_code}")
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"✗ TTS Generation error: {e}")

if __name__ == "__main__":
    test_tts_api() 