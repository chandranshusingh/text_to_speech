# Static Files Directory

# Media Directory Structure

This directory structure has been consolidated. Audio files are now stored in the main `media/` directory structure:

- `media/audio/` - Generated TTS audio files from web interface
- `media/output/` - Generated TTS output files  
- `media/voice_samples/` - Voice sample files for TTS engines
- `media/cache/` - Cached audio files

## Audio File Management

Generated audio files are automatically:
- Stored in the `media/audio/` directory with unique filenames
- Served via the `/audio/{filename}` endpoint
- Cleaned up after 1 hour using background tasks
- Protected against directory traversal attacks

## Access URLs

Audio files are served directly:
- Audio files: `/audio/{filename}` (direct access)
- Static files: `/static/{filename}` (if needed)
