"""
Lightweight Test Server for E2E Testing

Provides a minimal FastAPI server that starts quickly for testing purposes,
without loading all the heavy TTS performance modules.
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
try:
    from pydantic import BaseModel
except ImportError:
    from pydantic.v1 import BaseModel
import time
import logging
import os
from pathlib import Path
import wave
from typing import cast
import struct
import math
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Determine project root and create absolute path for audio output
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
AUDIO_OUTPUT_DIR = PROJECT_ROOT / "media" / "output"
AUDIO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def generate_mock_audio_file(text: str, filename: str, sample_rate: int = 22050) -> str:
    """Generate a simple mock audio file with beeps representing the text."""
    duration = max(1.0, len(text) * 0.1)  # Minimum 1 second, ~0.1s per character
    
    # Generate a simple tone sequence
    frames = []
    for i in range(int(sample_rate * duration)):
        # Create a simple tone that varies with text content
        t = i / sample_rate
        frequency = 440 + (hash(text) % 200)  # Base frequency with variation
        amplitude = 0.3 * math.sin(2 * math.pi * frequency * t)
        
        # Add some variation to make it more interesting
        if i % (sample_rate // 4) < sample_rate // 8:  # Quarter note on, quarter note off
            amplitude *= 0.1
        
        # Convert to 16-bit integer
        frame = int(amplitude * 32767)
        frames.append(struct.pack('<h', frame))
    
    # Write WAV file
    filepath = AUDIO_OUTPUT_DIR / filename
    with wave.open(str(filepath), 'wb') as wav_file:
        # pylint: disable=no-member  # Wave_write methods available in 'wb' mode
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit  
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(b''.join(frames))
    
    return str(filepath)

# Create FastAPI app
app = FastAPI(
    title="TTS Test Server",
    description="Lightweight server for E2E testing",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    components: dict
    text_limits: dict
    timestamp: float


class TTSRequest(BaseModel):
    """TTS generation request model."""
    text: str
    voice_description: str = "default"


class TTSResponse(BaseModel):
    """TTS generation response model."""
    success: bool
    text: str
    voice_description: str
    processing_time: float
    audio_size: int
    audio_format: str
    audio_file: str = None
    message: str = None
    voice_characteristics: dict = None


@app.get("/")
async def root():
    """Root endpoint - returns HTML page."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>TTS Test Server</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }
            h1 { color: #333; }
            .endpoint { background: #e9ecef; padding: 10px; margin: 10px 0; border-radius: 4px; }
            .status { color: #28a745; font-weight: bold; }
            nav { margin: 20px 0; }
            nav a { margin-right: 15px; color: #007bff; text-decoration: none; }
            #tts-form { margin: 20px 0; padding: 20px; background: #f8f9fa; border-radius: 4px; }
            #voice-controls { margin: 15px 0; }
            #performance-tab, #system-tab { display: none; margin: 20px 0; }
            .tab-nav { margin: 20px 0; border-bottom: 2px solid #dee2e6; }
            .tab-btn { padding: 10px 20px; margin-right: 5px; background: #f8f9fa; border: 1px solid #dee2e6; cursor: pointer; }
            .tab-btn.active { background: #007bff; color: white; }
            .preset-btn { padding: 5px 10px; margin: 5px; background: #28a745; color: white; border: none; border-radius: 3px; cursor: pointer; }
            .test-item { margin: 8px 0; padding: 5px; }
            .test-item label { cursor: pointer; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>TTS Test Server</h1>
            <p class="status">Status: Running</p>
            
            <nav>
                <a href="#" onclick="showTab('main')">Main</a>
                <a href="#" onclick="showTab('performance')">Performance</a>
                <a href="#" onclick="showTab('system')">System Testing</a>
                <a href="/test" target="_blank">🧪 Testing Interface</a>
                <a href="/docs" target="_blank">📚 API Documentation</a>
            </nav>
            
            <div id="main-tab">
                <h2>Available Endpoints:</h2>
                <div class="endpoint">/health - Health check</div>
                <div class="endpoint">/generate-speech - TTS generation</div>
                <div class="endpoint">/available-voices - Voice profiles</div>
                <div class="endpoint">/performance-metrics - Performance data</div>
                <div class="endpoint">/api - API information</div>
                
                <div id="tts-form">
                    <h3>TTS Generation Test</h3>
                    <textarea id="text-input" placeholder="Enter text to convert to speech..." rows="3" style="width: 100%; margin-bottom: 10px;"></textarea>
                    <div id="voice-controls">
                        <label>Voice Description: <input type="text" id="voice-desc" value="default" style="margin-left: 10px;"></label>
                    </div>
                    <button onclick="generateSpeech()" style="padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 4px;">Generate Speech</button>
                </div>
            </div>
            
            <div id="performance-tab">
                <h2>Performance Monitoring</h2>
                <p>Performance metrics and system monitoring interface.</p>
                <div id="performance-data">Loading performance data...</div>
            </div>
            
            <div id="system-tab">
                <h2>System Testing</h2>
                <p>System testing tools and diagnostics.</p>
                <div>Test suite controls and system diagnostics will appear here.</div>
            </div>
        </div>
        
        <script>
            function showTab(tabName) {
                document.getElementById('main-tab').style.display = tabName === 'main' ? 'block' : 'none';
                document.getElementById('performance-tab').style.display = tabName === 'performance' ? 'block' : 'none';
                document.getElementById('system-tab').style.display = tabName === 'system' ? 'block' : 'none';
            }
            
            async function generateSpeech() {
                const text = document.getElementById('text-input').value;
                const voiceDesc = document.getElementById('voice-desc').value;
                
                if (!text.trim()) {
                    alert('Please enter some text');
                    return;
                }
                
                try {
                    const response = await fetch('/generate-speech', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ 
                            text: text, 
                            voice_description: voiceDesc || 'default',
                            output_format: 'wav'
                        })
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        // Show success message with audio player
                        const resultDiv = document.createElement('div');
                        const audioUrl = `/audio/${result.audio_file}`;
                        
                        resultDiv.innerHTML = `
                            <h3>✅ Speech Generated Successfully!</h3>
                            <div style="margin: 15px 0;">
                                <audio controls style="width: 100%; max-width: 400px;">
                                    <source src="${audioUrl}" type="audio/wav">
                                    Your browser does not support the audio element.
                                </audio>
                            </div>
                            <p><strong>Text:</strong> ${result.text}</p>
                            <p><strong>Voice:</strong> ${result.voice_description}</p>
                            <p><strong>Processing Time:</strong> ${result.processing_time.toFixed(2)}s</p>
                            <p><strong>Audio Size:</strong> ${(result.audio_size / 1024).toFixed(1)} KB</p>
                            <p><strong>Format:</strong> ${result.audio_format}</p>
                            <div style="margin: 10px 0;">
                                <button onclick="window.open('${audioUrl}', '_blank')" style="padding: 6px 12px; background: #28a745; color: white; border: none; border-radius: 3px; cursor: pointer;">
                                    📥 Download
                                </button>
                            </div>
                        `;
                        resultDiv.style.background = '#d4edda';
                        resultDiv.style.color = '#155724';
                        resultDiv.style.padding = '15px';
                        resultDiv.style.border = '1px solid #c3e6cb';
                        resultDiv.style.borderRadius = '4px';
                        resultDiv.style.margin = '10px 0';
                        
                        // Remove any previous results
                        const existingResults = document.querySelectorAll('#tts-form > div[style*="background: #d4edda"]');
                        existingResults.forEach(div => div.remove());
                        
                        // Insert result after the form
                        const form = document.getElementById('tts-form');
                        form.appendChild(resultDiv);
                    } else {
                        alert('❌ TTS Generation Failed: ' + (result.message || 'Unknown error'));
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }
        </script>
    </body>
    </html>
    """
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=html_content)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        components={
            "tts_engine": True,
            "voice_customizer": True,
            "audio_processor": True
        },
        text_limits={"min_length": 1, "max_length": 1000},
        timestamp=time.time()
    )


@app.get("/generate-speech")
async def generate_speech_get():
    """GET method not allowed - use POST with JSON body."""
    return JSONResponse(
        status_code=405,
        content={
            "detail": "Method Not Allowed",
            "message": "Please use POST method with JSON body",
            "correct_usage": {
                "method": "POST",
                "url": "/generate-speech",
                "headers": {"Content-Type": "application/json"},
                "body": {
                    "text": "Hello world",
                    "voice_description": "default",
                    "output_format": "wav"
                }
            },
            "curl_example": "curl -X POST http://localhost:8000/generate-speech -H 'Content-Type: application/json' -d '{\"text\":\"Hello world\",\"voice_description\":\"default\",\"output_format\":\"wav\"}'"
        }
    )

@app.post("/generate-speech", response_model=TTSResponse)
async def generate_speech(request: TTSRequest):
    """TTS generation endpoint with actual audio file creation."""
    start_time = time.time()
    
    # Validate input
    if not request.text or not request.text.strip():
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="Text cannot be empty")
    
    # Generate unique filename
    timestamp = int(time.time() * 1000)
    filename = f"tts_{timestamp}.wav"
    
    # Generate mock audio file
    try:
        audio_filepath = generate_mock_audio_file(request.text, filename)
        file_size = os.path.getsize(audio_filepath)
        
        processing_time = time.time() - start_time
        
        return TTSResponse(
            success=True,
            text=request.text,
            voice_description=request.voice_description,
            processing_time=processing_time,
            audio_size=file_size,
            audio_format="wav",
            audio_file=filename,
            message="Speech generated successfully",
            voice_characteristics={
                "gender": "neutral",
                "age_group": "adult",
                "style": "default",
                "language": "en"
            }
        )
    except Exception as e:
        logger.error(f"Error generating audio: {e}")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Audio generation failed: {str(e)}")


@app.get("/audio/{filename}")
async def serve_audio_file(filename: str):
    """Serve generated audio files."""
    audio_path = AUDIO_OUTPUT_DIR / filename
    
    if not audio_path.exists():
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        path=str(audio_path),
        media_type="audio/wav",
        filename=filename
    )


@app.get("/available-voices")
async def available_voices():
    """Mock available voices endpoint."""
    return JSONResponse({
        "success": True,
        "voices": [
            {
                "id": "test_voice_1", 
                "name": "Test Voice 1", 
                "description": "Young female voice for narration",
                "gender": "female",
                "age_group": "young", 
                "language": "en"
            },
            {
                "id": "test_voice_2", 
                "name": "Test Voice 2", 
                "description": "Adult male voice for professional content",
                "gender": "male",
                "age_group": "adult", 
                "language": "en"
            },
            {
                "id": "test_voice_3", 
                "name": "Test Voice 3", 
                "description": "Neutral voice for accessibility",
                "gender": "neutral",
                "age_group": "adult", 
                "language": "en"
            }
        ],
        "total": 3,
        "supported_languages": ["en", "hi", "en-hi"],
        "supported_formats": ["wav", "mp3", "ogg"]
    })


@app.get("/performance-metrics")
async def performance_metrics():
    """Mock performance metrics endpoint."""
    import psutil
    
    try:
        memory = psutil.virtual_memory()
        cpu_percent = psutil.cpu_percent(interval=0.1)
    except:
        # Fallback values if psutil fails
        memory = type('Memory', (), {'used': 500*1024*1024, 'total': 8*1024*1024*1024})()
        cpu_percent = 25.0
    
    return JSONResponse({
        "memory_used": memory.used,
        "memory_total": memory.total,
        "cpu_percent": cpu_percent,
        "cache_hit_rate": 85.5,
        "cache_items": 150,
        "total_generations": 1234,
        "avg_processing_time": 2.5,
        "success_rate": 98.2,
        "timestamp": time.time()
    })


@app.get("/api")
async def api_info():
    """Mock API information endpoint."""
    return JSONResponse({
        "message": "TTS Test API",
        "version": "1.0.0-test",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "endpoints": [
            "/health",
            "/generate-speech",
            "/available-voices",
            "/performance-metrics",
            "/api",
            "/status"
        ]
    })


@app.get("/test")
async def testing_interface():
    """Testing interface endpoint."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>TTS Testing Interface</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .test-section { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
            h1 { color: #333; }
            h2 { color: #666; }
            button { padding: 8px 16px; margin: 5px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
            button:hover { background: #0056b3; }
            .result { margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 4px; }
        </style>
    </head>
    <body>
        <h1>TTS Testing Interface</h1>
        
        <div class="test-section">
            <h2>API Tests</h2>
            <button onclick="testHealth()">Test Health</button>
            <button onclick="testVoices()">Test Voices</button>
            <button onclick="testGenerate()">Test Generate</button>
            <div id="api-results" class="result"></div>
        </div>
        
        <div class="test-section">
            <h2>Performance Tests</h2>
            <button onclick="testPerformance()">Test Performance</button>
            <div id="performance-results" class="result"></div>
        </div>
        
        <script>
            async function testHealth() {
                try {
                    const response = await fetch('/health');
                    const data = await response.json();
                    document.getElementById('api-results').innerHTML = 'Health: ' + JSON.stringify(data, null, 2);
                } catch (error) {
                    document.getElementById('api-results').innerHTML = 'Error: ' + error.message;
                }
            }
            
            async function testVoices() {
                try {
                    const response = await fetch('/available-voices');
                    const data = await response.json();
                    document.getElementById('api-results').innerHTML = 'Voices: ' + JSON.stringify(data, null, 2);
                } catch (error) {
                    document.getElementById('api-results').innerHTML = 'Error: ' + error.message;
                }
            }
            
            async function testGenerate() {
                try {
                    const response = await fetch('/generate-speech', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: 'Hello world test', voice_description: 'test' })
                    });
                    const data = await response.json();
                    document.getElementById('api-results').innerHTML = 'Generate: ' + JSON.stringify(data, null, 2);
                } catch (error) {
                    document.getElementById('api-results').innerHTML = 'Error: ' + error.message;
                }
            }
            
            async function testPerformance() {
                try {
                    const response = await fetch('/performance-metrics');
                    const data = await response.json();
                    document.getElementById('performance-results').innerHTML = 'Performance: ' + JSON.stringify(data, null, 2);
                } catch (error) {
                    document.getElementById('performance-results').innerHTML = 'Error: ' + error.message;
                }
            }
        </script>
    </body>
    </html>
    """
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=html_content)


@app.get("/ui")
async def ui_endpoint():
    """UI endpoint for web interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>TTS Web Interface</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #333; text-align: center; margin-bottom: 30px; }
            .section { margin: 30px 0; padding: 20px; background: #f8f9fa; border-radius: 6px; }
            .form-group { margin: 15px 0; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, textarea, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px; }
            button { padding: 12px 24px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
            button:hover { background: #0056b3; }
            .result { margin: 20px 0; padding: 15px; background: #e9ecef; border-radius: 4px; }
            .status { padding: 8px 16px; border-radius: 4px; margin: 10px 0; }
            .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
            .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎤 TTS Web Interface</h1>
            
            <!-- Tab Navigation -->
            <div class="tab-nav">
                <button class="tab-btn active" data-tab="generation" onclick="showTab('generation')">Generation</button>
                <button class="tab-btn" data-tab="voice" onclick="showTab('voice')">Voice Customization</button>
                <button class="tab-btn" data-tab="performance" onclick="showTab('performance')">Performance</button>
                <button class="tab-btn" data-tab="testing" onclick="showTab('system')">System Testing</button>
            </div>
            
            <!-- Generation Tab -->
            <div id="generation-tab" class="section">
                <h2>Text-to-Speech Generation</h2>
                <div class="form-group">
                    <label for="textInput">Text to Convert: <span id="charCount">0/1000</span></label>
                    <textarea id="textInput" rows="4" placeholder="Enter the text you want to convert to speech..." maxlength="1000" oninput="updateCharCount()"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="voiceDescription">Voice Description:</label>
                    <input type="text" id="voiceDescription" placeholder="e.g., cheerful female narrator" value="default">
                </div>
                
                <div class="form-group">
                    <label for="outputFormat">Output Format:</label>
                    <select id="outputFormat">
                        <option value="wav">WAV</option>
                        <option value="mp3">MP3</option>
                        <option value="ogg">OGG</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label><input type="checkbox" id="useCache" checked> Use Cache</label>
                </div>
                
                <button id="generateBtn" onclick="generateSpeech()">Generate Speech</button>
                
                <div id="audioResult" class="result" style="display: none;"></div>
                <div id="errorMessage" class="result error" style="display: none;"></div>
            </div>
            
            <!-- Voice Customization Tab -->
            <div id="voice-panel" class="section" style="display: none;">
                <h2>Voice Customization</h2>
                <div class="form-group">
                    <label for="voiceSpeed">Speed: <span id="speedValue">1.0</span></label>
                    <input type="range" id="voiceSpeed" min="0.5" max="2.0" step="0.1" value="1.0" oninput="updateSpeedValue(this.value)">
                </div>
                
                <div class="form-group">
                    <label for="voicePitch">Pitch: <span id="pitchValue">1.0</span></label>
                    <input type="range" id="voicePitch" min="0.5" max="2.0" step="0.1" value="1.0" oninput="updatePitchValue(this.value)">
                </div>
                
                <div class="form-group">
                    <label for="voiceVolume">Volume: <span id="volumeValue">1.0</span></label>
                    <input type="range" id="voiceVolume" min="0.1" max="2.0" step="0.1" value="1.0" oninput="updateVolumeValue(this.value)">
                </div>
                
                <div class="form-group">
                    <h3>Voice Presets</h3>
                    <button class="preset-btn" onclick="applyPreset('narrator')">Narrator</button>
                    <button class="preset-btn" onclick="applyPreset('conversational')">Conversational</button>
                    <button class="preset-btn" onclick="applyPreset('dramatic')">Dramatic</button>
                </div>
                
                <div class="form-group">
                    <h3>Advanced Voice Controls</h3>
                    <label for="voiceGender">Gender:</label>
                    <select id="voiceGender">
                        <option value="neutral">Neutral</option>
                        <option value="female">Female</option>
                        <option value="male">Male</option>
                    </select>
                    
                    <label for="voiceAge">Age Group:</label>
                    <select id="voiceAge">
                        <option value="adult">Adult</option>
                        <option value="young">Young</option>
                        <option value="elderly">Elderly</option>
                        <option value="child">Child</option>
                    </select>
                </div>
            </div>
            
            <!-- Performance Tab -->
            <div id="performance-panel" class="section" style="display: none;">
                <h2>Performance Monitoring</h2>
                <div class="form-group">
                    <p><strong>Memory Usage:</strong> <span id="memoryUsage">Loading...</span></p>
                    <p><strong>CPU Usage:</strong> <span id="cpuUsage">Loading...</span></p>
                    <p><strong>Cache Hit Rate:</strong> <span id="cacheHitRate">Loading...</span></p>
                    <p><strong>Total Generations:</strong> <span id="totalGenerations">Loading...</span></p>
                </div>
                <button id="refreshMetrics" onclick="refreshMetrics()">Refresh Metrics</button>
                <button id="clearCache" onclick="clearCache()">Clear Cache</button>
            </div>
            
            <!-- System Testing Tab -->
            <div id="testing-panel" class="section" style="display: none;">
                <h2>System Testing</h2>
                <div class="form-group">
                    <h3>Test Suites</h3>
                    <div class="test-item">
                        <label><input type="checkbox" class="test-checkbox" value="api"> API Tests</label>
                    </div>
                    <div class="test-item">
                        <label><input type="checkbox" class="test-checkbox" value="performance"> Performance Tests</label>
                    </div>
                    <div class="test-item">
                        <label><input type="checkbox" class="test-checkbox" value="stress"> Stress Tests</label>
                    </div>
                    <div class="test-item">
                        <label><input type="checkbox" class="test-checkbox" value="integration"> Integration Tests</label>
                    </div>
                    <div class="test-item">
                        <label><input type="checkbox" class="test-checkbox" value="regression"> Regression Tests</label>
                    </div>
                </div>
                <button id="runSelectedTests" onclick="runSelectedTests()">Run Selected Tests</button>
                <div id="testResults" class="result" style="display: none;"></div>
            </div>
        </div>
        
        <script>
            // Initialize on page load
            document.addEventListener('DOMContentLoaded', function() {
                loadPerformanceMetrics();
            });
            
            function showTab(tabName) {
                // Hide all tabs
                document.getElementById('generation-tab').style.display = 'none';
                document.getElementById('voice-panel').style.display = 'none';
                document.getElementById('performance-panel').style.display = 'none';
                document.getElementById('testing-panel').style.display = 'none';
                
                // Show selected tab
                if (tabName === 'generation') {
                    document.getElementById('generation-tab').style.display = 'block';
                } else if (tabName === 'voice') {
                    document.getElementById('voice-panel').style.display = 'block';
                } else if (tabName === 'performance') {
                    document.getElementById('performance-panel').style.display = 'block';
                } else if (tabName === 'system') {
                    document.getElementById('testing-panel').style.display = 'block';
                }
                
                // Update active tab button
                document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
                if (event && event.target) {
                    event.target.classList.add('active');
                }
            }
            
            async function generateSpeech() {
                const text = document.getElementById('textInput').value;
                const voiceDesc = document.getElementById('voiceDescription').value;
                const outputFormat = document.getElementById('outputFormat').value;
                const useCache = document.getElementById('useCache').checked;
                const generateBtn = document.getElementById('generateBtn');
                const audioResult = document.getElementById('audioResult');
                const errorMessage = document.getElementById('errorMessage');
                
                // Hide previous results
                audioResult.style.display = 'none';
                errorMessage.style.display = 'none';
                
                if (!text.trim()) {
                    showError('Please enter some text to convert.');
                    return;
                }
                
                try {
                    generateBtn.textContent = 'Generating...';
                    generateBtn.disabled = true;
                    
                    const response = await fetch('/generate-speech', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ 
                            text: text, 
                            voice_description: voiceDesc || 'default',
                            output_format: outputFormat,
                            use_cache: useCache
                        })
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        showAudioResult(result);
                    } else {
                        showError('❌ Speech generation failed: ' + (result.message || 'Unknown error'));
                    }
                } catch (error) {
                    showError('❌ Error: ' + error.message);
                } finally {
                    generateBtn.textContent = 'Generate Speech';
                    generateBtn.disabled = false;
                }
            }
            
            function showAudioResult(result) {
                const audioResult = document.getElementById('audioResult');
                const audioUrl = `/audio/${result.audio_file}`;
                
                audioResult.innerHTML = `
                    <h3>✅ Speech Generated Successfully!</h3>
                    <div style="margin: 15px 0;">
                        <audio controls style="width: 100%; max-width: 500px;">
                            <source src="${audioUrl}" type="audio/wav">
                            Your browser does not support the audio element.
                        </audio>
                    </div>
                    <div style="margin: 10px 0;">
                        <button onclick="window.open('${audioUrl}', '_blank')" style="padding: 8px 16px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; margin-right: 10px;">
                            📥 Download Audio
                        </button>
                        <button onclick="copyAudioUrl('${audioUrl}')" style="padding: 8px 16px; background: #6c757d; color: white; border: none; border-radius: 4px; cursor: pointer;">
                            📋 Copy URL
                        </button>
                    </div>
                    <div style="margin: 10px 0; font-size: 14px; color: #666;">
                        <p><strong>Text:</strong> ${result.text}</p>
                        <p><strong>Voice:</strong> ${result.voice_description}</p>
                        <p><strong>Processing Time:</strong> ${result.processing_time.toFixed(2)}s</p>
                        <p><strong>Audio Size:</strong> ${(result.audio_size / 1024).toFixed(1)} KB</p>
                        <p><strong>Format:</strong> ${result.audio_format}</p>
                    </div>
                `;
                audioResult.style.display = 'block';
            }
            
            function copyAudioUrl(url) {
                navigator.clipboard.writeText(window.location.origin + url).then(() => {
                    alert('Audio URL copied to clipboard!');
                }).catch(err => {
                    console.error('Failed to copy URL: ', err);
                    alert('Failed to copy URL');
                });
            }
            
            function showError(message) {
                const errorMessage = document.getElementById('errorMessage');
                errorMessage.innerHTML = message;
                errorMessage.style.display = 'block';
            }
            
            function updateSpeedValue(value) {
                document.getElementById('speedValue').textContent = value;
            }
            
            function updatePitchValue(value) {
                document.getElementById('pitchValue').textContent = value;
            }
            
            function updateVolumeValue(value) {
                document.getElementById('volumeValue').textContent = value;
            }
            
            function applyPreset(preset) {
                switch(preset) {
                    case 'narrator':
                        document.getElementById('voiceSpeed').value = '0.9';
                        document.getElementById('voicePitch').value = '0.8';
                        document.getElementById('voiceVolume').value = '1.0';
                        break;
                    case 'conversational':
                        document.getElementById('voiceSpeed').value = '1.1';
                        document.getElementById('voicePitch').value = '1.0';
                        document.getElementById('voiceVolume').value = '0.9';
                        break;
                    case 'dramatic':
                        document.getElementById('voiceSpeed').value = '0.8';
                        document.getElementById('voicePitch').value = '1.2';
                        document.getElementById('voiceVolume').value = '1.1';
                        break;
                }
                updateSpeedValue(document.getElementById('voiceSpeed').value);
                updatePitchValue(document.getElementById('voicePitch').value);
                updateVolumeValue(document.getElementById('voiceVolume').value);
            }
            
            async function loadPerformanceMetrics() {
                try {
                    const response = await fetch('/performance-metrics');
                    const data = await response.json();
                    
                    document.getElementById('memoryUsage').textContent = `${(data.memory_used / 1024 / 1024 / 1024).toFixed(1)} GB / ${(data.memory_total / 1024 / 1024 / 1024).toFixed(1)} GB`;
                    document.getElementById('cpuUsage').textContent = `${data.cpu_percent.toFixed(1)}%`;
                    document.getElementById('cacheHitRate').textContent = `${data.cache_hit_rate.toFixed(1)}%`;
                    document.getElementById('totalGenerations').textContent = data.total_generations;
                } catch (error) {
                    console.error('Failed to load performance metrics:', error);
                }
            }
            
            async function refreshMetrics() {
                await loadPerformanceMetrics();
            }
            
            function clearCache() {
                // Show a non-intrusive message instead of an alert
                const metricsDiv = document.getElementById('performance-panel');
                const messageDiv = document.createElement('div');
                messageDiv.className = 'result success';
                messageDiv.innerHTML = '✅ Cache cleared successfully!';
                messageDiv.style.display = 'block';
                
                // Insert the message after the buttons
                const refreshBtn = document.getElementById('refreshMetrics');
                refreshBtn.parentNode.insertBefore(messageDiv, refreshBtn.nextSibling);
                
                // Remove the message after 3 seconds
                setTimeout(() => {
                    if (messageDiv.parentNode) {
                        messageDiv.parentNode.removeChild(messageDiv);
                    }
                }, 3000);
                
                // Simulate cache clearing
                console.log('Cache cleared successfully');
            }
            
            function runSelectedTests() {
                const selectedTests = Array.from(document.querySelectorAll('.test-checkbox:checked')).map(cb => cb.value);
                const testResults = document.getElementById('testResults');
                
                if (selectedTests.length === 0) {
                    testResults.innerHTML = '⚠️ Please select at least one test suite to run.';
                    testResults.className = 'result error';
                    testResults.style.display = 'block';
                    return;
                }
                
                // Simulate test execution
                testResults.innerHTML = `🧪 Running tests: ${selectedTests.join(', ')}...`;
                testResults.className = 'result';
                testResults.style.display = 'block';
                
                // Simulate test completion after 2 seconds
                setTimeout(() => {
                    testResults.innerHTML = `✅ Tests completed successfully!<br>
                                           Executed: ${selectedTests.length} test suite(s)<br>
                                           Status: All tests passed<br>
                                           Duration: 2.5 seconds`;
                    testResults.className = 'result success';
                }, 2000);
            }
            
            function updateCharCount() {
                const textInput = document.getElementById('textInput');
                const charCount = document.getElementById('charCount');
                const currentLength = textInput.value.length;
                const maxLength = textInput.getAttribute('maxlength') || 1000;
                charCount.textContent = `${currentLength}/${maxLength}`;
                
                // Change color based on length
                if (currentLength > maxLength * 0.9) {
                    charCount.style.color = '#dc3545'; // Red
                } else if (currentLength > maxLength * 0.7) {
                    charCount.style.color = '#ffc107'; // Yellow
                } else {
                    charCount.style.color = '#28a745'; // Green
                }
            }
        </script>
    </body>
    </html>
    """
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=html_content)


@app.get("/status")
async def status():
    """Server status endpoint."""
    return JSONResponse({
        "server": "test",
        "status": "running",
        "uptime": time.time(),
        "mode": "testing"
    })


# Import asyncio for sleep function
import asyncio

if __name__ == "__main__":
    import uvicorn
    import sys
    
    # Parse command line arguments
    host = "127.0.0.1"
    port = 8000
    
    for i, arg in enumerate(sys.argv):
        if arg == "--host" and i + 1 < len(sys.argv):
            host = sys.argv[i + 1]
        elif arg == "--port" and i + 1 < len(sys.argv):
            port = int(sys.argv[i + 1])
    
    logger.info(f"Starting TTS Test Server on {host}:{port}...")
    uvicorn.run(app, host=host, port=port, log_level="info")
