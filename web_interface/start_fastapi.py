#!/usr/bin/env python3
"""
Startup script for FastAPI TTS Storytelling Web Interface.
"""

import os
import sys
import subprocess
from pathlib import Path

def setup_fastapi():
    """Setup FastAPI environment."""
    # Change to web_interface directory
    os.chdir(Path(__file__).parent)
    
    # Add parent directory to Python path for imports
    parent_dir = Path(__file__).parent.parent
    if str(parent_dir) not in sys.path:
        sys.path.insert(0, str(parent_dir))
    
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✓ Running in virtual environment")
    else:
        print("⚠️ Warning: Not running in virtual environment")
    
    # Check Python version
    python_version = sys.version_info
    print(f"✓ Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version.major == 3 and python_version.minor == 10:
        print("✓ Python 3.10 detected")
    else:
        print(f"⚠️ Warning: Not using Python 3.10. Current version: {python_version.major}.{python_version.minor}")
    
    # Install FastAPI dependencies if needed
    try:
        import fastapi
        import uvicorn
        print("✓ FastAPI is available")
    except ImportError:
        print("Installing FastAPI dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn", "python-multipart"], check=True)
    
    # Create media directories
    media_dir = Path("media/tts_output")
    media_dir.mkdir(parents=True, exist_ok=True)
    print("✓ Media directories created")

def run_fastapi(port=3004):
    """Run FastAPI development server."""
    print("🚀 Starting FastAPI TTS Storytelling Web Interface...")
    print(f"📍 Web Interface: http://localhost:{port}")
    print(f"📍 API Documentation: http://localhost:{port}/docs")
    print(f"📍 Alternative API Docs: http://localhost:{port}/redoc")
    print("Press Ctrl+C to stop the server")
    
    try:
        # Import and run the FastAPI app
        sys.path.insert(0, str(Path(__file__).parent))
        from fastapi_app.main import app
        import uvicorn
        
        # Configure uvicorn with better signal handling for Windows
        config = uvicorn.Config(
            app=app,
            host="0.0.0.0",
            port=port,
            reload=False,
            log_level="info",
            access_log=False,  # Reduce logging for stability
            use_colors=False,  # Better for Windows console
            loop="asyncio"     # Explicit loop for Windows compatibility
        )
        server = uvicorn.Server(config)
        server.run()
    except KeyboardInterrupt:
        print("\n👋 FastAPI server stopped")
    except Exception as e:
        print(f"❌ Failed to start FastAPI server: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main function."""
    print("🎙️ TTS Storytelling - FastAPI Web Interface")
    print("=" * 50)
    
    # Get port from command line arguments, default to 8001
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8001
    
    # Setup FastAPI
    setup_fastapi()
    
    # Run FastAPI server
    run_fastapi(port)

if __name__ == "__main__":
    main() 