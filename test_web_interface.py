#!/usr/bin/env python3
"""Test script for the web interface."""

import os
import sys
import time
import json
import subprocess
import requests
from pathlib import Path

# Add ffmpeg to PATH
os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + str(Path(__file__).parent / "web_interface")

def main():
    """Run the test."""
    print("\n======== TTS Web Interface Test ========\n")
    
    # Check if ffmpeg is available
    try:
        result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, check=False)
        if result.returncode == 0:
            print("✅ ffmpeg is available")
        else:
            print("❌ ffmpeg is NOT available")
            print("Output:", result.stdout)
            print("Error:", result.stderr)
    except FileNotFoundError:
        print("❌ ffmpeg is NOT available (not found in PATH)")
    
    # Start the FastAPI server in the background
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--reload"],
        cwd=str(Path(__file__).parent / "web_interface/fastapi_app"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    
    # Wait for the server to start
    print("\nStarting FastAPI server...")
    time.sleep(10)  # Give the server some time to start
    
    # Print out some of the server output
    try:
        stdout_data = server_process.stdout.readline().decode('utf-8', errors='ignore')
        stderr_data = server_process.stderr.readline().decode('utf-8', errors='ignore')
        print(f"Server stdout: {stdout_data.strip()}")
        print(f"Server stderr: {stderr_data.strip() if stderr_data else 'None'}")
    except Exception as e:
        print(f"Error reading server output: {e}")
    
    # Test the API endpoints
    base_url = "http://localhost:8000"
    
    try:
        # Test the API info endpoint
        print("\nTesting /api/info endpoint...")
        response = requests.get(f"{base_url}/api/info")
        if response.status_code == 200:
            print("✅ API info endpoint is working")
            api_info = response.json()
            print(f"  - TTS available: {api_info.get('tts_available', False)}")
            print(f"  - Engine type: {api_info.get('engine_type', 'N/A')}")
        else:
            print(f"❌ API info endpoint failed with status code {response.status_code}")
        
        # Test the TTS generation endpoint
        print("\nTesting /api/generate/ endpoint...")
        response = requests.post(
            f"{base_url}/api/generate/",
            json={"text": "This is a test of the TTS Web Interface.", "voice_description": "adult male"},
        )
        
        if response.status_code == 200:
            print("✅ TTS generation request accepted")
            result = response.json()
            generation_id = result.get("id")
            print(f"  - Generation ID: {generation_id}")
            
            # Poll the status endpoint
            print("\nPolling the status endpoint...")
            max_polls = 20
            for i in range(max_polls):
                time.sleep(2)  # Wait 2 seconds between polls
                status_response = requests.get(f"{base_url}/api/generations/{generation_id}/status/")
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    status = status_data.get("status")
                    print(f"  Poll {i+1}/{max_polls}: Status = {status}")
                    
                    if status == "completed":
                        print("✅ TTS generation completed successfully!")
                        print(f"  - Output file URL: {status_data.get('output_file_url')}")
                        
                        # Verify the output file exists
                        output_file_url = status_data.get('output_file_url')
                        if output_file_url:
                            file_path = Path(__file__).parent / "web_interface" / output_file_url.lstrip("/")
                            if file_path.exists():
                                print(f"✅ Output file exists: {file_path} ({file_path.stat().st_size} bytes)")
                            else:
                                print(f"❌ Output file does NOT exist: {file_path}")
                        break
                    elif status == "failed":
                        print(f"❌ TTS generation failed: {status_data.get('error_message')}")
                        break
                else:
                    print(f"❌ Status endpoint failed with status code {status_response.status_code}")
            
            if i == max_polls - 1:
                print("❌ Timed out waiting for TTS generation to complete")
        else:
            print(f"❌ TTS generation request failed with status code {response.status_code}")
            print(response.text)
    
    finally:
        # Stop the server
        print("\nStopping the server...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
            print("✅ Server stopped successfully")
        except subprocess.TimeoutExpired:
            print("❌ Failed to stop server gracefully, forcing...")
            server_process.kill()
    
    print("\n======== Test Complete ========\n")

if __name__ == "__main__":
    main()