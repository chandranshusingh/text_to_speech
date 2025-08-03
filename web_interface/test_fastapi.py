#!/usr/bin/env python3
"""
Simple FastAPI test app for TTS services
"""

import sys
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI(title="TTS Test API", version="1.0.0")

@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve a simple test page."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>TTS Test API</title>
    </head>
    <body>
        <h1>TTS Test API is Running!</h1>
        <p>FastAPI is working correctly.</p>
        <p><a href="/docs">API Documentation</a></p>
    </body>
    </html>
    """

@app.get("/api/test")
async def test_api():
    """Test API endpoint."""
    return {"message": "TTS API is working!", "status": "success"}

if __name__ == "__main__":
    # Get port from command line arguments, default to 3003
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3003
    uvicorn.run(app, host="0.0.0.0", port=port) 