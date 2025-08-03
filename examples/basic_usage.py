#!/usr/bin/env python3
"""
Basic Usage Example - TTS Storytelling Application

This example demonstrates basic usage of the TTS storytelling application
with AI4Bharat Indic-Parler-TTS model for voice generation.
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Import after path setup - necessary for dynamic path resolution
# pylint: disable=wrong-import-position,import-error
from tts_storytelling.core.voice_customizer import VoiceCustomizer
from tts_storytelling.main import TTSStorytellingApp

# pylint: enable=wrong-import-position,import-error


def main():  # pylint: disable=too-many-locals,too-many-branches,too-many-statements
    """Demonstrate basic TTS functionality."""
    print("🎙️  TTS Storytelling Application - Basic Usage Example")
    print("=" * 60)

    # Initialize the application
    print("\n1. Initializing TTS Application...")
    app = TTSStorytellingApp()

    # List available voice templates
    print("\n2. Available Voice Templates:")
    result = app.list_voice_templates()
    if result["success"]:
        for template in result["templates"]:
            print(f"   - {template}")
    else:
        print(f"   Error: {result['error']}")

    # List supported languages
    print("\n3. Supported Languages:")
    result = app.get_supported_languages()
    if result["success"]:
        for lang, code in result["languages"].items():
            print(f"   - {lang} ({code})")
    else:
        print(f"   Error: {result['error']}")

    # Example 1: Generate speech with default voice
    print("\n4. Example 1: Generating speech with default voice...")
    text1 = "Hello, welcome to the TTS Storytelling Application!"
    result1 = app.generate_speech(
        text=text1, output_path="output/example1_default_voice.wav"
    )

    if result1["success"]:
        print(f"   ✅ Success! Output: {result1['output_path']}")
        print(f"   Duration: {result1['audio_duration']:.2f} seconds")
    else:
        print(f"   ❌ Error: {result1['error']}")

    # Example 2: Generate speech with voice template
    print("\n5. Example 2: Generating speech with 'storyteller' template...")
    text2 = "एक समय की बात है, एक घने जंगल में एक चालाक लोमड़ी रहती थी।"
    result2 = app.generate_speech(
        text=text2,
        voice_template="storyteller",
        output_path="output/example2_storyteller.wav",
    )

    if result2["success"]:
        print(f"   ✅ Success! Output: {result2['output_path']}")
        print(f"   Duration: {result2['audio_duration']:.2f} seconds")
    else:
        print(f"   ❌ Error: {result2['error']}")

    # Example 3: Generate speech with custom voice parameters
    print("\n6. Example 3: Generating speech with custom voice parameters...")
    text3 = "This is a young, excited voice speaking quickly!"

    # Create custom voice parameters
    voice_customizer = VoiceCustomizer()
    custom_voice = voice_customizer.create_custom_voice(
        gender="female",
        age="young",
        tone="excited",
        emotion="happy",
        pace="fast",
        pitch="high",
        clarity="clear",
    )

    result3 = app.generate_speech(
        text=text3,
        voice_params=custom_voice,
        output_path="output/example3_custom_voice.wav",
    )

    if result3["success"]:
        print(f"   ✅ Success! Output: {result3['output_path']}")
        print(f"   Duration: {result3['audio_duration']:.2f} seconds")
    else:
        print(f"   ❌ Error: {result3['error']}")

    # Example 4: Generate speech with elderly sage voice
    print("\n7. Example 4: Generating speech with 'elderly_sage' template...")
    text4 = "Wisdom comes with age, and patience brings understanding."
    result4 = app.generate_speech(
        text=text4,
        voice_template="elderly_sage",
        output_path="output/example4_elderly_sage.wav",
    )

    if result4["success"]:
        print(f"   ✅ Success! Output: {result4['output_path']}")
        print(f"   Duration: {result4['audio_duration']:.2f} seconds")
    else:
        print(f"   ❌ Error: {result4['error']}")

    # Example 5: Generate speech in Hindi with mysterious narrator
    print(
        "\n8. Example 5: Generating Hindi speech with 'mysterious_narrator' template..."
    )
    text5 = "रात के अंधेरे में, एक रहस्यमय आवाज़ ने कहा..."
    result5 = app.generate_speech(
        text=text5,
        voice_template="mysterious_narrator",
        language="hindi",
        output_path="output/example5_mysterious_hindi.wav",
    )

    if result5["success"]:
        print(f"   ✅ Success! Output: {result5['output_path']}")
        print(f"   Duration: {result5['audio_duration']:.2f} seconds")
    else:
        print(f"   ❌ Error: {result5['error']}")

    print("\n" + "=" * 60)
    print("🎉 Basic usage example completed!")
    print("Check the 'output' directory for generated audio files.")
    print("You can play these files to hear the different voice styles.")


if __name__ == "__main__":
    main()
