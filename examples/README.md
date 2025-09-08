# 🎯 TTS Storytelling Examples

This directory contains demonstration scripts and usage examples for the TTS Storytelling application.

## 📋 Available Examples

### 1. Hindi TTS Demonstration (`demo_hindi_tts.py`)

Demonstrates the automatic Hindi voice sample selection feature with language detection.

**Features demonstrated:**
- Automatic language detection for Hindi text
- Automatic selection of Hindi voice samples based on detected language  
- Fallback to English samples for English text
- Gender-based voice sample selection (male/female Hindi samples)
- Mixed language content handling

**Usage:**
```bash
python examples/demo_hindi_tts.py
```

**Test Cases:**
- Hindi text with male voice → `hindi_male_storyteller.wav`
- Hindi text with female voice → `hindi_female_storyteller.wav`
- English text with male voice → `male_sample_high_quality.wav`
- Mixed language content → Auto-detects primary language

---

### 2. Multi-Language Web Interface Demo (`demo_web_interface_multilang.py`)

Demonstrates the enhanced web interface with multi-language support and API testing.

**Features demonstrated:**
- Multi-language text processing (English/Hindi)
- Automatic language detection with confidence scoring
- Language-aware voice sample selection  
- Voice matching indicators
- Enhanced API responses with language information

**Prerequisites:**
1. Start the web server:
   ```bash
   cd web_interface/fastapi_app
   python main.py
   ```

2. Run the demo:
   ```bash
   python examples/demo_web_interface_multilang.py
   ```

**API Endpoints Tested:**
- `POST /generate-speech` - Multi-language TTS generation
- `GET /available-voices` - Voice catalog with language grouping

**Test Cases:**
- English text with confidence narrator voice
- Hindi text with Hindi female storyteller voice
- Mixed language content with automatic language detection

---

## 🚀 Running Examples

### Prerequisites
- TTS Storytelling application installed and configured
- Virtual environment activated:
  ```bash
  ./tools/activate_venv.ps1  # Windows PowerShell
  # or
  source tools/activate_venv.sh  # Linux/Mac
  ```

### For Hindi TTS Demo
```bash
# Run directly from project root
python examples/demo_hindi_tts.py
```

### For Web Interface Demo  
```bash
# Terminal 1: Start web server
cd web_interface/fastapi_app
python main.py

# Terminal 2: Run demo (from project root)
python examples/demo_web_interface_multilang.py

# Or test manually in browser
# Open: http://localhost:8000
```

## 📊 Expected Outputs

### Hindi TTS Demo Output:
```
🎯 Hindi TTS Demonstration Script
==================================================
📝 Test Case 1: Hindi text with male voice
   ✅ SUCCESS: Generation completed in 2.34s
   🌐 Detected Language: hi (confidence: 0.945)
   🎯 PASSED: Language detection matches expectation
```

### Web Interface Demo Output:
```
🌐 Multi-Language Web Interface API Demo  
==================================================
📝 Test Case 1: English Text with Male Voice
   ✅ SUCCESS: API responded with status 200
   🌐 Language Detection:
      - Primary Language: en
      - Confidence: 0.987
   🎧 Voice Selection:
      - Sample Used: English Voice
```

## 🔍 Voice Sample Verification

Both demos verify that required voice sample files exist:
- `media/voice_samples/hindi_male_storyteller.wav`
- `media/voice_samples/hindi_female_storyteller.wav`  
- `media/voice_samples/male_sample_high_quality.wav`
- `media/voice_samples/female_sample_high_quality.wav`

## ⚠️ Troubleshooting

### Common Issues:
1. **Import errors**: Make sure you're running from project root
2. **Missing voice samples**: Check `media/voice_samples/` directory
3. **Web API errors**: Ensure web server is running on localhost:8000
4. **Unicode errors**: Use UTF-8 compatible terminal for Hindi text

### Debug Mode:
Add `--debug` flag to see detailed output:
```bash
python examples/demo_hindi_tts.py --debug
```

---

**📝 Note**: These examples demonstrate the core multi-language capabilities of the TTS system. For additional usage patterns, refer to the test suite in `tests/` directory.
