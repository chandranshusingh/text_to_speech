#!/usr/bin/env python3
"""Check paths for media directory."""

import os
from pathlib import Path

def main():
    """Check paths."""
    print(f"Current working directory: {os.getcwd()}")
    print(f"Absolute path: {os.path.abspath('media/tts_output')}")
    print(f"Exists: {os.path.exists('media/tts_output')}")
    print(f"Exists (parent): {os.path.exists('../media/tts_output')}")
    print(f"Absolute path (parent): {os.path.abspath('../media/tts_output')}")
    
    # Check for recent files
    parent_media = Path('../media/tts_output')
    local_media = Path('media/tts_output')
    
    if parent_media.exists():
        print("\nFiles in ../media/tts_output:")
        files = sorted(list(parent_media.glob('*.wav')), key=lambda p: p.stat().st_mtime, reverse=True)
        for i, file in enumerate(files[:5]):  # Show 5 most recent files
            print(f"  {i+1}. {file.name} - {file.stat().st_size} bytes - {file.stat().st_mtime}")
    
    if local_media.exists():
        print("\nFiles in media/tts_output:")
        files = sorted(list(local_media.glob('*.wav')), key=lambda p: p.stat().st_mtime, reverse=True)
        for i, file in enumerate(files[:5]):  # Show 5 most recent files
            print(f"  {i+1}. {file.name} - {file.stat().st_size} bytes - {file.stat().st_mtime}")

if __name__ == "__main__":
    main()