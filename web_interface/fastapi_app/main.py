"""
FastAPI application for TTS Storytelling Web Interface.
"""

import sys
import time
import logging
from pathlib import Path
import shutil
from typing import Optional, List
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Add the src directory to Python path for TTS imports
SRC_PATH = str(Path(__file__).parent.parent.parent / "src")
print(f"Adding to path: {SRC_PATH}")
sys.path.insert(0, SRC_PATH)

try:
    # pylint: disable=import-error
    from tts_storytelling.main import (
        TTSStorytellingApp,
    )  # pyright: ignore[reportMissingImports]
    from tts_storytelling.core.voice_customizer import (
        VoiceCustomizer,
    )  # pyright: ignore[reportMissingImports]

    # pylint: enable=import-error
    print("✓ TTS import successful")
    TTS_AVAILABLE = True
except ImportError as e:
    print(f"✗ TTS import failed: {e}")
    print(
        "Note: This is expected if parler-tts is not installed. Web interface works for testing."
    )
    TTS_AVAILABLE = False

print(f"TTS_AVAILABLE: {TTS_AVAILABLE}")


# Pydantic models
class TTSRequest(BaseModel):
    """Request model for TTS generation."""

    text: str = Field(
        ..., min_length=1, max_length=1000, description="Text to convert to speech"
    )
    voice_description: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Voice characteristics description",
    )
    language: Optional[str] = Field(
        None, max_length=50, description="Language for the text"
    )
    template_id: Optional[int] = Field(
        None, description="ID of a predefined voice template"
    )


class TTSResponse(BaseModel):
    """Response model for TTS generation."""

    id: str
    status: str
    message: str
    output_file_url: Optional[str] = None
    error_message: Optional[str] = None
    processing_time: Optional[float] = None
    created_at: str
    completed_at: Optional[str] = None


class VoiceTemplate(BaseModel):
    """Voice template model."""

    id: int
    name: str
    description: str
    voice_description: str
    language: Optional[str] = None
    is_active: bool


class APIInfo(BaseModel):
    """API information model."""

    name: str
    version: str
    description: str
    tts_available: bool
    engine_type: Optional[str] = None
    supported_languages: List[str]
    max_text_length: int


# Global variables
app = FastAPI(
    title="TTS Storytelling API",
    description="Text-to-Speech API for storytelling with voice customization",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# TTS interface
# pylint: disable=too-few-public-methods
class TTSInterface:
    """Interface for TTS functionality."""

    def __init__(self):
        self.tts_app = None
        self.voice_customizer = None
        self.generations = {}
        self._initialize_tts()

    def _initialize_tts(self):
        """Initialize TTS application."""
        if not TTS_AVAILABLE:
            print("TTS not available - skipping initialization")
            return

        try:
            print("Initializing TTS application...")
            self.tts_app = TTSStorytellingApp()
            self.voice_customizer = VoiceCustomizer()
            print("TTS application initialized successfully")
        except (ImportError, RuntimeError, OSError) as e:
            print(f"Failed to initialize TTS: {e}")
            self.tts_app = None
            self.voice_customizer = None

    # pylint: disable=too-many-locals,too-many-statements
    def generate_speech(
        self,
        generation_id: str,
        text: str,
        voice_description: str,
        language: Optional[str] = None,
    ):
        """Generate speech using TTS engine."""
        logger = logging.getLogger(__name__)

        logger.info("Generating speech for ID: %s", generation_id)
        logger.info(
            "Text: %s..., Voice: %s..., Language: %s",
            text[:50],
            voice_description[:50],
            language,
        )

        if not self.tts_app:
            logger.error("TTS application not available")
            self.generations[generation_id].update(
                {
                    "status": "failed",
                    "error_message": "TTS unavailable. Install parler-tts for functionality.",
                    "completed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                }
            )
            return

        try:
            # Update status to processing
            self.generations[generation_id]["status"] = "processing"
            logger.info("Updated status to 'processing' for ID: %s", generation_id)

            # Initialize TTS engine if not already done
            if (
                not hasattr(self.tts_app, "tts_engine")
                or self.tts_app.tts_engine is None
            ):
                logger.info("Initializing TTS engine because it's not available yet")
                try:
                    self.tts_app.initialize_tts_engine()
                    logger.info("TTS engine initialized successfully")
                except (ImportError, RuntimeError, ValueError, OSError) as e:
                    logger.error("Failed to initialize TTS engine: %s", e)
                    error_msg = f"Failed to initialize TTS engine: {e}"
                    self.generations[generation_id].update(
                        {
                            "status": "failed",
                            "error_message": error_msg,
                            "completed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                        }
                    )
                    return

            # Generate output filename
            timestamp = int(time.time())
            output_filename = f"tts_output_{timestamp}.wav"

            # Create media directory relative to current working directory
            local_output_dir = Path("media/tts_output")
            local_output_dir.mkdir(parents=True, exist_ok=True)

            # Create parent media directory for web access
            parent_output_dir = Path("../media/tts_output")
            parent_output_dir.mkdir(parents=True, exist_ok=True)

            # Set the output path for TTS generation
            output_path = local_output_dir / output_filename
            parent_output_path = parent_output_dir / output_filename

            logger.info(
                "Will save output to: %s (local) and %s (parent)",
                output_path,
                parent_output_path,
            )
            logger.info(
                "Directories exist: Local=%s, Parent=%s",
                local_output_dir.exists(),
                parent_output_dir.exists(),
            )

            start_time = time.time()

            # Generate speech using the correct method signature
            logger.info("Calling TTS engine to generate speech...")
            result = self.tts_app.generate_speech(
                text=text,
                voice_description=voice_description,
                output_path=str(output_path),
                language=language,
            )
            logger.info("TTS engine result: %s", result)

            processing_time = time.time() - start_time
            logger.info("Processing time: %.2fs", processing_time)

            # Check if output file was actually created
            file_exists = output_path.exists()
            logger.info("Output file exists: %s", file_exists)

            if result.get("success") and file_exists:
                logger.info("SUCCESS! Audio file created at: %s", output_path)

                # Copy the file to parent media directory for web access
                try:
                    shutil.copy2(output_path, parent_output_path)
                    logger.info(
                        "Copied file to parent media directory: %s", parent_output_path
                    )
                except (IOError, OSError, PermissionError) as copy_error:
                    logger.error(
                        "Failed to copy file to parent directory: %s", copy_error
                    )

                self.generations[generation_id].update(
                    {
                        "status": "completed",
                        "output_file_url": f"/media/tts_output/{output_filename}",
                        "processing_time": processing_time,
                        "completed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }
                )
                logger.info(
                    "Updated generation status to 'completed' with URL: /media/tts_output/%s",
                    output_filename,
                )

                # Double-check the parent file exists
                parent_file_exists = parent_output_path.exists()
                logger.info(
                    "Parent file exists: %s, Size: %s bytes",
                    parent_file_exists,
                    parent_output_path.stat().st_size if parent_file_exists else "N/A",
                )
            else:
                # If the engine says success but the file wasn't created, handle it
                if result.get("success") and not file_exists:
                    error_message = (
                        "TTS engine reported success but no audio file was created"
                    )
                    logger.error(error_message)
                    result["success"] = False
                    result["error"] = error_message

                logger.error("FAILED! Error: %s", result.get("error", "Unknown error"))
                error_msg = result.get("error", "Unknown error")
                self.generations[generation_id].update(
                    {
                        "status": "failed",
                        "error_message": error_msg,
                        "completed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }
                )

        except (ValueError, IOError, RuntimeError, OSError) as e:
            logger.exception("Exception during speech generation: %s", e)
            error_msg = str(e)
            self.generations[generation_id].update(
                {
                    "status": "failed",
                    "error_message": error_msg,
                    "completed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                }
            )

    # pylint: enable=too-many-locals,too-many-statements


# Global TTS interface instance
tts_interface = TTSInterface()

# Create media directory if it doesn't exist
media_dir = Path("media")
media_dir.mkdir(exist_ok=True)
(media_dir / "tts_output").mkdir(exist_ok=True)

# Check if FFmpeg binaries are in expected location
bin_dir = Path(__file__).parent.parent.parent / "bin"
if bin_dir.exists():
    # Add bin directory to PATH for ffmpeg access
    import os
    os.environ["PATH"] = f"{bin_dir};{os.environ['PATH']}"

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the main web interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>TTS Storytelling - FastAPI</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                color: #333;
            }

            .container {
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
            }

            .header {
                text-align: center;
                margin-bottom: 40px;
                color: white;
            }

            .header h1 {
                font-size: 2.5rem;
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }

            .header p {
                font-size: 1.2rem;
                opacity: 0.9;
            }

            .main-content {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 30px;
                margin-bottom: 30px;
            }

            .card {
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                transition: transform 0.3s ease;
            }

            .card:hover {
                transform: translateY(-5px);
            }

            .form-group {
                margin-bottom: 20px;
            }

            .form-group label {
                display: block;
                margin-bottom: 8px;
                font-weight: 600;
                color: #555;
            }

            .form-control {
                width: 100%;
                padding: 12px;
                border: 2px solid #e1e5e9;
                border-radius: 8px;
                font-size: 16px;
                transition: border-color 0.3s ease;
            }

            .form-control:focus {
                outline: none;
                border-color: #667eea;
            }

            textarea.form-control {
                resize: vertical;
                min-height: 100px;
            }

            .btn {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                width: 100%;
            }

            .btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            }

            .btn:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }

            .status {
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 20px;
                font-weight: 600;
            }

            .status.success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }

            .status.error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }

            .status.info {
                background: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }

            .audio-player {
                width: 100%;
                margin-top: 20px;
            }

            .generation-info {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 8px;
                margin-top: 20px;
            }

            .generation-info h4 {
                margin-bottom: 10px;
                color: #495057;
            }

            .generation-info p {
                margin-bottom: 5px;
                color: #6c757d;
            }

            .loading {
                display: none;
                text-align: center;
                padding: 20px;
            }

            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 0 auto 10px;
            }

            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }

            .voice-templates {
                margin-top: 20px;
            }

            .template-item {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 10px;
                cursor: pointer;
                transition: background-color 0.3s ease;
            }

            .template-item:hover {
                background: #e9ecef;
            }

            .template-item h5 {
                margin-bottom: 5px;
                color: #495057;
            }

            .template-item p {
                color: #6c757d;
                font-size: 14px;
            }

            @media (max-width: 768px) {
                .main-content {
                    grid-template-columns: 1fr;
                }
                
                .header h1 {
                    font-size: 2rem;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎙️ TTS Storytelling (FastAPI)</h1>
                <p>Transform text into natural speech with customizable voices</p>
            </div>

            <div class="main-content">
                <!-- Input Form -->
                <div class="card">
                    <h2>Generate Speech</h2>
                    <form id="ttsForm">
                        <div class="form-group">
                            <label for="text">Text to Convert:</label>
                            <textarea 
                                id="text" 
                                name="text" 
                                class="form-control" 
                                placeholder="Enter your text here..."
                                maxlength="1000"
                                required
                            ></textarea>
                            <small>Max 1000 characters</small>
                        </div>

                        <div class="form-group">
                            <label for="voiceDescription">Voice Description:</label>
                            <textarea 
                                id="voiceDescription" 
                                name="voice_description" 
                                class="form-control" 
                                placeholder="Describe the voice characteristics (e.g., 'A male speaker with deep, calm voice')"
                                required
                            ></textarea>
                        </div>

                        <div class="form-group">
                            <label for="language">Language (Optional):</label>
                            <select id="language" name="language" class="form-control">
                                <option value="">Auto-detect</option>
                                <option value="hindi">Hindi</option>
                                <option value="english">English</option>
                                <option value="bengali">Bengali</option>
                                <option value="tamil">Tamil</option>
                                <option value="telugu">Telugu</option>
                                <option value="marathi">Marathi</option>
                                <option value="gujarati">Gujarati</option>
                                <option value="kannada">Kannada</option>
                                <option value="malayalam">Malayalam</option>
                                <option value="punjabi">Punjabi</option>
                                <option value="urdu">Urdu</option>
                            </select>
                        </div>

                        <button type="submit" class="btn" id="generateBtn">
                            Generate Speech
                        </button>
                    </form>

                    <div class="loading" id="loading">
                        <div class="spinner"></div>
                        <p>Generating speech... Please wait.</p>
                    </div>
                </div>

                <!-- Results -->
                <div class="card">
                    <h2>Results</h2>
                    <div id="status"></div>
                    <div id="audioContainer"></div>
                    <div id="generationInfo"></div>
                </div>
            </div>

            <!-- Voice Templates -->
            <div class="card">
                <h2>Voice Templates</h2>
                <p>Click on a template to use its voice description:</p>
                <div class="voice-templates" id="voiceTemplates">
                    <div class="template-item" onclick="useTemplate('A male speaker narrates a story in a deep, calm, and engaging voice with a moderate pace. The audio quality is very clear.')">
                        <h5>Narrator (Male)</h5>
                        <p>Deep, calm voice perfect for storytelling</p>
                    </div>
                    <div class="template-item" onclick="useTemplate('A female speaker tells a story in a happy and expressive tone, with a slightly fast pace.')">
                        <h5>Storyteller (Female)</h5>
                        <p>Happy and expressive voice for children's stories</p>
                    </div>
                    <div class="template-item" onclick="useTemplate('An elderly man speaks in a slow, wise, and gentle voice.')">
                        <h5>Wise Elder</h5>
                        <p>Slow, wise voice for traditional tales</p>
                    </div>
                    <div class="template-item" onclick="useTemplate('A young woman whispers a secret in a soft, low-pitched voice.')">
                        <h5>Whisper</h5>
                        <p>Soft, intimate voice for secrets and mysteries</p>
                    </div>
                </div>
            </div>
        </div>

        <script>
            let currentGenerationId = null;
            let statusCheckInterval = null;

            document.getElementById('ttsForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const formData = new FormData(this);
                const data = {
                    text: formData.get('text'),
                    voice_description: formData.get('voice_description'),
                    language: formData.get('language') || null
                };

                // Show loading
                document.getElementById('loading').style.display = 'block';
                document.getElementById('generateBtn').disabled = true;
                clearStatus();

                try {
                    const response = await fetch('/api/generate/', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(data)
                    });

                    const result = await response.json();

                    if (response.ok) {
                        currentGenerationId = result.id;
                        showStatus('TTS generation started! Checking status...', 'info');
                        startStatusCheck();
                    } else {
                        showStatus('Error: ' + (result.detail || 'Failed to start generation'), 'error');
                    }
                } catch (error) {
                    showStatus('Error: ' + error.message, 'error');
                } finally {
                    document.getElementById('loading').style.display = 'none';
                    document.getElementById('generateBtn').disabled = false;
                }
            });

            function startStatusCheck() {
                if (statusCheckInterval) {
                    clearInterval(statusCheckInterval);
                }
                
                statusCheckInterval = setInterval(async () => {
                    if (!currentGenerationId) return;
                    
                    try {
                        const response = await fetch(`/api/generations/${currentGenerationId}/status/`);
                        const result = await response.json();
                        
                        if (response.ok) {
                            updateStatus(result);
                            
                            if (result.status === 'completed' || result.status === 'failed') {
                                clearInterval(statusCheckInterval);
                                statusCheckInterval = null;
                            }
                        }
                    } catch (error) {
                        console.error('Status check error:', error);
                    }
                }, 2000);
            }

            function updateStatus(data) {
                const statusDiv = document.getElementById('status');
                const audioContainer = document.getElementById('audioContainer');
                const generationInfo = document.getElementById('generationInfo');

                if (data.status === 'completed') {
                    showStatus('Speech generated successfully!', 'success');
                    
                    if (data.output_file_url) {
                        audioContainer.innerHTML = `
                            <audio controls class="audio-player">
                                <source src="${data.output_file_url}" type="audio/wav">
                                Your browser does not support the audio element.
                            </audio>
                        `;
                    }
                    
                    generationInfo.innerHTML = `
                        <div class="generation-info">
                            <h4>Generation Details</h4>
                            <p><strong>Processing Time:</strong> ${data.processing_time ? data.processing_time.toFixed(2) + 's' : 'N/A'}</p>
                            <p><strong>Created:</strong> ${new Date(data.created_at).toLocaleString()}</p>
                            <p><strong>Completed:</strong> ${data.completed_at ? new Date(data.completed_at).toLocaleString() : 'N/A'}</p>
                        </div>
                    `;
                } else if (data.status === 'failed') {
                    showStatus('Generation failed: ' + (data.error_message || 'Unknown error'), 'error');
                } else if (data.status === 'processing') {
                    showStatus('Processing... Please wait.', 'info');
                } else {
                    showStatus('Status: ' + data.status, 'info');
                }
            }

            function showStatus(message, type) {
                const statusDiv = document.getElementById('status');
                statusDiv.innerHTML = `<div class="status ${type}">${message}</div>`;
            }

            function clearStatus() {
                document.getElementById('status').innerHTML = '';
                document.getElementById('audioContainer').innerHTML = '';
                document.getElementById('generationInfo').innerHTML = '';
            }

            function useTemplate(description) {
                document.getElementById('voiceDescription').value = description;
            }

            // Check TTS availability on page load
            window.addEventListener('load', async () => {
                try {
                    const response = await fetch('/api/info/');
                    const info = await response.json();
                    
                    if (!info.tts_available) {
                        showStatus('Warning: TTS engine is not available. Please check the installation.', 'error');
                    }
                } catch (error) {
                    console.error('Failed to check TTS availability:', error);
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/health")
async def health_check():
    """Health check endpoint for service monitoring."""
    return {
        "status": "healthy",
        "service": "tts-storytelling-api",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "tts_available": TTS_AVAILABLE,
    }


@app.get("/api/info", response_model=APIInfo)
async def api_info():
    """Get API information."""
    print(f"API Info called - TTS_AVAILABLE: {TTS_AVAILABLE}")

    # Get engine type if available
    engine_type = None
    if (
        tts_interface.tts_app
        and hasattr(tts_interface.tts_app, "tts_engine")
        and tts_interface.tts_app.tts_engine
    ):
        engine_type = tts_interface.tts_app.tts_engine.engine_type

    return APIInfo(
        name="TTS Storytelling API",
        version="1.0.0",
        description="Text-to-Speech API for storytelling with voice customization",
        tts_available=TTS_AVAILABLE,
        engine_type=engine_type,
        supported_languages=[
            "hindi",
            "bengali",
            "tamil",
            "telugu",
            "marathi",
            "gujarati",
            "kannada",
            "malayalam",
            "punjabi",
            "urdu",
            "english",
            "assamese",
            "bodo",
            "dogri",
            "konkani",
            "kashmiri",
            "maithili",
            "manipuri",
            "nepali",
            "odia",
            "sanskrit",
            "santali",
            "sindhi",
        ],
        max_text_length=1000,
    )


@app.post("/api/generate/", response_model=TTSResponse)
async def generate_speech(request: TTSRequest, background_tasks: BackgroundTasks):
    """Generate speech from text."""
    generation_id = f"gen_{int(time.time())}_{hash(request.text) % 10000}"

    # Initialize generation record
    tts_interface.generations[generation_id] = {
        "id": generation_id,
        "status": "pending",
        "message": "TTS generation started",
        "output_file_url": None,
        "error_message": None,
        "processing_time": None,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "completed_at": None,
    }

    # Start background task
    background_tasks.add_task(
        tts_interface.generate_speech,
        generation_id,
        request.text,
        request.voice_description,
        request.language,
    )

    return TTSResponse(
        id=generation_id,
        status="pending",
        message="TTS generation started",
        created_at=tts_interface.generations[generation_id]["created_at"],
    )


@app.get("/api/generations/{generation_id}/status/", response_model=TTSResponse)
async def get_generation_status(generation_id: str):
    """Get the status of a TTS generation."""
    if generation_id not in tts_interface.generations:
        raise HTTPException(status_code=404, detail="Generation not found")

    generation = tts_interface.generations[generation_id]
    return TTSResponse(**generation)


@app.get("/api/generations/", response_model=List[TTSResponse])
async def list_generations():
    """List all TTS generations."""
    return [TTSResponse(**gen) for gen in tts_interface.generations.values()]


@app.get("/api/templates/", response_model=List[VoiceTemplate])
async def list_voice_templates():
    """List available voice templates."""
    return [
        VoiceTemplate(
            id=1,
            name="Narrator (Male)",
            description="Deep, calm voice perfect for storytelling",
            voice_description=(
                "A male speaker narrates a story in a deep, calm, and engaging voice"
                " with a moderate pace. The audio quality is very clear."
            ),
            language="english",
            is_active=True,
        ),
        VoiceTemplate(
            id=2,
            name="Storyteller (Female)",
            description="Happy and expressive voice for children's stories",
            voice_description=(
                "A female speaker tells a story in a happy and expressive tone,"
                "with a slightly fast pace."
            ),
            language="english",
            is_active=True,
        ),
        VoiceTemplate(
            id=3,
            name="Wise Elder",
            description="Slow, wise voice for traditional tales",
            voice_description="An elderly man speaks in a slow, wise, and gentle voice.",
            language="english",
            is_active=True,
        ),
        VoiceTemplate(
            id=4,
            name="Whisper",
            description="Soft, intimate voice for secrets and mysteries",
            voice_description="A young woman whispers a secret in a soft, low-pitched voice.",
            language="english",
            is_active=True,
        ),
    ]


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3004)
