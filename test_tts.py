#!/usr/bin/env python3
"""Test script for TTS functionality."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from tts_storytelling.main import TTSStorytellingApp

def test_tts():
    """Test TTS functionality."""
    # Add current directory to PATH to find ffmpeg
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + str(Path(__file__).parent / "web_interface")
    
    # Create output directory if it doesn't exist
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    app = TTSStorytellingApp()
    
    # Initialize the TTS engine
    app.initialize_tts_engine()
    
    # Generate speech
    output_file = "output/test_speech.wav"
    result = app.generate_speech(
        text="This is a test of the TTS functionality with ffmpeg installed.",
        voice_description="adult male",
        output_path=output_file,
    )
    
    print(f"TTS result: {result}")
    print(f"Output file exists: {os.path.exists(output_file)}")

if __name__ == "__main__":
    test_tts()