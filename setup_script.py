#!/usr/bin/env python3
"""
Setup Script - TTS Storytelling Application

This script helps set up the TTS storytelling application with proper
directory structure and initial configuration.
"""

import os
import sys
import subprocess
from pathlib import Path
import shutil

def create_directories():
    """Create necessary directories for the project."""
    print("📁 Creating project directories...")
    
    directories = [
        "output/generated_audio",
        "output/logs",
        "data/voice_samples",
        "config",
        "examples",
        "tests"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ Created: {directory}")

def install_dependencies():
    """Install Python dependencies."""
    print("\n📦 Installing dependencies...")
    
    try:
        # Check if requirements.txt exists
        if not Path("requirements.txt").exists():
            print("   ❌ requirements.txt not found")
            return False
        
        # Install dependencies
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("   ✅ Dependencies installed successfully")
            return True
        else:
            print(f"   ❌ Installation failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Installation error: {e}")
        return False

def create_default_config():
    """Create default configuration file."""
    print("\n⚙️  Creating default configuration...")
    
    config_content = """# TTS Storytelling Application Configuration

tts:
  model_path: "ai4bharat/indic-parler-tts-pretrained"
  device: "auto"  # auto, cuda, cpu
  batch_size: 1
  max_text_length: 1000
  sampling_rate: 22050

voice:
  default_gender: "male"
  default_age: "adult"
  default_tone: "neutral"
  default_emotion: "neutral"
  default_pace: "moderate"
  default_pitch: "normal"
  default_clarity: "clear"

audio:
  output_format: "wav"
  quality: "high"  # low, medium, high
  normalize: true
  enhance_clarity: false
  remove_noise: false
  supported_formats: ["wav", "mp3", "flac", "ogg"]

paths:
  output_dir: "output/generated_audio"
  voice_samples_dir: "data/voice_samples"
  logs_dir: "output/logs"
  temp_dir: "temp"

logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: "tts_storytelling.log"
  max_file_size: 10485760  # 10MB
  backup_count: 5

performance:
  enable_caching: true
  cache_size: 100
  parallel_processing: false
  memory_limit: 4294967296  # 4GB

languages:
  default: "hindi"
  supported:
    - "hindi"
    - "bengali"
    - "tamil"
    - "telugu"
    - "marathi"
    - "gujarati"
    - "kannada"
    - "malayalam"
    - "punjabi"
    - "urdu"
    - "english"
    - "assamese"
    - "bodo"
    - "dogri"
    - "konkani"
    - "kashmiri"
    - "maithili"
    - "manipuri"
    - "nepali"
    - "odia"
    - "sanskrit"
    - "santali"
    - "sindhi"
"""
    
    config_file = Path("config/settings.yaml")
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print(f"   ✅ Created: {config_file}")
        return True
    except Exception as e:
        print(f"   ❌ Failed to create config: {e}")
        return False

def create_gitignore():
    """Create .gitignore file."""
    print("\n📝 Creating .gitignore...")
    
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Project specific
output/generated_audio/*.wav
output/generated_audio/*.mp3
output/logs/*.log
data/voice_samples/*
temp/

# Model files (large)
models/
*.bin
*.safetensors

# Audio files
*.wav
*.mp3
*.flac
*.ogg
*.m4a

# Configuration backups
*.backup
*.bak

# Test files
test_*.py
*_test.py
"""
    
    gitignore_file = Path(".gitignore")
    try:
        with open(gitignore_file, 'w', encoding='utf-8') as f:
            f.write(gitignore_content)
        print(f"   ✅ Created: {gitignore_file}")
        return True
    except Exception as e:
        print(f"   ❌ Failed to create .gitignore: {e}")
        return False

def run_installation_test():
    """Run the installation test script."""
    print("\n🧪 Running installation test...")
    
    try:
        result = subprocess.run([
            sys.executable, "test_installation.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("   ✅ Installation test passed")
            return True
        else:
            print(f"   ❌ Installation test failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Test error: {e}")
        return False

def print_next_steps():
    """Print next steps for the user."""
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next Steps:")
    print("1. Test the installation:")
    print("   python test_installation.py")
    print("\n2. Run the basic example:")
    print("   python examples/basic_usage.py")
    print("\n3. Use the command-line interface:")
    print("   python -m src.tts_storytelling.main --list-templates")
    print("   python -m src.tts_storytelling.main --text 'Hello world' --output test.wav")
    print("\n4. Explore voice customization:")
    print("   python -m src.tts_storytelling.main --text 'Test' --gender female --age young --tone excited")
    print("\n📚 Documentation:")
    print("   - README.md: Complete documentation")
    print("   - examples/: Usage examples")
    print("   - config/settings.yaml: Configuration options")
    print("\n⚠️  Note: The first run will download the AI4Bharat model (~3.75 GB)")
    print("   This may take some time depending on your internet connection.")

def main():
    """Main setup function."""
    print("🚀 TTS Storytelling Application - Setup")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version}")
    
    # Run setup steps
    steps = [
        ("Creating directories", create_directories),
        ("Installing dependencies", install_dependencies),
        ("Creating default config", create_default_config),
        ("Creating .gitignore", create_gitignore),
        ("Running installation test", run_installation_test)
    ]
    
    for step_name, step_func in steps:
        try:
            success = step_func()
            if not success:
                print(f"\n❌ Setup failed at: {step_name}")
                print("Please check the errors above and try again.")
                sys.exit(1)
        except Exception as e:
            print(f"\n❌ Setup failed at {step_name}: {e}")
            sys.exit(1)
    
    print_next_steps()

if __name__ == "__main__":
    main() 