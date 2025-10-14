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
import threading
import time
import uuid
from contextlib import asynccontextmanager, suppress
from typing import Any, Dict, List, Optional

# Third-party imports
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel, Field, validator  # pylint: disable=no-name-in-module

# First-party imports
from src.tts_storytelling.main import TTSStorytellingApp, TTSException, TTSValidationError  # pylint: disable=ungrouped-imports

# Storytelling integration imports
from web_interface.storytelling_integration import (
    get_integration_manager,
    StorytellingIntegrationError
)
from web_interface.storytelling_api_models import (
    # Request models
    CreateStorySessionRequest,
    ConfigureStorySessionRequest,
    AddCharacterVoiceRequest,
    SetNarratorVoiceRequest,
    GenerateStoryRequest,
    EnhancedTTSRequest,

    # Response models
    CreateStorySessionResponse,
    ConfigureStorySessionResponse,
    AddCharacterVoiceResponse,
    SetNarratorVoiceResponse,
    GenerateStoryResponse,
    AvailablePresetsResponse,
    SessionStatusResponse,

    # Data models
    StorySessionInfo,
    StorySegmentInfo,
    StoryMetadata,
    StoryPresetsInfo
)


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize TTS application manager
TTS_MANAGER = None


def _suppress_windows_asyncio_errors():
    """
    Suppress harmless Windows asyncio ConnectionResetError.
    
    On Windows, when clients disconnect during file streaming (e.g., audio player
    seeking or browser canceling), asyncio raises ConnectionResetError. This is
    harmless and expected behavior but clutters logs. This function suppresses
    these errors.
    
    Reference: https://github.com/encode/uvicorn/issues/1252
    """
    if sys.platform == 'win32':
        # Suppress specific Windows asyncio errors
        asyncio_logger = logging.getLogger('asyncio')
        
        class ConnectionErrorFilter(logging.Filter):
            """Filter to suppress harmless connection errors."""
            
            def filter(self, record):
                # Suppress ConnectionResetError and ConnectionAbortedError
                if record.exc_info:
                    exc_type = record.exc_info[0]
                    if exc_type in (ConnectionResetError, ConnectionAbortedError):
                        # These errors occur when clients disconnect during streaming
                        # They're harmless and expected for audio/video streaming
                        return False
                
                # Log all other errors normally
                return True
        
        asyncio_logger.addFilter(ConnectionErrorFilter())
        logger.info("✅ Windows asyncio connection error suppression enabled")


@asynccontextmanager
async def lifespan(fastapi_app: FastAPI):  # pylint: disable=unused-argument,redefined-outer-name
    """Application lifespan context manager for startup and shutdown events."""
    # Startup
    logger.info("🚀 Starting TTS Storytelling API...")
    
    # Suppress harmless Windows asyncio connection errors
    _suppress_windows_asyncio_errors()
    
    try:
        # Initialize TTS application
        global TTS_MANAGER  # pylint: disable=global-statement
        TTS_MANAGER = TTSAppManager()
        tts_app = TTS_MANAGER.get_tts_app()  # Initialize the app

        # Initialize storytelling integration manager
        story_manager = get_integration_manager(logger)
        story_manager.set_tts_app(tts_app)
        logger.info("✅ Storytelling integration initialized")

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

# Removed global progress tracker - now using client-side progress estimation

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
                # Load configuration with validation pipeline enabled
                from src.tts_storytelling.utils.config_manager import (
                    ConfigurationManager
                )
                from dataclasses import asdict
                
                config_manager = ConfigurationManager(logger=logger)
                tts_config = config_manager.load_configuration()
                
                # Convert dataclass to dict for compatibility
                config_dict = asdict(tts_config)
                
                logger.info(
                    f"🔷 Loaded configuration with use_systematic_validation = "
                    f"{config_dict.get('use_systematic_validation', False)}"
                )
                
                self._tts_app = TTSStorytellingApp(config=config_dict)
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

# Verify audio directory is writable
try:
    test_file = os.path.join(AUDIO_OUTPUT_DIR, ".write_test")
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write("test")
    os.remove(test_file)
    logger.info("✅ Audio output directory verified: %s", AUDIO_OUTPUT_DIR)
except OSError as e:
    logger.error("❌ Audio output directory is not writable: %s - %s", AUDIO_OUTPUT_DIR, e)
    raise RuntimeError(f"Audio output directory not writable: {AUDIO_OUTPUT_DIR}") from e

# Pydantic models for API requests and responses

class TTSRequest(BaseModel):  # pylint: disable=too-few-public-methods
    """Request model for TTS generation."""
    text: str = Field(
        ...,
        min_length=1,
        max_length=50000,  # Extended for long story support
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
        <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
        <meta http-equiv="Pragma" content="no-cache">
        <meta http-equiv="Expires" content="0">
        <!-- Force browser refresh with timestamp -->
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
            .pause-btn { padding: 6px 12px; background: #10b981; color: white; border: none; border-radius: 4px; font-size: 13px; cursor: pointer; transition: all 0.2s; }
            .pause-btn:hover { background: #059669; transform: translateY(-1px); }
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
            /* Storytelling Mode Styles */
            .mode-tabs { display: flex; gap: 2px; margin-bottom: 20px; background: #f8f9fa; padding: 4px; border-radius: 8px; }
            .tab-btn { flex: 1; padding: 12px 20px; background: transparent; border: none; border-radius: 6px; cursor: pointer; font-weight: 600; color: #6c757d; transition: all 0.2s; }
            .tab-btn.active { background: #667eea; color: white; transform: translateY(-1px); }
            .tab-btn:hover:not(.active) { background: #e9ecef; color: #495057; }
            .mode-content { display: none; }
            .mode-content.active { display: block; }
            .form-row { display: flex; gap: 15px; }
            .half-width { flex: 1; }
            .storytelling-btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); font-size: 16px; font-weight: bold; }
            .storytelling-btn:hover { background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%); }
            .story-session { background: #e6f3ff; border: 2px solid #1890ff; border-radius: 8px; padding: 15px; margin: 15px 0; }
            .story-result { background: #f0f9ff; border: 2px solid #0369a1; padding: 20px; border-radius: 8px; margin: 15px 0; }
            .story-metadata { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 10px 0; font-size: 0.9em; }
            .story-segment { background: white; border: 1px solid #d1d5db; border-radius: 6px; padding: 10px; margin: 8px 0; }
            .character-badge { display: inline-block; background: #8b5cf6; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px; margin-right: 5px; }
            /* Progress Bar Styles */
            .progress-container { margin: 20px 0; }
            .progress-bar { width: 100%; height: 30px; background: #e9ecef; border-radius: 15px; overflow: hidden; box-shadow: inset 0 2px 4px rgba(0,0,0,0.1); }
            .progress-fill { height: 100%; background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 13px; }
            .progress-text { display: flex; justify-content: space-between; margin-top: 8px; font-size: 14px; color: #4a5568; }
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
                    <h2>🎭 TTS with Storytelling Customization</h2>

                    <!-- Mode Selection Tabs -->
                    <div class="mode-tabs">
                        <button class="tab-btn active" onclick="switchMode('basic')" id="basic-tab">🎤 Basic TTS</button>
                        <button class="tab-btn" onclick="switchMode('storytelling')" id="story-tab" style="cursor: pointer;">🎭 Storytelling Mode</button>
                    </div>


                    <!-- Basic TTS Form -->
                    <div id="basic-mode" class="mode-content active">
                        <div class="tts-form">
                            <div class="form-group">
                                <label for="text-input">🌐 Text to Convert (1-50000 characters)</label>
                                <textarea id="text-input" rows="4" placeholder="Enter your text here... Hindi text supported: कृपया यहाँ अपना पाठ लिखें" maxlength="50000"></textarea>
                                <div style="margin-top: 5px; display: flex; gap: 5px; flex-wrap: wrap;">
                                    <button type="button" onclick="insertPause('text-input', '||')" class="pause-btn" title="Short pause (0.5s)">⏸️ Short (0.5s)</button>
                                    <button type="button" onclick="insertPause('text-input', '|||')" class="pause-btn" title="Medium pause (1.0s)">⏸️ Medium (1s)</button>
                                    <button type="button" onclick="insertPause('text-input', '||||')" class="pause-btn" title="Long pause (2.0s)">⏸️ Long (2s)</button>
                                    <button type="button" onclick="insertCustomPause('text-input')" class="pause-btn" title="Custom pause duration">⏱️ Custom</button>
                                </div>
                                <small>Characters: <span id="char-count">0</span>/50000 | 🌐 Auto-detects English/Hindi | ⏸️ Use pause buttons to add breaks</small>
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
                    </div>

                    <!-- Storytelling Mode Form -->
                    <div id="storytelling-mode" class="mode-content">
                        <div id="preset-status" style="text-align: center; margin-bottom: 10px;">
                            <small style="color: #666;">🔄 Loading storytelling presets...</small>
                        </div>
                        <div class="tts-form">
                            <div class="form-group">
                                <label for="story-text">📖 Story Text (Enhanced for storytelling)</label>
                                <textarea id="story-text" rows="6" placeholder="Enter your story text here... Perfect for narratives, dialogue, and character voices!" maxlength="50000"></textarea>
                                <div style="margin-top: 5px; display: flex; gap: 5px; flex-wrap: wrap;">
                                    <button type="button" onclick="insertPause('story-text', '||')" class="pause-btn" title="Short pause (0.5s)">⏸️ Short (0.5s)</button>
                                    <button type="button" onclick="insertPause('story-text', '|||')" class="pause-btn" title="Medium pause (1.0s)">⏸️ Medium (1s)</button>
                                    <button type="button" onclick="insertPause('story-text', '||||')" class="pause-btn" title="Long pause (2.0s)">⏸️ Long (2s)</button>
                                    <button type="button" onclick="insertCustomPause('story-text')" class="pause-btn" title="Custom pause duration">⏱️ Custom</button>
                                </div>
                                <small>Characters: <span id="story-char-count">0</span>/50000 | ✨ Optimized for storytelling | ⏸️ Add pauses for dramatic effect</small>
                            </div>

                            <div class="form-row">
                                <div class="form-group half-width">
                                    <label for="genre-select">🎬 Story Genre</label>
                                    <select id="genre-select">
                                        <option value="">Select Genre...</option>
                                    </select>
                                </div>
                                <div class="form-group half-width">
                                    <label for="mood-select">🎭 Story Mood</label>
                                    <select id="mood-select">
                                        <option value="">Select Mood...</option>
                                    </select>
                                </div>
                            </div>

                            <div class="form-group">
                                <label for="character-name">🎭 Character Name (optional)</label>
                                <input type="text" id="character-name" placeholder="e.g., Hero, Narrator, Princess..." maxlength="50">
                                <small>Leave empty for narrator voice</small>
                            </div>

                            <div class="form-group">
                                <label for="story-speed">🎵 Storytelling Speed</label>
                                <input type="range" id="story-speed" min="0.5" max="1.8" step="0.1" value="1.0">
                                <small>Speed: <span id="story-speed-value">1.0</span>x | Perfect for storytelling</small>
                            </div>

                            <button onclick="generateStorytellingAudio()" class="btn storytelling-btn">🎭 Generate Story Audio</button>
                        </div>
                    </div>

                    <div id="result-container"></div>
                </div>

                <div class="section">
                    <h2>🔗 API Endpoints</h2>
                    <h3>🎤 Basic TTS</h3>
                    <div class="endpoint"><span class="method">POST</span> /generate-speech - Generate TTS audio from text</div>
                    <div class="endpoint"><span class="method">POST</span> /generate-speech-enhanced - Enhanced TTS with storytelling options</div>
                    <div class="endpoint"><span class="method">GET</span> /available-voices - List available voice configurations</div>

                    <h3>🎭 Storytelling Features</h3>
                    <div class="endpoint"><span class="method">POST</span> /storytelling/session/create - Create storytelling session</div>
                    <div class="endpoint"><span class="method">POST</span> /storytelling/session/configure - Configure genre, mood, language</div>
                    <div class="endpoint"><span class="method">POST</span> /storytelling/session/character/add - Add character voice</div>
                    <div class="endpoint"><span class="method">POST</span> /storytelling/session/narrator/set - Set narrator voice</div>
                    <div class="endpoint"><span class="method">POST</span> /storytelling/generate - Generate story audio</div>
                    <div class="endpoint"><span class="method">GET</span> /storytelling/presets - Available genres, moods, languages</div>
                    <div class="endpoint"><span class="method">GET</span> /storytelling/session/{id}/status - Session status</div>

                    <h3>🔧 System</h3>
                    <div class="endpoint"><span class="method">GET</span> /health - System health and status</div>
                    <div class="endpoint"><span class="method">GET</span> /performance-metrics - Performance monitoring</div>
                    <div class="endpoint"><span class="method">GET</span> /audio/{filename} - Serve generated audio files</div>
                </div>
            </div>
        </div>

        <script>
            // Load storytelling presets on page load with error handling
            document.addEventListener('DOMContentLoaded', function() {
                console.log('🎭 Page loaded - Loading storytelling presets...');
                loadStorytellingPresets();
            });

            // Update character count for basic mode
            document.getElementById('text-input').addEventListener('input', function() {
                const count = this.value.length;
                document.getElementById('char-count').textContent = count;
            });

            // Update character count for storytelling mode
            document.getElementById('story-text').addEventListener('input', function() {
                const count = this.value.length;
                document.getElementById('story-char-count').textContent = count;
            });

            // Update speed display for basic mode
            document.getElementById('speed-input').addEventListener('input', function() {
                document.getElementById('speed-value').textContent = this.value;
            });

            // Update speed display for storytelling mode
            document.getElementById('story-speed').addEventListener('input', function() {
                document.getElementById('story-speed-value').textContent = this.value;
            });

            // Pause insertion functions
            function insertPause(textareaId, pauseMarker) {
                const textarea = document.getElementById(textareaId);
                const start = textarea.selectionStart;
                const end = textarea.selectionEnd;
                const text = textarea.value;

                // Insert pause marker at cursor position
                const before = text.substring(0, start);
                const after = text.substring(end);
                textarea.value = before + ' ' + pauseMarker + ' ' + after;

                // Update cursor position
                const newPosition = start + pauseMarker.length + 2;
                textarea.selectionStart = newPosition;
                textarea.selectionEnd = newPosition;
                textarea.focus();

                // Trigger input event to update character count
                textarea.dispatchEvent(new Event('input'));
            }

            function insertCustomPause(textareaId) {
                const duration = prompt('Enter pause duration (in seconds, e.g., 1.5):', '1.0');
                if (duration && !isNaN(duration)) {
                    const durationFloat = parseFloat(duration);
                    if (durationFloat > 0 && durationFloat <= 10) {
                        const textarea = document.getElementById(textareaId);
                        const start = textarea.selectionStart;
                        const end = textarea.selectionEnd;
                        const text = textarea.value;

                        const pauseMarker = `<pause:${durationFloat}s>`;
                        const before = text.substring(0, start);
                        const after = text.substring(end);
                        textarea.value = before + ' ' + pauseMarker + ' ' + after;

                        const newPosition = start + pauseMarker.length + 2;
                        textarea.selectionStart = newPosition;
                        textarea.selectionEnd = newPosition;
                        textarea.focus();

                        textarea.dispatchEvent(new Event('input'));
                    } else {
                        alert('Please enter a pause duration between 0 and 10 seconds');
                    }
                } else if (duration !== null) {
                    alert('Please enter a valid number');
                }
            }

            // Tab switching functionality - made more robust
            function switchMode(mode) {
                try {
                    console.log('Switching to mode:', mode);

                    // Update tab buttons
                    const tabButtons = document.querySelectorAll('.tab-btn');
                    tabButtons.forEach(btn => btn.classList.remove('active'));

                    const targetTab = document.getElementById(mode + '-tab');
                    if (targetTab) {
                        targetTab.classList.add('active');
                    }

                    // Update content visibility
                    const modeContents = document.querySelectorAll('.mode-content');
                    modeContents.forEach(content => content.classList.remove('active'));

                    const targetMode = document.getElementById(mode + '-mode');
                    if (targetMode) {
                        targetMode.classList.add('active');
                    }

                    console.log('Mode switched successfully to:', mode);
                } catch (error) {
                    console.error('Error switching mode:', error);
                }
            }

            // Make sure function is available globally
            window.switchMode = switchMode;

            // Load storytelling presets from API
            async function loadStorytellingPresets() {
                try {
                    console.log('🎭 Fetching storytelling presets...');
                    const response = await fetch('/storytelling/presets');
                    console.log('🎭 Presets response status:', response.status);

                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }

                    const data = await response.json();
                    console.log('🎭 Presets data received:', data);

                    if (data.genres && data.moods) {
                        console.log('🎭 Populating genre select...');
                        populateGenreSelect(data.genres);
                        console.log('🎭 Populating mood select...');
                        populateMoodSelect(data.moods);
                        console.log('✅ Storytelling presets loaded successfully!');

                        // Add visual confirmation
                        const statusDiv = document.getElementById('preset-status');
                        if (statusDiv) {
                            statusDiv.innerHTML = '<small style="color: green;">✅ Presets loaded</small>';
                        }
                    } else {
                        console.error('❌ Invalid preset data structure:', data);
                    }
                } catch (error) {
                    console.error('❌ Failed to load storytelling presets:', error);
                    // Show error message to user
                    const genreSelect = document.getElementById('genre-select');
                    const moodSelect = document.getElementById('mood-select');
                    if (genreSelect) genreSelect.innerHTML = '<option>Error loading genres</option>';
                    if (moodSelect) moodSelect.innerHTML = '<option>Error loading moods</option>';
                }
            }

            function populateGenreSelect(genres) {
                const select = document.getElementById('genre-select');
                Object.entries(genres).forEach(([key, genre]) => {
                    const option = document.createElement('option');
                    option.value = key;
                    option.textContent = `${genre.name} - ${genre.description}`;
                    select.appendChild(option);
                });
            }

            function populateMoodSelect(moods) {
                const select = document.getElementById('mood-select');
                Object.entries(moods).forEach(([key, mood]) => {
                    const option = document.createElement('option');
                    option.value = key;
                    option.textContent = `${mood.name} - ${mood.description}`;
                    select.appendChild(option);
                });
            }

            async function generateSpeech() {
                const text = document.getElementById('text-input').value;
                const voice = document.getElementById('voice-select').value;
                const speed = parseFloat(document.getElementById('speed-input').value);
                const resultContainer = document.getElementById('result-container');

                if (!text.trim()) {
                    showResult('Please enter some text to convert', 'error');
                    return;
                }

                // Show progress bar
                showProgressBar(0, 0, "Generating audio...");

                // Estimate time: ~20 seconds per 100 chars (more realistic based on testing)
                const estimatedTime = Math.max(10, Math.ceil((text.length / 100) * 20));

                // Start client-side progress simulation
                const startTime = Date.now();
                const progressInterval = setInterval(() => {
                    const elapsed = (Date.now() - startTime) / 1000;
                    // Progress to 90% based on estimated time, never reach 100 until complete
                    const percentage = Math.min(90, Math.floor((elapsed / estimatedTime) * 100));
                    const remaining = Math.max(0, estimatedTime - elapsed);
                    updateProgress(percentage, elapsed, remaining, 'Generating audio...');
                }, 500);

                try {
                    const requestBody = {
                        text: text,
                        voice_description: voice,
                        speed: speed,
                        output_format: 'wav'
                    };
                    console.log('🚀 Sending request:', requestBody);

                    const response = await fetch('/generate-speech', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(requestBody)
                    });

                    console.log('📡 Response status:', response.status);
                    clearInterval(progressInterval);
                    const result = await response.json();
                    console.log('📦 Response data:', result);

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
                    clearInterval(progressInterval);
                    showResult(`❌ Network error: ${error.message}`, 'error');
                }
            }

            // Generate storytelling audio using enhanced TTS
            async function generateStorytellingAudio() {
                const text = document.getElementById('story-text').value;
                const genre = document.getElementById('genre-select').value;
                const mood = document.getElementById('mood-select').value;
                const characterName = document.getElementById('character-name').value;
                const speed = parseFloat(document.getElementById('story-speed').value);
                const resultContainer = document.getElementById('result-container');

                if (!text.trim()) {
                    showResult('Please enter some story text to convert', 'error');
                    return;
                }

                // Show loading state with debug info
                console.log('🎭 Starting storytelling audio generation...');
                console.log('📝 Form data:', { text: text.substring(0, 50), genre, mood, characterName, speed });

                // Show progress bar
                showProgressBar(0, 0, "Generating storytelling audio...");

                // Estimate time: ~25 seconds per 100 chars for storytelling (more complex)
                const estimatedTime = Math.max(15, Math.ceil((text.length / 100) * 25));

                // Start client-side progress simulation
                const startTime = Date.now();
                const progressInterval = setInterval(() => {
                    const elapsed = (Date.now() - startTime) / 1000;
                    // Progress to 90% based on estimated time, never reach 100 until complete
                    const percentage = Math.min(90, Math.floor((elapsed / estimatedTime) * 100));
                    const remaining = Math.max(0, estimatedTime - elapsed);
                    updateProgress(percentage, elapsed, remaining, 'Generating storytelling audio...');
                }, 500);

                try {
                    const requestBody = {
                        text: text,
                        voice_description: 'storytelling narrator',
                        speed: speed,
                        output_format: 'wav',
                        storytelling_mode: true,
                        story_genre: genre || undefined,
                        story_mood: mood || undefined,
                        character_name: characterName || undefined
                    };

                    console.log('📤 Sending request to /generate-speech-enhanced:', requestBody);

                    const response = await fetch('/generate-speech-enhanced', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(requestBody)
                    });

                    console.log('📥 Response status:', response.status, response.statusText);

                    if (!response.ok) {
                        const errorText = await response.text();
                        console.error('❌ HTTP error response:', errorText);
                        throw new Error(`HTTP error! status: ${response.status}, message: ${errorText.substring(0, 100)}`);
                    }

                    const result = await response.json();
                    console.log('✅ Response data received:', result);

                    if (response.ok && result.success) {
                        // Build storytelling-specific result display
                        let storyInfo = '';
                        if (genre || mood || characterName) {
                            storyInfo = `
                            <div class="story-session">
                                <h4>🎭 Storytelling Configuration</h4>
                                ${genre ? `<div><strong>Genre:</strong> <span class="character-badge">${genre}</span></div>` : ''}
                                ${mood ? `<div><strong>Mood:</strong> <span class="character-badge">${mood}</span></div>` : ''}
                                ${characterName ? `<div><strong>Character:</strong> <span class="character-badge">${characterName}</span></div>` : ''}
                            </div>`;
                        }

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
                                </div>
                                <div class="language-details">
                                    <strong>Confidence:</strong> ${confidencePercent}%
                                    <div class="confidence-bar">
                                        <div class="confidence-fill" style="width: ${confidencePercent}%; background-color: ${confidenceColor};"></div>
                                    </div>
                                </div>
                            </div>`;
                        }

                        showResult(
                            `<h3>🎭 Storytelling Audio Generated Successfully!</h3>
                            ${storyInfo}
                            ${languageInfo}
                            <div class="story-result">
                                <div class="audio-player">
                                    <audio controls style="width: 100%;">
                                        <source src="${result.audio_url}" type="audio/wav">
                                        Your browser does not support audio playback.
                                    </audio>
                                </div>
                                <div class="story-metadata">
                                    <div><strong>Processing Time:</strong> ${result.processing_time.toFixed(2)}s</div>
                                    <div><strong>Audio Size:</strong> ${(result.audio_size / 1024).toFixed(1)} KB</div>
                                    <div><strong>Voice Mode:</strong> Enhanced Storytelling</div>
                                    <div><strong>Speed:</strong> ${speed}x (Optimized)</div>
                                </div>
                                <p><a href="${result.audio_url}" download="${result.audio_file}" class="nav-link" style="display: inline-block; margin-top: 10px;">📥 Download Story Audio</a></p>
                            </div>`,
                            'success'
                        );
                    } else {
                        showResult(`❌ Storytelling generation failed: ${result.message || 'Unknown error'}`, 'error');
                    }
                } catch (error) {
                    clearInterval(progressInterval);
                    showResult(`❌ Network error: ${error.message}`, 'error');
                }
            }

            function showResult(content, type) {
                const container = document.getElementById('result-container');
                container.innerHTML = `<div class="result ${type}">${content}</div>`;
            }

            function showProgressBar(percentage, elapsed, message) {
                const container = document.getElementById('result-container');
                container.innerHTML = `
                    <div class="result info">
                        <div style="margin-bottom: 15px;">
                            <strong>🔄 <span id="progress-message">${message || 'Generating audio...'}</span></strong>
                        </div>
                        <div class="progress-container">
                            <div class="progress-bar" id="progress-bar">
                                <div class="progress-fill" id="progress-fill" style="width: ${percentage}%">
                                    <span id="progress-percentage-inner">${percentage}%</span>
                                </div>
                            </div>
                            <div class="progress-text">
                                <span id="progress-percentage">${percentage}%</span>
                                <span id="progress-time">${elapsed.toFixed(1)}s elapsed</span>
                            </div>
                        </div>
                    </div>
                `;
            }

            function updateProgress(percentage, elapsed, remaining, message) {
                const fillElement = document.getElementById('progress-fill');
                const percentageElement = document.getElementById('progress-percentage');
                const percentageInner = document.getElementById('progress-percentage-inner');
                const timeElement = document.getElementById('progress-time');
                const messageElement = document.getElementById('progress-message');

                if (fillElement) {
                    fillElement.style.width = `${percentage}%`;
                    if (percentageElement) percentageElement.textContent = `${percentage}%`;
                    if (percentageInner) percentageInner.textContent = `${percentage}%`;

                    if (timeElement) {
                        timeElement.textContent = `${elapsed.toFixed(1)}s elapsed / ${remaining.toFixed(1)}s remaining`;
                    }

                    if (messageElement && message) {
                        messageElement.textContent = message;
                    }
                }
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
            text_limits={"min_length": 1, "max_length": 50000}
        )
    except Exception as error:
        logger.error("Health check failed: %s", error)
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(error)}") from error

# Removed /generation-progress endpoint - now using client-side progress estimation

@app.post("/generate-speech", response_model=TTSResponse)
async def generate_speech(  # pylint: disable=too-many-locals,too-many-statements,too-many-branches
    request: TTSRequest, background_tasks: BackgroundTasks
):
    """Generate speech from text using TTS engine."""
    start_time = time.time()

    try:
        # Get TTS application
        tts = get_tts_app()

        # Generate filename with uniform format: filename_mmddyy_hh_mm.wav
        timestamp = time.strftime("%m%d%y_%H_%M")
        audio_filename = f"tts_{timestamp}.{request.output_format}"
        audio_filepath = os.path.join(AUDIO_OUTPUT_DIR, audio_filename)

        logger.info("=" * 80)
        logger.info("🎯 AUDIO GENERATION DEBUG START")
        logger.info("=" * 80)
        logger.info("📂 AUDIO_OUTPUT_DIR: %s", AUDIO_OUTPUT_DIR)
        logger.info("📝 audio_filename: %s", audio_filename)
        logger.info("📍 audio_filepath: %s", audio_filepath)
        logger.info("📂 Directory exists: %s", os.path.exists(AUDIO_OUTPUT_DIR))
        logger.info("📂 Directory writable: %s", os.access(AUDIO_OUTPUT_DIR, os.W_OK))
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
            logger.error("Expected directory: %s", AUDIO_OUTPUT_DIR)
            logger.error("Directory exists: %s", os.path.exists(AUDIO_OUTPUT_DIR))
            raise HTTPException(status_code=500, detail="Audio file generation failed")

        # Get file size
        audio_size = os.path.getsize(audio_filepath)
        processing_time = time.time() - start_time

        # Schedule cleanup after 1 hour
        background_tasks.add_task(cleanup_audio_file, audio_filepath, delay=3600)

        # Create audio URL
        audio_url = f"/audio/{audio_filename}"

        # CRITICAL DEBUG: Verify file exists after generation
        file_exists_check = os.path.exists(audio_filepath)
        file_size_check = os.path.getsize(audio_filepath) if file_exists_check else 0

        logger.info("=" * 80)
        logger.info("✅ Speech generated successfully:")
        logger.info("   Filename: %s", audio_filename)
        logger.info("   Full path: %s", audio_filepath)
        logger.info("   URL: %s", audio_url)
        logger.info("   Size: %s bytes", audio_size)
        logger.info("   Processing time: %.2fs", processing_time)
        logger.info("🔍 POST-GENERATION FILE CHECK:")
        logger.info("   File exists: %s", file_exists_check)
        logger.info("   File size on disk: %s bytes", file_size_check)
        logger.info("   File readable: %s", os.access(audio_filepath, os.R_OK) if file_exists_check else False)
        logger.info("=" * 80)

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
                    # Hindi voice samples
                    if gender == "female":
                        sample_file = "female_hindi_sample_storyteller.wav"
                    else:
                        sample_file = "male_hindi_sample_storyteller.wav"
                else:
                    # English voice samples
                    if gender == "female":
                        sample_file = "female_engligh_sample.wav"
                    else:
                        sample_file = "male_engligh_sample.wav"

                voice_characteristics["selected_voice_sample"] = os.path.join(
                    PROJECT_ROOT, "media", "voice_samples", sample_file)
                voice_characteristics["language_matched"] = True
            else:
                voice_characteristics["selected_voice_sample"] = "unknown"
                voice_characteristics["language_matched"] = False

        response = TTSResponse(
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

        logger.info("📤 Returning response with audio_url: %s, audio_file: %s",
                    response.audio_url, response.audio_file)

        return response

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

@app.get("/audio-files/list")
async def list_audio_files():
    """List available audio files (debug endpoint)."""
    try:
        files = []
        for filename in os.listdir(AUDIO_OUTPUT_DIR):
            if filename.endswith('.wav'):
                filepath = os.path.join(AUDIO_OUTPUT_DIR, filename)
                stat = os.stat(filepath)
                files.append({
                    "filename": filename,
                    "size": stat.st_size,
                    "created": stat.st_ctime,
                    "modified": stat.st_mtime,
                    "url": f"/audio/{filename}"
                })

        # Sort by modified time, newest first
        files.sort(key=lambda x: x['modified'], reverse=True)

        return {
            "success": True,
            "directory": AUDIO_OUTPUT_DIR,
            "total_files": len(files),
            "files": files[:20]  # Return most recent 20 files
        }
    except OSError as error:
        logger.error("Failed to list audio files: %s", error)
        raise HTTPException(status_code=500, detail=f"Failed to list audio files: {error}") from error

@app.get("/favicon.ico")
async def favicon():
    """Return a simple response for favicon to prevent 404 errors."""
    from fastapi.responses import Response
    return Response(status_code=204)

@app.get("/audio/{filename}")
async def serve_audio_file(filename: str):
    """
    Serve generated audio files with enhanced error handling.
    
    Supports HTTP range requests (206 Partial Content) for media players.
    Handles client disconnections gracefully (common during seeking/skipping).
    """
    audio_path = os.path.join(AUDIO_OUTPUT_DIR, filename)

    logger.info("=" * 80)
    logger.info("🎵 AUDIO FILE REQUEST:")
    logger.info("   Requested filename: %s", filename)
    logger.info("   Full path: %s", audio_path)
    logger.info("   AUDIO_OUTPUT_DIR: %s", AUDIO_OUTPUT_DIR)
    logger.info("   File exists: %s", os.path.exists(audio_path))
    logger.info("=" * 80)

    # Security: Validate filename to prevent directory traversal
    if not filename or ".." in filename or "/" in filename or "\\" in filename:
        logger.warning("Invalid filename requested: %s", filename)
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    if not os.path.exists(audio_path):
        # Log available files for debugging
        try:
            available_files = [f for f in os.listdir(AUDIO_OUTPUT_DIR) if f.endswith('.wav')]
            logger.warning(
                "Audio file not found: %s. Available files: %s. Directory: %s",
                filename,
                available_files[:5],  # Log first 5 files
                AUDIO_OUTPUT_DIR
            )
        except OSError as list_error:
            logger.error("Failed to list audio directory: %s", list_error)

        raise HTTPException(
            status_code=404,
            detail=(f"Audio file not found: {filename}. "
                    "The file may have been cleaned up or expired.")
        )

    # Check file permissions
    try:
        if not os.access(audio_path, os.R_OK):
            logger.error("No read permission for file: %s", audio_path)
            raise HTTPException(
                status_code=403,
                detail="Audio file is not readable due to permission issues"
            )
    except OSError as perm_error:
        logger.error("Permission check failed for %s: %s", audio_path, perm_error)
        raise HTTPException(
            status_code=500,
            detail="Failed to check file permissions"
        ) from perm_error

    logger.info("Serving audio file: %s (size: %d bytes)", filename, os.path.getsize(audio_path))

    try:
        # FileResponse handles range requests automatically for audio/video streaming
        return FileResponse(
            path=audio_path,
            media_type="audio/wav",
            filename=filename
        )
    except (ConnectionResetError, ConnectionAbortedError):
        # Client disconnected during streaming (seeking, skipping, etc.)
        # This is normal behavior for media players, not an error
        logger.debug("Client disconnected during audio streaming: %s", filename)
        # Return None to indicate response was already started
        return None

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

# Removed cleanup_progress_data function - no longer needed with client-side progress

# Note: Audio files are served directly via /audio/{filename} endpoint
# Static files can be served from media/ directory if needed

# Note: Startup and shutdown events are now handled by the lifespan context manager above

# =============================================================================
# STORYTELLING API ENDPOINTS
# =============================================================================

@app.post("/storytelling/session/create", response_model=CreateStorySessionResponse)
async def create_storytelling_session(request: CreateStorySessionRequest):
    """Create a new storytelling session."""
    try:
        story_manager = get_integration_manager()
        session_id = story_manager.create_session(request.session_id)

        # Auto-configure if requested
        if request.auto_configure:
            story_manager.configure_story_session(
                session_id=session_id,
                genre="drama",
                mood="emotional"
            )

        # Get session info
        status = None
        try:
            status = story_manager.get_session_status(session_id)
            logger.info(f"Session status returned: {status}")
            
            # Extract only the fields needed for StorySessionInfo (exclude 'success' and 'xtts_params')
            if status.get("success"):
                session_info = StorySessionInfo(
                    session_id=status["session_id"],
                    created_at=status["created_at"],
                    last_used=status["last_used"],
                    has_config=status["has_config"],
                    character_count=status["character_count"],
                    characters=status["characters"],
                    has_narrator=status["has_narrator"],
                    language=status["language"]
                )
            else:
                session_info = None
        except Exception as status_error:
            logger.error(f"Failed to get session status: {status_error}")
            logger.error(f"Status data: {status if status else 'Not available'}")
            # If status retrieval fails, create minimal session info
            session_info = None

        logger.info("✅ Created storytelling session: %s", session_id)

        return CreateStorySessionResponse(
            success=True,
            session_id=session_id,
            message=(
                f"Session created successfully"
                f"{' and auto-configured' if request.auto_configure else ''}"
            ),
            session_info=session_info
        )

    except Exception as error:
        logger.error("❌ Failed to create storytelling session: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Session creation failed: {str(error)}"
        ) from error


@app.post("/storytelling/session/configure", response_model=ConfigureStorySessionResponse)
async def configure_storytelling_session(request: ConfigureStorySessionRequest):
    """Configure storytelling settings for a session."""
    try:
        story_manager = get_integration_manager()
        result = story_manager.configure_story_session(
            session_id=request.session_id,
            genre=request.genre.value if request.genre else None,
            mood=request.mood.value if request.mood else None,
            language=request.language.value,
            custom_params=request.custom_params
        )

        # Get XTTS parameters for response
        session = story_manager.get_session(request.session_id)
        xtts_params = session.get_xtts_parameters() if session.config else None

        logger.info(
            "✅ Configured session %s: %s/%s",
            request.session_id, request.genre, request.mood
        )

        return ConfigureStorySessionResponse(
            success=result["success"],
            message=result["message"],
            config_summary=result.get("config_summary"),
            xtts_params=xtts_params
        )

    except StorytellingIntegrationError as error:
        logger.error("❌ Session configuration failed: %s", error)
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.error("❌ Unexpected session configuration error: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Configuration failed: {str(error)}"
        ) from error


@app.post("/storytelling/session/character/add", response_model=AddCharacterVoiceResponse)
async def add_character_voice(request: AddCharacterVoiceRequest):
    """Add character voice to storytelling session."""
    try:
        story_manager = get_integration_manager()
        result = story_manager.add_session_character(
            session_id=request.session_id,
            character_name=request.character_name,
            voice_files=request.voice_file_paths
        )

        logger.info(
            "✅ Added character voice: %s to session %s",
            request.character_name, request.session_id
        )

        return AddCharacterVoiceResponse(
            success=result["success"],
            message=result["message"],
            character_name=result.get("character_name"),
            voice_files_count=result.get("voice_files_count")
        )

    except StorytellingIntegrationError as error:
        logger.error("❌ Character voice addition failed: %s", error)
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.error("❌ Unexpected character voice error: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Character voice addition failed: {str(error)}"
        ) from error


@app.post("/storytelling/session/narrator/set", response_model=SetNarratorVoiceResponse)
async def set_narrator_voice(request: SetNarratorVoiceRequest):
    """Set narrator voice for storytelling session."""
    try:
        story_manager = get_integration_manager()
        result = story_manager.set_session_narrator(
            session_id=request.session_id,
            voice_file=request.voice_file_path
        )

        logger.info("✅ Set narrator voice for session %s", request.session_id)

        return SetNarratorVoiceResponse(
            success=result["success"],
            message=result["message"],
            narrator_voice_file=result.get("narrator_voice_file")
        )

    except StorytellingIntegrationError as error:
        logger.error("❌ Narrator voice setting failed: %s", error)
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.error("❌ Unexpected narrator voice error: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Narrator voice setting failed: {str(error)}"
        ) from error


@app.post("/storytelling/generate", response_model=GenerateStoryResponse)
async def generate_story_audio(
    request: GenerateStoryRequest,
    background_tasks: BackgroundTasks
):
    """Generate story audio with storytelling customizations."""
    start_time = time.time()

    try:
        story_manager = get_integration_manager()

        logger.info("🎭 Generating story audio for session %s", request.session_id)
        logger.info("Story text: '%s...'", request.story_text[:100])

        # Generate story audio using the integration layer
        result = story_manager.generate_story_audio(
            session_id=request.session_id,
            story_text=request.story_text,
            output_directory=AUDIO_OUTPUT_DIR
        )

        if not result["success"]:
            raise HTTPException(
                status_code=500,
                detail=f"Story generation failed: {result.get('error', 'Unknown error')}"
            )

        # Convert file paths to URLs for the web interface
        audio_segments = []
        for segment in result["audio_segments"]:
            segment_info = StorySegmentInfo(
                segment_index=segment["segment_index"],
                filename=segment["filename"],
                character=segment.get("character"),
                segment_type=segment["segment_type"],
                processing_time=segment["processing_time"],
                file_size=segment["file_size"]
            )
            audio_segments.append(segment_info)

            # Schedule cleanup for each segment file
            background_tasks.add_task(
                cleanup_audio_file,
                segment["filepath"],
                delay=3600
            )

        # Create combined audio URL if available
        combined_audio_url = None
        main_audio_url = None
        total_audio_size = sum(segment.file_size for segment in audio_segments)

        if result.get("combined_audio"):
            combined_filename = os.path.basename(result["combined_audio"])
            combined_audio_url = f"/audio/{combined_filename}"
            main_audio_url = combined_audio_url
            background_tasks.add_task(cleanup_audio_file, result["combined_audio"], delay=3600)
        elif audio_segments:
            # Use first segment as main audio for compatibility
            main_audio_url = f"/audio/{audio_segments[0].filename}"

        processing_time = time.time() - start_time

        # Create metadata
        metadata = StoryMetadata(**result["story_metadata"])

        logger.info(
            "✅ Story generated successfully: %d segments, %.2fs",
            result['segments_generated'], processing_time
        )

        return GenerateStoryResponse(
            success=True,
            message="Story audio generated successfully",
            session_id=request.session_id,
            segments_generated=result["segments_generated"],
            total_processing_time=result["total_processing_time"],
            audio_segments=audio_segments,
            combined_audio_url=combined_audio_url,
            story_metadata=metadata,
            # Backward compatibility fields
            audio_url=main_audio_url,
            audio_size=total_audio_size
        )

    except StorytellingIntegrationError as error:
        logger.error("❌ Story generation failed: %s", error)
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.error("❌ Unexpected story generation error: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Story generation failed: {str(error)}"
        ) from error


@app.get("/storytelling/presets", response_model=AvailablePresetsResponse)
async def get_storytelling_presets():
    """Get available storytelling presets (genres, moods, languages)."""
    try:
        story_manager = get_integration_manager()
        presets = story_manager.get_available_presets()

        # Convert to response format
        genres = {
            key: StoryPresetsInfo(name=info["name"], description=info["description"])
            for key, info in presets["genres"].items()
        }

        moods = {
            key: StoryPresetsInfo(name=info["name"], description=info["description"])
            for key, info in presets["moods"].items()
        }

        return AvailablePresetsResponse(
            genres=genres,
            moods=moods,
            languages=presets["languages"]
        )

    except Exception as error:
        logger.error("❌ Failed to get storytelling presets: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get presets: {str(error)}"
        ) from error


@app.get("/storytelling/session/{session_id}/status", response_model=SessionStatusResponse)
async def get_session_status(session_id: str):
    """Get storytelling session status and configuration."""
    try:
        story_manager = get_integration_manager()
        status = story_manager.get_session_status(session_id)

        if status["success"]:
            session_info = StorySessionInfo(**status["session_info"])
            return SessionStatusResponse(
                success=True,
                session_info=session_info
            )

        return SessionStatusResponse(
            success=False,
            error="Session not found or expired"
        )

    except StorytellingIntegrationError as error:
        return SessionStatusResponse(
            success=False,
            error=str(error)
        )
    except Exception as error:
        logger.error("❌ Session status check failed: %s", error)
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(error)}") from error


@app.post("/generate-speech-enhanced", response_model=TTSResponse)
async def generate_speech_enhanced(
    request: EnhancedTTSRequest,
    background_tasks: BackgroundTasks
):
    """
    Enhanced TTS generation with optional storytelling features.

    This endpoint extends the original /generate-speech with storytelling
    capabilities while maintaining backward compatibility.
    """
    start_time = time.time()

    try:
        # QUICK HINDI LANGUAGE PATCH
        # Handle Hindi requests with optimal Hindi TTS engine
        if request.language.lower() in ['hi', 'hindi'] and request.storytelling_mode:
            logger.info("🇮🇳 Using Optimal Hindi TTS Engine for storytelling")

            try:
                # Import optimal Hindi engine
                import sys
                sys.path.append('src')
                from src.tts_storytelling.core.optimal_hindi_tts import OptimalHindiTTSEngine

                # Initialize optimal engine
                optimal_engine = OptimalHindiTTSEngine()

                # Extract genre and mode
                genre = request.story_genre.value if request.story_genre else "Horror"
                mode = request.story_mood.value if request.story_mood else "Mysterious"

                logger.info(f"🎭 Generating optimal Hindi {genre}/{mode} audio")

                # Generate optimal Hindi audio
                result = optimal_engine.generate_optimal_hindi_audio(
                    text=request.text,
                    genre=genre,
                    mode=mode
                )

                if result['success']:
                    # Move file to output directory
                    import shutil
                    timestamp = time.strftime("%m%d%y_%H_%M")
                    audio_filename = f"optimal_hindi_{timestamp}.wav"
                    audio_filepath = os.path.join(AUDIO_OUTPUT_DIR, audio_filename)
                    shutil.move(result['audio_file_path'], audio_filepath)

                    audio_size = os.path.getsize(audio_filepath)
                    processing_time = time.time() - start_time

                    # Schedule cleanup
                    background_tasks.add_task(cleanup_audio_file, audio_filepath, delay=3600)

                    logger.info(f"✅ Optimal Hindi audio generated: {audio_filename}")
                    logger.info(f"🏆 Quality score: {result['quality_score']:.3f}")

                    return TTSResponse(
                        success=True,
                        text=request.text,
                        voice_description=f"Optimal Hindi {genre} storyteller",
                        processing_time=processing_time,
                        audio_size=audio_size,
                        audio_format="wav",
                        audio_file=audio_filename,
                        audio_url=f"/audio/{audio_filename}",
                        message=f"Optimal Hindi {genre}/{mode} audio generated (Quality: {result['quality_score']:.3f})",
                        language_detection={"detected_language": "hi", "confidence": 1.0},
                        voice_characteristics={
                            "storytelling_mode": True,
                            "genre": genre,
                            "mood": mode,
                            "optimal_engine": True,
                            "quality_score": result['quality_score'],
                            "publication_ready": result['publication_ready']
                        }
                    )
                else:
                    raise HTTPException(status_code=500, detail=f"Optimal Hindi TTS failed: {result.get('error', 'Unknown error')}")

            except Exception as e:
                logger.error(f"❌ Optimal Hindi TTS error: {str(e)}")
                raise HTTPException(status_code=500, detail=f"Optimal Hindi TTS error: {str(e)}")

        # Original code continues for non-Hindi requests
        # If storytelling mode is enabled, use storytelling features
        if request.storytelling_mode:
            # Create temporary session for one-off storytelling generation
            story_manager = get_integration_manager()
            session_id = story_manager.create_session()

            # Configure session based on request
            story_manager.configure_story_session(
                session_id=session_id,
                genre=request.story_genre.value if request.story_genre else None,
                mood=request.story_mood.value if request.story_mood else None,
                language=request.language
            )

            # Generate story audio
            result = story_manager.generate_story_audio(
                session_id=session_id,
                story_text=request.text,
                output_directory=AUDIO_OUTPUT_DIR
            )

            if result["success"] and result["audio_segments"]:
                # Use the first/combined audio file
                main_segment = result["audio_segments"][0]
                audio_filename = main_segment["filename"]
                audio_filepath = main_segment["filepath"]
                audio_size = main_segment["file_size"]

                # Schedule cleanup
                background_tasks.add_task(cleanup_audio_file, audio_filepath, delay=3600)

                processing_time = time.time() - start_time
                audio_url = f"/audio/{audio_filename}"

                logger.info("✅ Enhanced TTS with storytelling: %s", audio_filename)

                return TTSResponse(
                    success=True,
                    text=request.text,
                    voice_description=request.voice_description,
                    processing_time=processing_time,
                    audio_size=audio_size,
                    audio_format="wav",
                    audio_file=audio_filename,
                    audio_url=audio_url,
                    message="Enhanced TTS with storytelling generated successfully",
                    language_detection=None,  # Could be enhanced
                    voice_characteristics={
                        "storytelling_mode": True,
                        "genre": request.story_genre.value if request.story_genre else None,
                        "mood": request.story_mood.value if request.story_mood else None,
                        "character": request.character_name
                    }
                )

            raise HTTPException(status_code=500, detail="Storytelling generation failed")

        # Fall back to original TTS generation
        original_request = TTSRequest(
            text=request.text,
            voice_description=request.voice_description,
            language=request.language,
            output_format=request.output_format,
            speed=request.speed
        )

        # Call the original generate_speech function
        return await generate_speech(original_request, background_tasks)

    except Exception as error:
        logger.error("❌ Enhanced TTS generation failed: %s", error)
        raise HTTPException(
            status_code=500,
            detail=f"Enhanced generation failed: {str(error)}"
        ) from error


# =============================================================================

# Main entry point for development
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
