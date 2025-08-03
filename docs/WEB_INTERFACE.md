# 🎙️ TTS Storytelling Web Interface

A modern web interface for the TTS Storytelling application, providing both Django and FastAPI implementations for testing the text-to-speech functionality in a browser.

## 🌟 Features

- **Dual Framework Support**: Both Django and FastAPI implementations
- **Modern UI**: Responsive design with beautiful gradients and animations
- **Real-time Status**: Live updates on TTS generation progress
- **Voice Templates**: Pre-defined voice descriptions for quick testing
- **Audio Playback**: Built-in audio player for generated speech
- **API Documentation**: Interactive API docs (FastAPI) and browsable API (Django)
- **Background Processing**: Non-blocking TTS generation
- **Error Handling**: Comprehensive error reporting and validation

## 🚀 Quick Start

### Option 1: Django Web Interface

```bash
# Navigate to web interface directory
cd web_interface

# Start Django server
python start_django.py
```

**Access Points:**
- 🌐 Web Interface: http://localhost:8000
- 📚 API Documentation: http://localhost:8000/api/
- 🔧 Admin Interface: http://localhost:8000/admin/ (admin/admin123)

### Option 2: FastAPI Web Interface

```bash
# Navigate to web interface directory
cd web_interface

# Start FastAPI server
python start_fastapi.py
```

**Access Points:**
- 🌐 Web Interface: http://localhost:8001
- 📚 API Documentation: http://localhost:8001/docs
- 📖 Alternative Docs: http://localhost:8001/redoc

## 🏗️ Architecture

### Django Implementation

```
web_interface/
├── django_app/
│   ├── settings.py      # Django configuration
│   ├── urls.py          # URL routing
│   └── wsgi.py          # WSGI application
├── tts_web/
│   ├── models.py        # Database models
│   ├── views.py         # API views and web interface
│   ├── serializers.py   # REST API serializers
│   └── urls.py          # App URL patterns
├── templates/
│   └── tts_web/
│       └── index.html   # Main web interface
├── static/              # Static files (CSS, JS)
├── media/               # Generated audio files
├── manage.py            # Django management
└── start_django.py      # Startup script
```

### FastAPI Implementation

```
web_interface/
├── fastapi_app/
│   └── main.py          # FastAPI application
├── media/               # Generated audio files
└── start_fastapi.py     # Startup script
```

## 🎯 API Endpoints

### Common Endpoints (Both Frameworks)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/info/` | Get API information and TTS availability |
| `POST` | `/api/generate/` | Start TTS generation |
| `GET` | `/api/generations/{id}/status/` | Get generation status |
| `GET` | `/api/generations/` | List all generations |
| `GET` | `/api/templates/` | List voice templates |
| `GET` | `/api/languages/` | Get supported languages |

### Request Format

```json
{
  "text": "Hello, this is a test message.",
  "voice_description": "A male speaker with deep, calm voice",
  "language": "english",
  "template_id": 1
}
```

### Response Format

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

## 🎨 Web Interface Features

### Voice Templates

The web interface includes pre-defined voice templates for quick testing:

1. **Narrator (Male)**: Deep, calm voice perfect for storytelling
2. **Storyteller (Female)**: Happy and expressive voice for children's stories
3. **Wise Elder**: Slow, wise voice for traditional tales
4. **Whisper**: Soft, intimate voice for secrets and mysteries

### Real-time Status Updates

- **Pending**: Generation request received
- **Processing**: TTS engine is generating speech
- **Completed**: Speech generated successfully
- **Failed**: Generation failed with error details

### Audio Playback

- Built-in HTML5 audio player
- Automatic playback when generation completes
- Download option for generated files
- Processing time and metadata display

## 🔧 Configuration

### Django Settings

Key settings in `django_app/settings.py`:

```python
# TTS Application settings
TTS_SETTINGS = {
    'MODEL_PATH': None,  # Will use default
    'DEVICE': None,  # Will auto-detect
    'OUTPUT_DIR': MEDIA_ROOT / 'tts_output',
    'MAX_TEXT_LENGTH': 1000,
    'SUPPORTED_LANGUAGES': [
        'hindi', 'bengali', 'tamil', 'telugu', 'marathi', 'gujarati',
        'kannada', 'malayalam', 'punjabi', 'urdu', 'english', 'assamese',
        'bodo', 'dogri', 'konkani', 'kashmiri', 'maithili', 'manipuri',
        'nepali', 'odia', 'sanskrit', 'santali', 'sindhi'
    ],
}
```

### FastAPI Settings

Configuration in `fastapi_app/main.py`:

```python
# TTS interface configuration
class TTSInterface:
    def __init__(self):
        self.tts_app = None
        self.voice_customizer = None
        self.generations = {}
        self._initialize_tts()
```

## 🛠️ Development

### Adding New Voice Templates

#### Django
```python
# In tts_web/models.py
template = VoiceTemplate.objects.create(
    name="New Template",
    description="Description of the voice",
    voice_description="A detailed voice description",
    language="english",
    is_active=True
)
```

#### FastAPI
```python
# In fastapi_app/main.py
VoiceTemplate(
    id=5,
    name="New Template",
    description="Description of the voice",
    voice_description="A detailed voice description",
    language="english",
    is_active=True
)
```

### Customizing the UI

The web interface uses modern CSS with:
- Gradient backgrounds
- Card-based layout
- Smooth animations
- Responsive design
- Loading spinners
- Status indicators

### Extending API Endpoints

Both frameworks support easy API extension:

#### Django
```python
@api_view(['GET'])
@permission_classes([AllowAny])
def custom_endpoint(request):
    return Response({'message': 'Custom endpoint'})
```

#### FastAPI
```python
@app.get("/api/custom/")
async def custom_endpoint():
    return {"message": "Custom endpoint"}
```

## 🔍 Troubleshooting

### Common Issues

1. **TTS Engine Not Available**
   - Check if `parler-tts` is installed
   - Verify model download
   - Check console for import errors

2. **Port Already in Use**
   - Django: Change port in `start_django.py`
   - FastAPI: Change port in `start_fastapi.py`

3. **Database Issues (Django)**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Static Files Not Loading**
   ```bash
   python manage.py collectstatic
   ```

### Debug Mode

#### Django
```python
# In django_app/settings.py
DEBUG = True
```

#### FastAPI
```python
# In fastapi_app/main.py
uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)
```

## 📊 Performance

### Optimization Tips

1. **Background Processing**: Both frameworks use background tasks
2. **File Cleanup**: Implement periodic cleanup of old audio files
3. **Caching**: Consider Redis for session storage
4. **Load Balancing**: Use multiple workers for high traffic

### Monitoring

- Check generation status via API
- Monitor processing times
- Track error rates
- Monitor disk usage for audio files

## 🔐 Security

### Production Considerations

1. **HTTPS**: Use SSL certificates
2. **Authentication**: Implement user authentication
3. **Rate Limiting**: Prevent abuse
4. **Input Validation**: Sanitize all inputs
5. **File Upload Limits**: Restrict file sizes

### Environment Variables

```bash
# Django
export DJANGO_SECRET_KEY="your-secret-key"
export DJANGO_DEBUG=False

# FastAPI
export FASTAPI_SECRET_KEY="your-secret-key"
```

## 📚 API Documentation

### Interactive Documentation

- **FastAPI**: Automatic OpenAPI documentation at `/docs`
- **Django**: Browsable API at `/api/`

### Testing API

```bash
# Test generation
curl -X POST "http://localhost:8001/api/generate/" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello world",
    "voice_description": "A male speaker",
    "language": "english"
  }'

# Check status
curl "http://localhost:8001/api/generations/gen_123/status/"
```

## 🎯 Use Cases

1. **Storytelling Applications**: Generate narrated stories
2. **Educational Content**: Create audio lessons
3. **Accessibility**: Convert text to speech for visually impaired
4. **Content Creation**: Generate audio for videos/podcasts
5. **Testing**: Validate TTS functionality

## 🚀 Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# For Django
CMD ["python", "web_interface/start_django.py"]

# For FastAPI
CMD ["python", "web_interface/start_fastapi.py"]
```

### Production Servers

- **Django**: Use Gunicorn + Nginx
- **FastAPI**: Use Uvicorn + Nginx
- **Database**: PostgreSQL for Django
- **File Storage**: Cloud storage for audio files

## 📈 Future Enhancements

1. **User Management**: User accounts and preferences
2. **Voice Cloning**: Upload voice samples for cloning
3. **Batch Processing**: Process multiple texts at once
4. **Advanced Analytics**: Usage statistics and insights
5. **Mobile App**: Native mobile applications
6. **Real-time Streaming**: WebSocket support for live audio

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the main project LICENSE file for details.

---

**🎙️ Happy TTS Storytelling!** 