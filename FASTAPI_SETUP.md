# TTS Storytelling - FastAPI Setup

This project includes both Django and FastAPI implementations, but FastAPI is preferred for its lightweight design, better performance, and excellent API documentation.

## 🚀 Quick Start

### Starting the FastAPI Server

Use the provided convenience script:

```bash
# PowerShell script (recommended)
.\start_tts_service.ps1

# OR using batch file
start_tts_service.bat
```

### Access Points

- **Web Interface**: http://localhost:3004
- **API Documentation**: http://localhost:3004/docs
- **Alternative Documentation**: http://localhost:3004/redoc

## 🔧 Manual Start

If you prefer to start the server manually:

```bash
cd web_interface
python start_fastapi.py
```

## 🌟 Why FastAPI?

FastAPI was chosen over Django for the following reasons:

1. **Performance**: FastAPI is built on Starlette and provides high performance
2. **Modern API**: Automatic OpenAPI documentation and validation
3. **Lightweight**: Fewer dependencies and faster startup time
4. **Async Support**: Built for asynchronous operations
5. **Type Safety**: Built-in type checking with Pydantic

## 📚 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/info/` | Get API information and TTS availability |
| `POST` | `/api/generate/` | Start TTS generation |
| `GET` | `/api/generations/{id}/status/` | Get generation status |
| `GET` | `/api/generations/` | List all generations |
| `GET` | `/api/templates/` | List voice templates |

## 📋 Request Example

```json
{
  "text": "Hello, this is a test message.",
  "voice_description": "A male speaker with deep, calm voice",
  "language": "english"
}
```

## 📊 Response Example

```json
{
  "id": "gen_1234567890_1234",
  "status": "completed",
  "message": "TTS generation completed",
  "output_file_url": "/media/tts_output/tts_output_1234567890.wav",
  "processing_time": 2.45,
  "created_at": "2024-01-15 10:30:00",
  "completed_at": "2024-01-15 10:30:02"
}
```