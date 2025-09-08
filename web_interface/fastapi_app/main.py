"""
FastAPI Web Interface for TTS Storytelling Application

Provides REST API endpoints for text-to-speech generation, voice management,
and system monitoring. Integrates with the refactored core TTS application.

Key endpoints:
- POST /generate-speech: Generate audio from text
- GET /available-voices: List available voice configurations
- GET /health: Health check and system status
- GET /performance-metrics: System performance data

References:
- src/tts_storytelling/main.py: Core TTS application
- USER_STORIES.md US-001: Basic Speech Generation
"""

# CRITICAL: Apply PyTorch compatibility fix BEFORE any imports
# pylint: disable=wrong-import-position,wrong-import-order

# Add project root to Python path for module imports
import sys
import os
# Get the project root (go up 2 levels from web_interface/fastapi_app/main.py)
current_dir = os.path.dirname(__file__)
project_root = os.path.dirname(os.path.dirname(current_dir))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.tts_storytelling.utils.pytorch_utils import apply_pytorch_2_6_compatibility_fix
apply_pytorch_2_6_compatibility_fix()

# Standard library imports
import asyncio
import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

# Third-party imports
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel, Field, validator  # pylint: disable=no-name-in-module

# First-party imports
from src.tts_storytelling.main import TTSStorytellingApp, TTSException, TTSValidationError  # pylint: disable=ungrouped-imports


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize TTS application manager
TTS_MANAGER = None

@asynccontextmanager
async def lifespan(fastapi_app: FastAPI):  # pylint: disable=unused-argument,redefined-outer-name
    """Application lifespan context manager for startup and shutdown events."""
    # Startup
    logger.info("🚀 Starting TTS Storytelling API...")
    try:
        # Initialize TTS application
        global TTS_MANAGER  # pylint: disable=global-statement
        TTS_MANAGER = TTSAppManager()
        TTS_MANAGER.get_tts_app()  # Initialize the app
        logger.info("✅ TTS Storytelling API startup complete")

        yield  # Application runs here
    except Exception as error:
        logger.error("❌ Failed to start TTS API: %s", error)
        raise
    finally:
        # Shutdown
        logger.info("🛑 Shutting down TTS Storytelling API...")

        # Cleanup any resources if needed
        if TTS_MANAGER:
            TTS_MANAGER.cleanup()

        logger.info("✅ TTS Storytelling API shutdown complete")

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="TTS Storytelling API",
    description="Text-to-Speech generation API with voice customization",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware for web interface
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TTSAppManager:
    """Singleton manager for TTS application instance."""

    _instance = None
    _tts_app = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_tts_app(self):
        """Get or create TTS application instance."""
        if self._tts_app is None:
            logger.info("Initializing TTS Storytelling App...")
            try:
                self._tts_app = TTSStorytellingApp()
                logger.info("✅ TTS App initialized successfully")
            except Exception as error:
                logger.error("❌ Failed to initialize TTS App: %s", error)
                raise
        return self._tts_app

    def cleanup(self):
        """Cleanup TTS application resources."""
        if self._tts_app:
            # Add any cleanup logic for the TTS app here if needed
            self._tts_app = None

def get_tts_app():
    """Get or create TTS application instance."""
    global TTS_MANAGER  # pylint: disable=global-statement
    if TTS_MANAGER is None:
        TTS_MANAGER = TTSAppManager()
    return TTS_MANAGER.get_tts_app()

# Create output directory for generated audio files
# Get the project root directory (two levels up from this file)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO_OUTPUT_DIR = os.path.join(PROJECT_ROOT, "media", "audio")
os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)

# Pydantic models for API requests and responses

class TTSRequest(BaseModel):  # pylint: disable=too-few-public-methods
    """Request model for TTS generation."""
    text: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Text to convert to speech"
    )
    voice_description: str = Field(
        default="default",
        description="Voice characteristics description"
    )
    language: str = Field(default="en", description="Language code")
    output_format: str = Field(default="wav", description="Audio output format")
    speed: float = Field(default=1.0, ge=0.1, le=2.0, description="Speech speed multiplier")

    @validator('text')
    def text_must_not_be_empty(cls, value):  # pylint: disable=no-self-argument
        """Validate that text is not empty or whitespace."""
        if not value.strip():
            raise ValueError('Text cannot be empty or only whitespace')
        return value

class LanguageDetectionInfo(BaseModel):  # pylint: disable=too-few-public-methods
    """Language detection information in API response."""
    primary_language: str
    language_type: str  # 'pure', 'mixed', 'ambiguous'
    confidence: float
    detected_languages: List[str]
    confidence_scores: Dict[str, float]
    manual_override_suggested: bool = False

class TTSResponse(BaseModel):  # pylint: disable=too-few-public-methods
    """Response model for TTS generation."""
    success: bool
    text: str
    voice_description: str
    processing_time: float
    audio_size: int
    audio_format: str
    audio_file: str
    audio_url: str
    message: str
    voice_characteristics: Optional[Dict[str, Any]] = None
    language_detection: Optional[LanguageDetectionInfo] = None

class HealthResponse(BaseModel):  # pylint: disable=too-few-public-methods
    """Response model for health check."""
    status: str
    message: str
    version: str
    timestamp: float
    system_info: Dict[str, Any]
    components: Dict[str, Any]
    text_limits: Dict[str, Any]

class VoiceInfo(BaseModel):  # pylint: disable=too-few-public-methods
    """Voice configuration information."""
    id: str
    name: str
    description: str
    language: str
    gender: str
    age_group: str
    style: str
    sample_available: bool

class VoicesResponse(BaseModel):  # pylint: disable=too-few-public-methods
    """Response model for available voices."""
    voices: List[VoiceInfo]
    total: int  # Changed from total_count to match test expectations
    message: str
    supported_languages: List[str]
    supported_formats: List[str]

class PerformanceMetrics(BaseModel):  # pylint: disable=too-few-public-methods
    """Performance metrics response."""
    memory_used: float
    memory_total: float
    cpu_percent: float
    cache_hit_rate: float
    cache_items: int
    total_generations: int
    avg_processing_time: float
    success_rate: float
    timestamp: float

# API Endpoints

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint - serves web interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>TTS Storytelling API</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
            .container { max-width: 1000px; margin: 0 auto; background: white; border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); overflow: hidden; }
            .header { background: #4a5568; color: white; padding: 30px; text-align: center; }
            .content { padding: 30px; }
            h1 { margin: 0; font-size: 2.5em; }
            .subtitle { margin: 10px 0 0 0; opacity: 0.9; }
            .section { margin: 25px 0; padding: 20px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #667eea; }
            .endpoint { background: #e9ecef; padding: 12px 15px; margin: 8px 0; border-radius: 6px; font-family: 'Courier New', monospace; }
            .method { font-weight: bold; color: #2d3748; }
            .status { color: #38a169; font-weight: bold; font-size: 1.1em; }
            .nav-links { display: flex; gap: 20px; margin: 20px 0; flex-wrap: wrap; }
            .nav-link { padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 6px; transition: all 0.2s; }
            .nav-link:hover { background: #5a6fd8; transform: translateY(-1px); }
            .tts-form { background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .form-group { margin: 15px 0; }
            .form-group label { display: block; margin-bottom: 5px; font-weight: 600; color: #2d3748; }
            .form-group input, .form-group textarea, .form-group select { width: 100%; padding: 10px; border: 2px solid #e2e8f0; border-radius: 6px; font-size: 16px; }
            .form-group input:focus, .form-group textarea:focus, .form-group select:focus { outline: none; border-color: #667eea; }
            .btn { padding: 12px 30px; background: #667eea; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; transition: all 0.2s; }
            .btn:hover { background: #5a6fd8; transform: translateY(-1px); }
            .result { margin: 20px 0; padding: 20px; border-radius: 8px; }
            .result.success { background: #c6f6d5; border: 2px solid #38a169; color: #22543d; }
            .result.error { background: #fed7d7; border: 2px solid #e53e3e; color: #822727; }
            .audio-player { margin: 15px 0; }
            .language-info { background: #e6f7ff; border: 1px solid #91d5ff; border-radius: 6px; padding: 12px; margin: 10px 0; }
            .language-badge { display: inline-block; background: #1890ff; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; margin: 2px; }
            .confidence-bar { width: 100%; height: 8px; background: #f0f0f0; border-radius: 4px; overflow: hidden; margin: 5px 0; }
            .confidence-fill { height: 100%; background: linear-gradient(90deg, #ff4d4f 0%, #fadb14 50%, #52c41a 100%); transition: width 0.3s ease; }
            .voice-match { background: #f6ffed; border: 1px solid #b7eb8f; color: #389e0d; padding: 8px; border-radius: 4px; margin: 5px 0; }
            .language-details { font-size: 0.9em; margin: 10px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎙️ TTS Storytelling API</h1>
                <p class="subtitle">Advanced Multi-Language Text-to-Speech with Voice Customization</p>
                <p class="subtitle">🌐 Supports English & Hindi | 🎧 Auto Language Detection</p>
                <p class="status">🟢 Status: Online</p>
            </div>

            <div class="content">
                <div class="nav-links">
                    <a href="/docs" class="nav-link">📚 API Documentation</a>
                    <a href="/redoc" class="nav-link">📖 ReDoc</a>
                    <a href="/health" class="nav-link">💗 Health Check</a>
                    <a href="/available-voices" class="nav-link">🎵 Available Voices</a>
                </div>

                <div class="section">
                    <h2>🎯 Quick TTS Generation</h2>
                    <div class="tts-form">
                        <div class="form-group">
                            <label for="text-input">🌐 Text to Convert (1-1000 characters)</label>
                            <textarea id="text-input" rows="4" placeholder="Enter your text here... Hindi text supported: कृपया यहाँ अपना पाठ लिखें" maxlength="1000"></textarea>
                            <small>Characters: <span id="char-count">0</span>/1000 | 🌐 Auto-detects English/Hindi</small>
                        </div>
                        <div class="form-group">
                            <label for="voice-select">🎧 Voice Selection (Auto-matches language)</label>
                            <select id="voice-select">
                                <option value="default">Default Voice</option>
                                <optgroup label="🇺🇸 English Voices">
                                    <option value="confident male narrator">Confident Male Narrator</option>
                                    <option value="warm female storyteller">Warm Female Storyteller</option>
                                    <option value="energetic young speaker">Energetic Young Speaker</option>
                                    <option value="calm professional voice">Calm Professional Voice</option>
                                </optgroup>
                                <optgroup label="🇮🇳 Hindi Voices (हिन्दी आवाज़ें)">
                                    <option value="hindi male storyteller">Hindi Male Storyteller (हिन्दी पुरुष कहानीकार)</option>
                                    <option value="hindi female storyteller">Hindi Female Storyteller (हिन्दी महिला कहानीकार)</option>
                                    <option value="hindi male narrator">Hindi Male Narrator (हिन्दी पुरुष वाचक)</option>
                                    <option value="hindi female narrator">Hindi Female Narrator (हिन्दी महिला वाचक)</option>
                                </optgroup>
                            </select>
                            <small>🧪 Auto-selects appropriate voice based on detected language</small>
                        </div>
                        <div class="form-group">
                            <label for="speed-input">Speech Speed</label>
                            <input type="range" id="speed-input" min="0.1" max="2.0" step="0.1" value="1.0">
                            <small>Speed: <span id="speed-value">1.0</span>x</small>
                        </div>
                        <button onclick="generateSpeech()" class="btn">🎤 Generate Speech</button>
                    </div>
                    <div id="result-container"></div>
                </div>

                <div class="section">
                    <h2>🔗 API Endpoints</h2>
                    <div class="endpoint"><span class="method">POST</span> /generate-speech - Generate TTS audio from text</div>
                    <div class="endpoint"><span class="method">GET</span> /available-voices - List available voice configurations</div>
                    <div class="endpoint"><span class="method">GET</span> /health - System health and status</div>
                    <div class="endpoint"><span class="method">GET</span> /performance-metrics - Performance monitoring</div>
                    <div class="endpoint"><span class="method">GET</span> /audio/{filename} - Serve generated audio files</div>
                </div>
            </div>
        </div>

        <script>
            // Update character count
            document.getElementById('text-input').addEventListener('input', function() {
                const count = this.value.length;
                document.getElementById('char-count').textContent = count;
            });

            // Update speed display
            document.getElementById('speed-input').addEventListener('input', function() {
                document.getElementById('speed-value').textContent = this.value;
            });

            async function generateSpeech() {
                const text = document.getElementById('text-input').value;
                const voice = document.getElementById('voice-select').value;
                const speed = parseFloat(document.getElementById('speed-input').value);
                const resultContainer = document.getElementById('result-container');

                if (!text.trim()) {
                    showResult('Please enter some text to convert', 'error');
                    return;
                }

                // Show loading state
                showResult('🔄 Generating speech, please wait...', 'info');

                try {
                    const response = await fetch('/generate-speech', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            text: text,
                            voice_description: voice,
                            speed: speed,
                            output_format: 'wav'
                        })
                    });

                    const result = await response.json();

                    if (response.ok && result.success) {
                        let languageInfo = '';
                        if (result.language_detection) {
                            const ld = result.language_detection;
                            const langName = ld.primary_language === 'hi' ? 'Hindi (हिन्दी)' : 'English';
                            const confidencePercent = (ld.confidence * 100).toFixed(1);
                            const confidenceColor = ld.confidence > 0.8 ? '#52c41a' : ld.confidence > 0.6 ? '#fadb14' : '#ff4d4f';
                            
                            languageInfo = `
                            <div class="language-info">
                                <h4>🌐 Language Detection Results</h4>
                                <div class="language-details">
                                    <strong>Detected Language:</strong> <span class="language-badge">${langName}</span>
                                    <strong>Type:</strong> ${ld.language_type.charAt(0).toUpperCase() + ld.language_type.slice(1)}
                                </div>
                                <div class="language-details">
                                    <strong>Confidence:</strong> ${confidencePercent}%
                                    <div class="confidence-bar">
                                        <div class="confidence-fill" style="width: ${confidencePercent}%; background-color: ${confidenceColor};"></div>
                                    </div>
                                </div>
                                ${ld.detected_languages.length > 1 ? `<div class="language-details"><strong>All Languages:</strong> ${ld.detected_languages.join(', ')}</div>` : ''}
                            </div>`;
                        }
                        
                        let voiceInfo = '';
                        if (result.voice_characteristics && result.voice_characteristics.selected_voice_sample) {
                            const isHindi = result.voice_characteristics.selected_voice_sample.includes('hindi');
                            const matchStatus = result.voice_characteristics.language_matched ? '✅ Language Matched' : '⚠️ Using Fallback';
                            voiceInfo = `
                            <div class="voice-match">
                                <strong>🎧 Voice Sample:</strong> ${isHindi ? 'Hindi Native Voice' : 'English Voice'} | ${matchStatus}
                            </div>`;
                        }
                        
                        showResult(
                            `<h3>✅ Speech Generated Successfully!</h3>
                            ${languageInfo}
                            ${voiceInfo}
                            <div class="audio-player">
                                <audio controls style="width: 100%;">
                                    <source src="${result.audio_url}" type="audio/wav">
                                    Your browser does not support audio playback.
                                </audio>
                            </div>
                            <p><strong>Processing Time:</strong> ${result.processing_time.toFixed(2)}s</p>
                            <p><strong>Audio Size:</strong> ${(result.audio_size / 1024).toFixed(1)} KB</p>
                            <p><strong>Voice:</strong> ${result.voice_description}</p>
                            <p><a href="${result.audio_url}" download="${result.audio_file}" class="nav-link" style="display: inline-block; margin-top: 10px;">📥 Download Audio</a></p>`,
                            'success'
                        );
                    } else {
                        showResult(`❌ Generation failed: ${result.message || 'Unknown error'}`, 'error');
                    }
                } catch (error) {
                    showResult(`❌ Network error: ${error.message}`, 'error');
                }
            }

            function showResult(content, type) {
                const container = document.getElementById('result-container');
                container.innerHTML = `<div class="result ${type}">${content}</div>`;
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        tts = get_tts_app()

        # Get system information
        system_info = {
            "python_version": "3.10+",
            "audio_output_dir": AUDIO_OUTPUT_DIR,
            "tts_engine_available": tts.xtts_engine is not None,
        }

        return HealthResponse(
            status="healthy",
            message="TTS Storytelling API is running",
            version="1.0.0",
            timestamp=time.time(),
            system_info=system_info,
            components={
                "tts_engine": tts.xtts_engine is not None,
                "voice_customizer": True,
                "audio_processor": True
            },
            text_limits={"min_length": 1, "max_length": 1000}
        )
    except Exception as error:
        logger.error("Health check failed: %s", error)
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(error)}") from error

@app.post("/generate-speech", response_model=TTSResponse)
async def generate_speech(  # pylint: disable=too-many-locals,too-many-statements
    request: TTSRequest, background_tasks: BackgroundTasks
):
    """Generate speech from text using TTS engine."""
    start_time = time.time()

    try:
        # Get TTS application
        tts = get_tts_app()

        # Generate unique filename
        audio_filename = f"tts_{uuid.uuid4().hex[:8]}_{int(time.time())}.{request.output_format}"
        audio_filepath = os.path.join(AUDIO_OUTPUT_DIR, audio_filename)

        logger.info("Generating speech for text: '%s...' with voice: %s",
                   request.text[:50], request.voice_description)

        # Generate speech using the refactored TTS app
        result = tts.generate_speech(
            text=request.text,
            voice_description=request.voice_description,
            output_path=audio_filepath,
            speed=request.speed
        )

        if not result.get("success", False):
            error_msg = result.get("error", "Unknown generation error")
            logger.error("TTS generation failed: %s", error_msg)
            raise HTTPException(status_code=500, detail=f"Speech generation failed: {error_msg}")

        # Verify the audio file was created
        if not os.path.exists(audio_filepath):
            logger.error("Audio file not created at: %s", audio_filepath)
            raise HTTPException(status_code=500, detail="Audio file generation failed")

        # Get file size
        audio_size = os.path.getsize(audio_filepath)
        processing_time = time.time() - start_time

        # Schedule cleanup after 1 hour
        background_tasks.add_task(cleanup_audio_file, audio_filepath, delay=3600)

        # Create audio URL
        audio_url = f"/audio/{audio_filename}"

        logger.info("✅ Speech generated successfully: %s (%s bytes, %.2fs)",
                   audio_filename, audio_size, processing_time)

        # Extract language detection results from TTS response
        language_detection_info = None
        if "language_detection" in result:
            lang_detection = result["language_detection"]
            language_detection_info = LanguageDetectionInfo(
                primary_language=lang_detection.get("primary_language", "en"),
                language_type=lang_detection.get("language_type", "pure"),
                confidence=lang_detection.get("confidence", 0.0),
                detected_languages=lang_detection.get("detected_languages", []),
                confidence_scores=lang_detection.get("confidence_scores", {}),
                manual_override_suggested=lang_detection.get("manual_override_suggested", False)
            )
            logger.info("🌐 Language detection: %s (confidence: %.3f)",
                       language_detection_info.primary_language,
                       language_detection_info.confidence)

        # Enhanced voice characteristics with language and sample info
        voice_characteristics = result.get("voice_characteristics", {})
        if not voice_characteristics:
            voice_characteristics = {
                "language": request.language,
                "speed": request.speed
            }
        # Add voice sample information if available
        voice_params = result.get("voice_params", {})
        if voice_params and voice_params.get("speaker_wav"):
            voice_characteristics["selected_voice_sample"] = voice_params.get("speaker_wav")
            voice_characteristics["language_matched"] = (
                voice_params.get("language", "en") ==
                (language_detection_info.primary_language if language_detection_info else "en")
            )
        else:
            # Fallback: infer voice sample from language detection and voice description
            if language_detection_info:
                lang = language_detection_info.primary_language
                gender = "female" if "female" in request.voice_description.lower() else "male"
                if lang == "hi":
                    voice_characteristics["selected_voice_sample"] = os.path.join(
                        PROJECT_ROOT, "media", "voice_samples", f"hindi_{gender}_storyteller.wav")
                else:
                    voice_characteristics["selected_voice_sample"] = os.path.join(
                        PROJECT_ROOT, "media", "voice_samples", f"{gender}_sample_high_quality.wav")
                voice_characteristics["language_matched"] = True
            else:
                voice_characteristics["selected_voice_sample"] = "unknown"
                voice_characteristics["language_matched"] = False

        return TTSResponse(
            success=True,
            text=request.text,
            voice_description=request.voice_description,
            processing_time=processing_time,
            audio_size=audio_size,
            audio_format=request.output_format,
            audio_file=audio_filename,
            audio_url=audio_url,
            message="Speech generated successfully",
            voice_characteristics=voice_characteristics,
            language_detection=language_detection_info
        )

    except TTSValidationError as error:
        logger.warning("TTS validation error: %s", error.message)
        raise HTTPException(status_code=422, detail=f"Validation error: {error.message}") from error

    except TTSException as error:
        logger.error("TTS error: %s", error.message)
        raise HTTPException(status_code=500, detail=f"TTS error: {error.message}") from error

    except Exception as error:
        logger.error("Unexpected error during speech generation: %s", error)
        raise HTTPException(
            status_code=500, detail=f"Internal server error: {str(error)}"
        ) from error

@app.get("/available-voices", response_model=VoicesResponse)
async def get_available_voices():
    """Get list of available voice configurations."""
    try:
        # Define available voice configurations
        # This should ideally come from the voice customizer, but we'll provide a default set
        voices = [
            VoiceInfo(
                id="default",
                name="Default Voice",
                description="Standard neutral voice",
                language="en",
                gender="neutral",
                age_group="adult",
                style="neutral",
                sample_available=False
            ),
            VoiceInfo(
                id="confident_male",
                name="Confident Male Narrator",
                description="Strong, confident male voice for storytelling",
                language="en",
                gender="male",
                age_group="adult",
                style="confident",
                sample_available=True
            ),
            VoiceInfo(
                id="warm_female",
                name="Warm Female Storyteller",
                description="Warm, friendly female voice for stories",
                language="en",
                gender="female",
                age_group="adult",
                style="warm",
                sample_available=True
            ),
            VoiceInfo(
                id="energetic_young",
                name="Energetic Young Speaker",
                description="High-energy voice for dynamic content",
                language="en",
                gender="neutral",
                age_group="young",
                style="energetic",
                sample_available=False
            ),
            VoiceInfo(
                id="calm_professional",
                name="Calm Professional Voice",
                description="Professional, clear voice for business content",
                language="en",
                gender="neutral",
                age_group="adult",
                style="professional",
                sample_available=False
            ),
            # Hindi Voice Options
            VoiceInfo(
                id="hindi_male_storyteller",
                name="Hindi Male Storyteller",
                description="Native Hindi male voice for storytelling and narration",
                language="hi",
                gender="male",
                age_group="adult",
                style="storyteller",
                sample_available=True
            ),
            VoiceInfo(
                id="hindi_female_storyteller",
                name="Hindi Female Storyteller",
                description="Native Hindi female voice for storytelling and narration",
                language="hi",
                gender="female",
                age_group="adult",
                style="storyteller",
                sample_available=True
            ),
            VoiceInfo(
                id="hindi_male_narrator",
                name="Hindi Male Narrator",
                description="Hindi male voice for general narration and reading",
                language="hi",
                gender="male",
                age_group="adult",
                style="narrator",
                sample_available=True
            ),
            VoiceInfo(
                id="hindi_female_narrator",
                name="Hindi Female Narrator",
                description="Hindi female voice for general narration and reading",
                language="hi",
                gender="female",
                age_group="adult",
                style="narrator",
                sample_available=True
            )
        ]

        return VoicesResponse(
            voices=voices,
            total=len(voices),
            message=f"Found {len(voices)} available voice configurations",
            supported_languages=["en", "hi", "en-hi"],
            supported_formats=["wav", "mp3", "ogg"]
        )

    except Exception as error:
        logger.error("Error getting available voices: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get available voices: {str(error)}"
        ) from error

@app.get("/audio/{filename}")
async def serve_audio_file(filename: str):
    """Serve generated audio files."""
    audio_path = os.path.join(AUDIO_OUTPUT_DIR, filename)

    # Security: Validate filename to prevent directory traversal
    if not filename or ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    if not os.path.exists(audio_path):
        raise HTTPException(status_code=404, detail="Audio file not found")

    return FileResponse(
        path=audio_path,
        media_type="audio/wav",
        filename=filename
    )

@app.get("/performance-metrics", response_model=PerformanceMetrics)
async def get_performance_metrics():
    """Get system performance metrics."""
    try:
        # This would normally collect real metrics, but for now we'll provide mock data
        # In a real implementation, you'd integrate with the monitoring components

        return PerformanceMetrics(
            memory_used=512.0,
            memory_total=2048.0,
            cpu_percent=45.2,
            cache_hit_rate=85.5,
            cache_items=150,
            total_generations=100,
            avg_processing_time=2.5,
            success_rate=98.5,
            timestamp=time.time()
        )

    except Exception as error:
        logger.error("Error getting performance metrics: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get performance metrics: {str(error)}"
        ) from error

@app.get("/api")
async def api_info():
    """API information endpoint."""
    return JSONResponse({
        "message": "TTS Storytelling API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "endpoints": [
            "/health",
            "/generate-speech",
            "/available-voices",
            "/performance-metrics",
            "/api",
            "/ui",
            "/audio/{filename}"
        ]
    })

@app.get("/ui", response_class=HTMLResponse)
async def ui_interface():
    """Testing UI interface endpoint."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>TTS Testing Interface</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }
            h1 { color: #333; }
            .test-section { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
            button { padding: 8px 16px; margin: 5px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
            .result { margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 4px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>TTS Testing Interface</h1>
            <div class="test-section">
                <h2>API Tests</h2>
                <button onclick="testHealth()">Test Health</button>
                <button onclick="testVoices()">Test Voices</button>
                <button onclick="testPerformance()">Test Performance</button>
                <div id="results" class="result"></div>
            </div>
        </div>
        <script>
            async function testHealth() {
                const response = await fetch('/health');
                const data = await response.json();
                document.getElementById('results').innerHTML = 'Health: ' + JSON.stringify(data, null, 2);
            }
            async function testVoices() {
                const response = await fetch('/available-voices');
                const data = await response.json();
                document.getElementById('results').innerHTML = 'Voices: ' + JSON.stringify(data, null, 2);
            }
            async function testPerformance() {
                const response = await fetch('/performance-metrics');
                const data = await response.json();
                document.getElementById('results').innerHTML = 'Performance: ' + JSON.stringify(data, null, 2);
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# Utility functions

def cleanup_audio_file(file_path: str, delay: int = 0):
    """Clean up generated audio file after specified delay."""
    import threading  # pylint: disable=import-outside-toplevel

    async def delayed_cleanup():
        if delay > 0:
            await asyncio.sleep(delay)
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info("Cleaned up audio file: %s", file_path)
        except OSError as error:
            logger.warning("Failed to cleanup audio file %s: %s", file_path, error)

    def threaded_cleanup():
        if delay > 0:
            time.sleep(delay)
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info("Cleaned up audio file: %s", file_path)
        except OSError as error:
            logger.warning("Failed to cleanup audio file %s: %s", file_path, error)

    # Handle both async and sync contexts for cleanup
    try:
        # Try to get the current event loop
        loop = asyncio.get_running_loop()
        loop.create_task(delayed_cleanup())
        logger.debug("Scheduled async cleanup for %s", file_path)
    except RuntimeError:
        # No event loop running, use threading for cleanup instead
        cleanup_thread = threading.Thread(target=threaded_cleanup, daemon=True)
        cleanup_thread.start()
        logger.debug("Scheduled threaded cleanup for %s", file_path)

# Note: Audio files are served directly via /audio/{filename} endpoint
# Static files can be served from media/ directory if needed

# Note: Startup and shutdown events are now handled by the lifespan context manager above

# Main entry point for development
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
