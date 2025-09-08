# 🎙️ TTS Storytelling

A high-quality Text-to-Speech (TTS) system powered by Coqui XTTS with Python 3.10, featuring multi-language support (English/Hindi), advanced voice customization, and comprehensive audio quality analysis.

## 🌟 Current Status

- **Core TTS Generation**: ✅ **FULLY IMPLEMENTED** - All acceptance criteria met (7/7 tests passing in 4:44 minutes)
- **XTTS-Only Architecture**: High-quality neural TTS with voice cloning - all fallback engines removed for streamlined performance
- **Multi-Language Support**: ✅ **English & Hindi** with automatic language detection and native voice samples
- **Audio Quality**: Advanced quality metrics (SNR, spectral clarity, naturalness scoring) with >15dB SNR consistently delivered
- **Voice Customization**: Natural language voice description processing with gender/age/style/emotion extraction
- **Text Validation**: 1-1000 character limits with comprehensive input validation and clear error messages
- **FastAPI Interface**: Complete REST API with interactive web UI (8 endpoints including testing interface)
- **Performance**: Generation within 5-second target consistently achieved with deterministic behavior
- **Code Quality**: Perfect 10.0/10 pylint scores across all core modules
- **Development Status**: US-001 COMPLETE with enhanced features - Production ready

## 🚀 Quick Start (Windows)

```powershell
# From project root
./venv/Scripts/Activate.ps1; pip install -r requirements.txt; python -m uvicorn web_interface.fastapi_app.main:app --reload --host 0.0.0.0 --port 8000
```

### 🌐 Access the Service

- API Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📋 API Overview

Complete REST API with interactive web interface:

| Method | Endpoint | Status | Description |
|--------|----------|--------|-------------|
| GET | `/` | ✅ Working | Interactive web interface with live TTS testing |
| POST | `/generate-speech` | ✅ Working | Generate audio from text with voice customization |
| GET | `/available-voices` | ✅ Working | List available voice configurations (English/Hindi) |
| GET | `/health` | ✅ Working | System health and component status |
| GET | `/performance-metrics` | ✅ Working | Real-time performance monitoring |
| GET | `/audio/{filename}` | ✅ Working | Serve generated audio files |
| GET | `/api` | ✅ Working | API information and endpoint listing |
| GET | `/ui` | ✅ Working | Testing interface for API endpoints |

### Enhanced Request Example:

```json
{
  "text": "Hello, this is a test message with voice customization.",
  "voice_description": "confident male narrator",
  "language": "en",
  "speed": 1.0,
  "output_format": "wav"
}
```

### Multi-Language Support:
- **English**: `"text": "Hello, how are you?"`
- **Hindi**: `"text": "नमस्ते, आप कैसे हैं?"`
- **Auto-Detection**: Language automatically detected with confidence scoring

## 🛠️ Project Structure (key paths)

```
text_to_speech/
├── src/tts_storytelling/           # Core TTS application (10.0/10 pylint score)
│   ├── core/                       # XTTS engine, voice customization, language detection
│   │   ├── tts_engine.py          # XTTS-only TTS engine with voice cloning
│   │   ├── voice_customizer.py    # Natural language voice description parser
│   │   ├── language_detection.py  # Multi-language detection (English/Hindi)
│   │   └── audio_processor.py     # Audio quality analysis and enhancement
│   ├── ml_capabilities/           # Advanced ML features (voice synthesis, style transfer)
│   ├── performance/               # Performance monitoring and optimization
│   ├── security/                  # Input validation and security components
│   └── main.py                    # Main application orchestrator
├── web_interface/fastapi_app/     # REST API with interactive web UI (10.0/10 pylint)
│   └── main.py                    # 8 endpoints including testing interface
├── media/voice_samples/           # Native voice samples (English/Hindi)
│   ├── hindi_male_storyteller.wav
│   ├── hindi_female_storyteller.wav
│   └── *_sample_high_quality.wav
├── tests/                         # Comprehensive test suite (US-001 100% pass)
│   ├── unit/                      # Core functionality tests
│   ├── integration/               # Cross-component integration tests
│   └── e2e/                       # End-to-end API validation
└── docs/                          # Technical documentation and specifications
```

## 📚 Documentation

- Project rules: `docs/ttsrules.md`
- Technical design: `docs/TECHNICAL_DESIGN.md`
- Current status: All US-001 acceptance criteria tests passing (7/7)

## 🔧 Requirements

- **Python 3.10.11** (tested and verified)
- **Core TTS**: Coqui TTS (XTTS) - high-quality neural TTS with voice cloning
- **Audio Processing**: NumPy, Librosa, SciPy, soundfile for quality analysis
- **Web Interface**: FastAPI, Uvicorn with interactive UI and API documentation  
- **ML Framework**: PyTorch 2.6+ with automatic CPU/CUDA detection
- **Multi-Language**: Built-in language detection for English/Hindi support
- **Quality Tools**: Pylint, Black, Pytest for 10.0/10 code quality standards

## 🧪 Run Tests (from project root)

```powershell
./venv/Scripts/Activate.ps1; pip install -r requirements.txt; python tests/run_all_tests.py
```

## 🧪 Testing

### Current Test Status ✅
- **US-001 Acceptance Criteria**: ✅ All 7 tests passing (100% success) 
- **Performance**: Generation consistently under 5-second target
- **Quality**: Audio SNR >15dB with comprehensive quality metrics
- **Multi-Language**: English/Hindi text processing and voice selection
- **Code Quality**: Perfect 10.0/10 pylint scores across all core modules
- **API Endpoints**: All 8 REST endpoints functional with E2E validation

### Test Execution Times (Latest Run)
- **US-001 Acceptance Suite**: 284.77 seconds (4:44 minutes) - Full quality validation
- **Individual Test Performance**: <5 seconds per generation (meets acceptance criteria)
- **Quality Analysis**: Real-time audio quality metrics calculation
- **Language Detection**: Automatic detection with confidence scoring

### Run Tests
```powershell
# Activate virtual environment first
./venv/Scripts/Activate.ps1

# Run core acceptance criteria tests (recommended first)
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py -v

# Run specific test categories
python -m pytest tests/unit/test_core_tts_functionality.py -v  # Core TTS
python -m pytest tests/unit/test_language_detection.py -v    # Multi-language
python -m pytest tests/e2e/ -v                              # API endpoints

# Full test suite (comprehensive validation)
python -m pytest tests/unit/ -v
```

## 📄 License

MIT License (see `LICENSE`).

## ✨ Key Features

### 🎭 Voice Customization
- **Natural Language Processing**: Describe voices in plain English ("confident male narrator", "warm female storyteller")
- **Multi-Language Native Voices**: Dedicated Hindi voice samples with proper pronunciation
- **Advanced Parameter Mapping**: Gender, age, emotion, style extraction with confidence scoring
- **Voice Cloning Support**: XTTS-powered voice cloning with reference audio samples

### 🌐 Language Intelligence
- **Automatic Detection**: Real-time language detection for English/Hindi text
- **Mixed Language Support**: Handles multilingual text with confidence scoring
- **Smart Voice Matching**: Automatically selects appropriate voice samples based on detected language
- **Unicode Support**: Full Unicode support for Hindi Devanagari script

### 📊 Audio Quality Analysis
- **Real-Time Metrics**: SNR, spectral clarity, naturalness scoring
- **Quality Assurance**: Automated quality validation with configurable thresholds  
- **Audio Enhancement**: Noise reduction, normalization, format optimization
- **Performance Monitoring**: Generation time tracking and optimization

### 🔧 Developer Experience
- **Perfect Code Quality**: 10.0/10 pylint scores across all core modules
- **Interactive Testing**: Built-in web UI for real-time API testing
- **Comprehensive Logging**: Detailed logging with component-specific log files
- **Deterministic Generation**: Consistent results for testing and validation

---

**🎙️ TTS Storytelling - Production-ready neural TTS with advanced multi-language capabilities!**