# 🎙️ TTS Storytelling

An advanced Text-to-Speech (TTS) system with Python 3.8-3.10 that leverages multiple TTS engines (Coqui TTS, gTTS, pyttsx3) and provides a FastAPI web interface.

## 🌟 Features

- **Multi-Engine TTS System**: Combines Coqui TTS, gTTS, and pyttsx3 with automatic fallback
- **Voice Customization**: Detailed control over voice characteristics
- **Language Detection**: Support for English, Hindi, and mixed languages
- **Audio Processing**: Quality metrics and enhancement with Librosa and NumPy
- **Modern Web Interface**: FastAPI with interactive API documentation
- **Real-time Status Updates**: Live feedback on TTS generation progress
- **Background Processing**: Non-blocking API design

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/text_to_speech.git
cd text_to_speech

# Set up virtual environment (Windows)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI web interface
.\start_tts_service.ps1
```

### 🌐 Access the Service

- **Web Interface**: http://localhost:3004
- **API Documentation**: http://localhost:3004/docs
- **Alternative API Docs**: http://localhost:3004/redoc

## 🛠️ Project Structure

```
text_to_speech/
├── src/                        # Core TTS functionality
│   └── tts_storytelling/
│       ├── core/
│       │   ├── tts_engine.py   # Multi-engine TTS system
│       │   ├── audio_processor.py  # Audio analysis & quality metrics
│       │   └── voice_customizer.py  # Voice customization
│       └── main.py            # Main application entry point
├── web_interface/             # Web interface implementation
│   ├── fastapi_app/           # FastAPI implementation
│   │   └── main.py            # FastAPI application
│   ├── media/                 # Generated audio files
│   └── start_fastapi.py       # FastAPI startup script
├── tests/                     # Test suite
├── start_tts_service.ps1      # PowerShell startup script
└── start_tts_service.bat      # Batch file startup script
```

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/info/` | Get API information and TTS availability |
| `POST` | `/api/generate/` | Start TTS generation |
| `GET` | `/api/generations/{id}/status/` | Get generation status |
| `GET` | `/api/generations/` | List all generations |
| `GET` | `/api/templates/` | List voice templates |

### Example Request

```json
{
  "text": "Hello, this is a test message.",
  "voice_description": "A male speaker with deep, calm voice",
  "language": "english"
}
```

## 🧩 Supported Languages

- English
- Hindi
- Bengali
- Tamil
- Telugu
- Marathi
- Gujarati
- Kannada
- Malayalam
- Punjabi
- Urdu
- And many more!

## 📚 Documentation

- See [FASTAPI_SETUP.md](FASTAPI_SETUP.md) for detailed FastAPI setup instructions

## 🔧 Requirements

- Python 3.8-3.10
- FastAPI
- Uvicorn
- NumPy
- Librosa
- Coqui TTS (optional)
- gTTS
- pyttsx3
- soundfile

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**🎙️ Happy TTS Storytelling!**