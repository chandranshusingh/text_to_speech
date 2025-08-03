"""
Main entry point for the TTS Storytelling Application.
"""
import sys
from pathlib import Path

# This must happen before any application imports to ensure correct module resolution.
# pylint: disable=wrong-import-position
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.tts_storytelling.main import main

if __name__ == "__main__":
    main()
