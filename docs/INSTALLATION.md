# 🚀 Installation Guide - TTS Storytelling Application

**Last Updated:** 2025-02-08  
**Installation Version:** 2.0.0

---

## 📋 **Table of Contents**

### **🎯 Quick Navigation**
- [Quick Installation](#quick-installation)
- [Advanced Installation Methods](#advanced-installation-methods)
- [Advanced TTS System Installation](#advanced-tts-system-installation)
- [Quick Start](#quick-start)
- [Voice Examples](#voice-examples)
- [Supported Languages](#supported-languages)
- [Configuration](#configuration)
- [CLI Usage](#cli-usage)
- [Troubleshooting](#troubleshooting)
- [System Requirements](#system-requirements)
- [Verification](#verification)
- [Next Steps](#next-steps)
- [Getting Help](#getting-help)
- [Quality Comparison](#quality-comparison)

### **📁 Detailed Sections**
- [Method 1: Automated Setup](#method-1-automated-setup-recommended)
- [Method 2: Manual Installation](#method-2-manual-installation)
- [Step 1: Install Core Dependencies](#step-1-install-core-dependencies)
- [Step 2: Install TTS-Specific Dependencies](#step-2-install-tts-specific-dependencies)
- [Step 3: Create Project Structure](#step-3-create-project-structure)
- [Step 4: Run Installation Test](#step-4-run-installation-test)
- [Method 3: Using Conda](#method-3-using-conda-recommended-for-windows)
- [Method 4: Using Virtual Environment](#method-4-using-virtual-environment)
- [Method 5: Docker Installation](#method-5-docker-installation)
- [Superior Voice Quality](#superior-voice-quality-with-excellent-hindindian-language-support)
- [Step 1: Install Core Dependencies](#step-1-install-core-dependencies-1)
- [Step 2: Install Fallback Engines](#step-2-install-fallback-engines)
- [Step 3: Install Development Dependencies](#step-3-install-development-dependencies)
- [Step 4: Install All Dependencies at Once](#step-4-install-all-dependencies-at-once)
- [Test the Installation](#test-the-installation)
- [Basic Usage](#basic-usage)
- [English Voices](#english-voices)
- [Hindi Voices](#hindi-voices)
- [Language Support](#supported-languages)
- [Environment Variables](#environment-variables)
- [Configuration File](#configuration-file)
- [Basic Speech Generation](#basic-speech-generation)
- [Advanced Options](#advanced-options)
- [Common Installation Issues](#common-installation-issues)
- [Advanced TTS Issues](#advanced-tts-issues)
- [Platform-Specific Issues](#platform-specific-issues)
- [Minimum Requirements](#minimum-requirements)
- [Recommended Requirements](#recommended-requirements)
- [Installation Verification](#verification)
- [Post-Installation Steps](#next-steps)
- [Support Information](#getting-help)
- [Feature Comparison](#quality-comparison)
- [Key Improvements](#key-improvements)

---

## 🎯 **Quick Installation** {#quick-installation}

### **Method 1: Automated Setup (Recommended)** {#method-1-automated-setup-recommended}

```bash
# Run the automated setup script
python setup.py
```

This will:
- Create necessary directories
- Install dependencies
- Create default configuration
- Run installation tests

### **Method 2: Manual Installation** {#method-2-manual-installation}

#### **Step 1: Install Core Dependencies** {#step-1-install-core-dependencies}

```bash
# Install basic dependencies first
pip install -r requirements_basic.txt

# Or install packages individually
pip install torch transformers soundfile numpy scipy librosa pydub pyyaml rich tqdm psutil
```

#### **Step 2: Install TTS-Specific Dependencies** {#step-2-install-tts-specific-dependencies}

The TTS engines may have installation issues on Windows. Try these alternatives:

**Option A: Install from source**
```bash
git clone https://github.com/ai4bharat/parler-tts.git
cd parler-tts
pip install -e .
```

**Option B: Use alternative TTS libraries**
```bash
# Install alternative TTS libraries
pip install gtts  # Google Text-to-Speech
pip install pyttsx3  # Offline TTS
```

**Option C: Manual model download**
```bash
# Download the model manually
python -c "from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('ai4bharat/indic-parler-tts-pretrained')"
```

#### **Step 3: Create Project Structure** {#step-3-create-project-structure}

```bash
# Create directories
mkdir -p output/generated_audio output/logs data/voice_samples config examples tests
```

#### **Step 4: Run Installation Test** {#step-4-run-installation-test}

```bash
python test_installation.py
```

---

## 🔧 **Advanced Installation Methods** {#advanced-installation-methods}

### **Method 3: Using Conda (Recommended for Windows)** {#method-3-using-conda-recommended-for-windows}

```bash
# Create conda environment
conda create -n tts-storytelling python=3.9
conda activate tts-storytelling

# Install PyTorch with conda
conda install pytorch torchvision torchaudio -c pytorch

# Install other dependencies
pip install transformers soundfile librosa pydub pyyaml rich tqdm psutil

# Install TTS dependencies
pip install accelerate
```

### **Method 4: Using Virtual Environment** {#method-4-using-virtual-environment}

```bash
# Create virtual environment
python -m venv tts-env

# Activate environment
# On Windows:
tts-env\Scripts\activate
# On Linux/Mac:
source tts-env/bin/activate

# Install dependencies
pip install -r requirements_basic.txt
```

### **Method 5: Docker Installation** {#method-5-docker-installation}

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements_basic.txt .
RUN pip install -r requirements_basic.txt

# Copy application code
COPY . .

# Run the application
CMD ["python", "examples/basic_usage.py"]
```

---

## 🎯 **Advanced TTS System Installation** {#advanced-tts-system-installation}

### **Superior Voice Quality with Excellent Hindi/Indian Language Support** {#superior-voice-quality-with-excellent-hindindian-language-support}

This guide will help you install and set up the **Advanced TTS System** that provides:

- ✅ **Superior voice quality** using Coqui TTS and other advanced engines
- ✅ **Excellent Hindi support** and other Indian languages
- ✅ **Accurate voice selection** based on descriptions
- ✅ **Natural-sounding speech** instead of robotic voices
- ✅ **Language auto-detection** for Hindi, English, and other languages

### **Step 1: Install Core Dependencies** {#step-1-install-core-dependencies-1}

```bash
# Install superior TTS engines
pip install TTS>=0.22.0
pip install coqui-ai-tts>=0.22.0

# Install language support
pip install langdetect>=1.0.9
pip install indic-nlp-library>=0.91
pip install indic-transliteration>=1.0.0

# Install audio processing
pip install librosa>=0.10.0
pip install soundfile>=0.12.0
pip install pydub>=0.25.0

# Install other dependencies
pip install torch>=2.0.0
pip install transformers>=4.30.0
pip install accelerate>=0.20.0
```

### **Step 2: Install Fallback Engines** {#step-2-install-fallback-engines}

```bash
# Install fallback TTS engines
pip install pyttsx3>=2.90
pip install gtts>=2.3.0
```

### **Step 3: Install Development Dependencies** {#step-3-install-development-dependencies}

```bash
# Install development tools
pip install black>=23.0.0
pip install pylint>=2.17.0
pip install flake8>=6.0.0
pip install pytest>=7.4.0
```

### **Step 4: Install All Dependencies at Once** {#step-4-install-all-dependencies-at-once}

```bash
# Install everything from requirements.txt
pip install -r requirements.txt
```

---

## 🎯 **Quick Start** {#quick-start}

### **Test the Installation** {#test-the-installation}

```bash
# Run the advanced TTS test
python test_advanced_tts.py
```

Expected output:
```
🚀 Advanced TTS System Test Suite
==================================================
🧪 Testing Advanced Voice Customizer...
✅ Voice Customizer tests passed!

🧪 Testing Advanced TTS Engine...
✅ TTS Engine tests passed!

🧪 Testing Speech Generation...
✅ All speech generation tests passed!

🎉 All tests passed! The Advanced TTS System is working correctly.
```

### **Basic Usage** {#basic-usage}

```python
from src.tts_storytelling.core.tts_engine import AdvancedTTSEngine
from src.tts_storytelling.core.voice_customizer import AdvancedVoiceCustomizer

# Initialize the advanced TTS engine
engine = AdvancedTTSEngine()

# Generate high-quality speech
result = engine.generate_speech(
    text="नमस्ते, यह एक बेहतरीन TTS सिस्टम है।",
    voice_description="female storyteller",
    output_path="output/hindi_story.wav",
    language="hi"
)

if result['success']:
    print(f"✅ Speech generated: {result['output_path']}")
    print(f"🎤 Voice: {result.get('voice_summary', 'N/A')}")
    print(f"🌍 Language: {result.get('language', 'N/A')}")
```

---

## 🎤 **Voice Examples** {#voice-examples}

### **English Voices** {#english-voices}
```python
# Female storyteller
engine.generate_speech("Hello, welcome to our story.", "female storyteller")

# Elderly male sage
engine.generate_speech("Once upon a time...", "elderly male sage")

# Young female narrator
engine.generate_speech("The adventure begins!", "young female narrator")

# Mysterious male voice
engine.generate_speech("In the shadows...", "mysterious male voice")

# Playful female child
engine.generate_speech("Let's have fun!", "playful female child")
```

### **Hindi Voices** {#hindi-voices}
```python
# Hindi female storyteller
engine.generate_speech("एक समय की बात है...", "female storyteller", language="hi")

# Hindi elderly male sage
engine.generate_speech("बहुत पुराने समय में...", "elderly male sage", language="hi")

# Hindi young narrator
engine.generate_speech("एक नई कहानी शुरू होती है!", "young female narrator", language="hi")
```

---

## 🌍 **Supported Languages** {#supported-languages}

The advanced system supports:

- **English** (en) - High quality with multiple voices
- **Hindi** (hi) - Excellent support with natural pronunciation
- **Bengali** (bn) - Good support
- **Telugu** (te) - Good support
- **Marathi** (mr) - Good support
- **Tamil** (ta) - Good support
- **Gujarati** (gu) - Good support
- **Kannada** (kn) - Good support
- **Malayalam** (ml) - Good support
- **Punjabi** (pa) - Good support
- **Urdu** (ur) - Good support

---

## 🔧 **Configuration** {#configuration}

### **Environment Variables** {#environment-variables}
```bash
# Set cache directory for TTS models
export TTS_CACHE_DIR=~/.cache/tts_models

# Set language detection seed for consistent results
export LANGDETECT_SEED=0
```

### **Configuration File** {#configuration-file}
Create `config/advanced_tts_config.yml`:

```yaml
tts:
  cache_dir: ~/.cache/tts_models
  default_model: tts_models/en/vctk/vits
  fallback_engine: pyttsx3

voice:
  default_language: en
  auto_detect: true
  enhance_audio: true

audio:
  sample_rate: 22050
  normalize: true
  remove_noise: true
  enhance_clarity: true

logging:
  level: INFO
  file: logs/advanced_tts.log
```

---

## 🚀 **CLI Usage** {#cli-usage}

### **Basic Speech Generation** {#basic-speech-generation}
```bash
# Generate English speech
python -m src.tts_storytelling.main --text "Hello, world!" --voice "female storyteller"

# Generate Hindi speech
python -m src.tts_storytelling.main --text "नमस्ते, दुनिया!" --voice "elderly male sage" --language hi

# Auto-detect language
python -m src.tts_storytelling.main --text "Hello world" --voice "young female narrator"
```

### **Advanced Options** {#advanced-options}
```bash
# List available voices
python -m src.tts_storytelling.main --list-voices

# List supported languages
python -m src.tts_storytelling.main --list-languages

# Show engine information
python -m src.tts_storytelling.main --engine-info

# Disable audio enhancement
python -m src.tts_storytelling.main --text "Test" --voice "female" --no-enhance
```

---

## 🐛 **Troubleshooting** {#troubleshooting}

### **Common Installation Issues** {#common-installation-issues}

#### **Issue 1: `parler-tts` installation fails**

**Solution:**
```bash
# Try installing with specific version
pip install parler-tts==0.1.0

# Or install from source
git clone https://github.com/ai4bharat/parler-tts.git
cd parler-tts
pip install -e .
```

#### **Issue 2: PyTorch installation issues**

**Solution:**
```bash
# Install PyTorch from official source
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Or for CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### **Issue 3: Audio processing libraries fail**

**Solution:**
```bash
# Install system dependencies first (Ubuntu/Debian)
sudo apt-get install ffmpeg libsndfile1

# On Windows, download ffmpeg from https://ffmpeg.org/download.html
# Add ffmpeg to PATH environment variable
```

#### **Issue 4: Memory issues during model download**

**Solution:**
```bash
# Set environment variables to limit memory usage
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:128
export CUDA_VISIBLE_DEVICES=0

# Or use CPU-only mode
export CUDA_VISIBLE_DEVICES=""
```

### **Advanced TTS Issues** {#advanced-tts-issues}

#### **1. Coqui TTS Not Available**
```bash
# Install Coqui TTS
pip install TTS>=0.22.0

# If installation fails, use fallback
# The system will automatically use pyttsx3
```

#### **2. Language Detection Issues**
```bash
# Install language detection
pip install langdetect>=1.0.9

# Set seed for consistent results
export LANGDETECT_SEED=0
```

#### **3. Audio Quality Issues**
```bash
# Install audio processing libraries
pip install librosa>=0.10.0
pip install soundfile>=0.12.0

# Check if ffmpeg is installed (for pydub)
# Windows: Download from https://ffmpeg.org/
# Linux: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg
```

#### **4. Model Download Issues**
```bash
# Clear cache and retry
rm -rf ~/.cache/tts_models
python test_advanced_tts.py
```

### **Platform-Specific Issues** {#platform-specific-issues}

#### **Windows Issues**

1. **Visual Studio Build Tools required**
   ```bash
   # Install Visual Studio Build Tools
   # Download from: https://visualstudio.microsoft.com/downloads/
   ```

2. **Path issues with ffmpeg**
   ```bash
   # Add ffmpeg to PATH or install via conda
   conda install ffmpeg
   ```

#### **Linux Issues**

1. **Permission denied errors**
   ```bash
   # Use virtual environment or install with --user flag
   pip install --user -r requirements_basic.txt
   ```

2. **Missing system libraries**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install build-essential libsndfile1 ffmpeg
   
   # CentOS/RHEL
   sudo yum install gcc libsndfile ffmpeg
   ```

#### **macOS Issues**

1. **Homebrew dependencies**
   ```bash
   # Install via Homebrew
   brew install ffmpeg libsndfile
   ```

---

## 📋 **System Requirements** {#system-requirements}

### **Minimum Requirements** {#minimum-requirements}
- **Python**: 3.8 or higher
- **RAM**: 4GB (8GB recommended)
- **Storage**: 5GB free space
- **OS**: Windows 10+, macOS 10.14+, Ubuntu 18.04+

### **Recommended Requirements** {#recommended-requirements}
- **Python**: 3.9 or higher
- **RAM**: 8GB or higher
- **Storage**: 10GB free space
- **GPU**: NVIDIA GPU with CUDA support (optional)
- **OS**: Windows 11, macOS 12+, Ubuntu 20.04+

---

## 🔍 **Verification** {#verification}

After installation, verify the setup:

```bash
# Run installation test
python test_installation.py

# Test basic functionality
python examples/basic_usage.py

# Test CLI interface
python -m src.tts_storytelling.main --list-templates
```

---

## 📚 **Next Steps** {#next-steps}

After successful installation:

1. **Read the documentation**: `README.md`
2. **Explore examples**: `examples/basic_usage.py`
3. **Configure settings**: `config/settings.yaml`
4. **Test voice templates**: Use `--list-templates` command
5. **Generate your first audio**: Use the CLI or API

---

## 🆘 **Getting Help** {#getting-help}

If you encounter issues:

1. **Check the troubleshooting section above**
2. **Run the installation test**: `python test_installation.py`
3. **Check system requirements**
4. **Try alternative installation methods**
5. **Create an issue with detailed error information**

---

## 📊 **Quality Comparison** {#quality-comparison}

| Feature | Old System | New Advanced System |
|---------|------------|-------------------|
| Voice Quality | Robotic | Natural-sounding |
| Hindi Support | Limited | Excellent |
| Voice Selection | Inaccurate | Accurate |
| Language Detection | None | Automatic |
| Audio Enhancement | Basic | Advanced |
| Fallback Support | Poor | Comprehensive |

## 🎯 **Key Improvements** {#key-improvements}

### ✅ **Fixed Issues**
- **Female voice selection** now works correctly
- **Hindi language support** is excellent
- **Voice quality** is natural instead of robotic
- **Language auto-detection** works for Hindi and English
- **Audio enhancement** provides better quality

### 🚀 **New Features**
- **Superior TTS engines** (Coqui TTS, YourTTS)
- **Language-specific voice optimization**
- **Intelligent voice description analysis**
- **Comprehensive fallback system**
- **Advanced audio processing**

---

## 📝 **Notes**

- The TTS models (~3.75 GB) will be downloaded on first use
- GPU acceleration requires CUDA-compatible graphics card
- Some features may require additional system dependencies
- The application works offline after initial setup

---

**Happy Storytelling! 🎙️📚** 