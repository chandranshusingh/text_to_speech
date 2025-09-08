# 🔧 TTS Storytelling Tools Directory

This directory contains development tools, utilities, and scripts for the TTS Storytelling application.

## 📋 Available Tools

### 🚀 Environment & Startup Tools

#### `activate_venv.ps1` / `activate_venv.sh`
Virtual environment activation scripts for Windows PowerShell and Unix systems.

**Usage:**
```bash
# Windows PowerShell
./tools/activate_venv.ps1

# Linux/Mac
source tools/activate_venv.sh
```

#### `start_tts_application.ps1`
Comprehensive application startup script with environment setup, validation, and server management.

**Features:**
- Virtual environment activation
- Dependency validation
- Environment variable setup
- FFmpeg path configuration
- Web server startup with monitoring
- Graceful shutdown handling

**Usage:**
```powershell
./tools/start_tts_application.ps1
```

---

### 🧪 Testing Tools

#### `run_mvp_tests.py`
Minimal Viable Product test runner focusing on core functionality validation.

**Usage:**
```bash
python tools/run_mvp_tests.py
```

#### `run_simplified_tests.py`  
Simplified test suite runner with focused test selection and performance optimization.

**Usage:**
```bash
python tools/run_simplified_tests.py
```

---

### 🐛 Debug & Development Tools

#### `debug_dict_conversion.py`
Debug utility for testing voice description dictionary conversion in the voice customizer.

**Purpose:**
- Test `XTTSVoiceCustomizer.parse_voice_description_dict()` method
- Validate voice parameter parsing for different voice styles
- Debug speed parameter extraction and conversion

**Usage:**
```bash
# Run from project root
python tools/debug_dict_conversion.py
```

**Expected Output:**
```
Testing dict conversion...

Storyteller dict: {'speed': 1.0, 'gender': 'neutral', ...}
Conversational dict: {'speed': 1.1, 'gender': 'neutral', ...}

Storyteller speed: 1.0
Conversational speed: 1.1
```

---

### 📁 Directory Structure

```
tools/
├── README.md                    # This documentation
├── activate_venv.ps1            # Windows venv activation
├── activate_venv.sh             # Unix venv activation  
├── start_tts_application.ps1    # Application startup script
├── run_mvp_tests.py            # MVP test runner
├── run_simplified_tests.py     # Simplified test runner
├── debug_dict_conversion.py    # Voice customizer debug tool
├── cache/                      # Tool cache directory
│   └── tts/                    # TTS-specific cache
├── logs/                       # Tool execution logs
│   └── startup_simple_*.log    # Startup script logs
├── temp/                       # Temporary files
├── venv/                       # Virtual environment (if created here)
└── web_interface/              # Web interface specific tools
    └── logs/                   # Web server logs
```

---

### 🔧 Tool Configuration

#### Environment Variables
Tools automatically configure these environment paths:
- `FFMPEG_PATH`: Path to FFmpeg binaries (`bin/` directory)
- `TTS_MODEL_PATH`: Path to cached TTS models
- `VIRTUAL_ENV`: Virtual environment path

#### Logging
- **Startup logs**: `tools/logs/startup_simple_YYYYMMDD_HHMMSS.log`
- **Tool logs**: Individual tools log to their respective log files
- **Log level**: INFO by default, DEBUG available with `--debug` flag

---

### 🚀 Quick Start Guide

#### 1. First-time setup:
```bash
# Create and activate virtual environment
python -m venv tools/venv
./tools/activate_venv.ps1  # Windows
# or
source tools/activate_venv.sh  # Unix

# Install dependencies  
pip install -r requirements.txt
```

#### 2. Start development server:
```bash
./tools/start_tts_application.ps1
```

#### 3. Run tests:
```bash
python tools/run_mvp_tests.py
```

#### 4. Debug voice customization:
```bash  
python tools/debug_dict_conversion.py
```

---

### 📝 Adding New Tools

When adding new development tools to this directory:

1. **Naming**: Use descriptive names with underscores (e.g., `debug_feature_name.py`)
2. **Documentation**: Add docstrings and usage examples
3. **Logging**: Use the standard logging configuration
4. **Error Handling**: Include proper exception handling
5. **Dependencies**: Import from `src.tts_storytelling.*` for consistency
6. **Update README**: Document new tools in this README

#### Template for new debug tools:
```python
#!/usr/bin/env python3
"""
Debug [Feature Name] - Brief description

Usage:
    python tools/debug_feature_name.py
"""

import sys
import os
# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.tts_storytelling.main import TTSStorytellingApp

def main():
    """Debug main function."""
    print("🐛 Debugging [Feature Name]...")
    # Debug implementation here
    
if __name__ == "__main__":
    main()
```

---

**🔧 Development tools for TTS Storytelling - Keep your development workflow efficient!**
