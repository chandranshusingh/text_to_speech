#!/usr/bin/env python3
"""
Installation Test Script - TTS Storytelling Application

This script tests the basic installation and functionality of the TTS application
without requiring the full model download.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported."""
    print("🔍 Testing module imports...")
    
    try:
        # Add src to path
        src_path = Path(__file__).parent / "src"
        sys.path.insert(0, str(src_path))
        
        # Test core imports
        from tts_storytelling.core.voice_customizer import VoiceCustomizer, VoiceParameters
        print("   ✅ Voice customizer imported successfully")
        
        from tts_storytelling.utils.config_manager import ConfigManager
        print("   ✅ Config manager imported successfully")
        
        from tts_storytelling.utils.logger import setup_logger
        print("   ✅ Logger utilities imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"   ❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        return False

def test_voice_customizer():
    """Test voice customizer functionality."""
    print("\n🎭 Testing voice customizer...")
    
    try:
        from tts_storytelling.core.voice_customizer import VoiceCustomizer
        
        # Initialize voice customizer
        customizer = VoiceCustomizer()
        print("   ✅ Voice customizer initialized")
        
        # Test voice templates
        templates = customizer.list_voice_templates()
        print(f"   ✅ Found {len(templates)} voice templates")
        
        # Test custom voice creation
        custom_voice = customizer.create_custom_voice(
            gender="female",
            age="young",
            tone="excited",
            emotion="happy"
        )
        print("   ✅ Custom voice created successfully")
        
        # Test voice description generation
        description = customizer.create_voice_description(custom_voice)
        print(f"   ✅ Voice description: {description[:50]}...")
        
        # Test validation
        validation = customizer.validate_voice_parameters(custom_voice)
        print(f"   ✅ Voice validation completed (valid: {validation['valid']})")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Voice customizer test failed: {e}")
        return False

def test_config_manager():
    """Test configuration manager functionality."""
    print("\n⚙️  Testing configuration manager...")
    
    try:
        from tts_storytelling.utils.config_manager import ConfigManager
        
        # Initialize config manager
        config_manager = ConfigManager()
        print("   ✅ Config manager initialized")
        
        # Test default config
        config = config_manager.load_config()
        print("   ✅ Default configuration loaded")
        
        # Test setting retrieval
        tts_config = config_manager.get_tts_config()
        print(f"   ✅ TTS config retrieved: {len(tts_config)} settings")
        
        # Test setting modification
        success = config_manager.set_setting('voice.default_gender', 'female')
        print(f"   ✅ Setting modification: {'success' if success else 'failed'}")
        
        # Test validation
        validation = config_manager.validate_config()
        print(f"   ✅ Config validation completed (valid: {validation['valid']})")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Config manager test failed: {e}")
        return False

def test_logger():
    """Test logging functionality."""
    print("\n📝 Testing logging system...")
    
    try:
        from tts_storytelling.utils.logger import setup_logger, get_logger
        
        # Setup logger
        logger = setup_logger(
            name="test_logger",
            level="INFO",
            console_output=True
        )
        print("   ✅ Logger setup completed")
        
        # Test logging
        logger.info("Test log message")
        logger.warning("Test warning message")
        print("   ✅ Log messages written successfully")
        
        # Test structured logger
        from tts_storytelling.utils.logger import StructuredLogger
        structured_logger = StructuredLogger(logger)
        structured_logger.log_event(
            event_type="test_event",
            message="Test structured log",
            level="INFO"
        )
        print("   ✅ Structured logging completed")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Logger test failed: {e}")
        return False

def test_project_structure():
    """Test if project structure is correct."""
    print("\n📁 Testing project structure...")
    
    required_files = [
        "src/tts_storytelling/__init__.py",
        "src/tts_storytelling/core/__init__.py",
        "src/tts_storytelling/core/tts_engine.py",
        "src/tts_storytelling/core/voice_customizer.py",
        "src/tts_storytelling/core/audio_processor.py",
        "src/tts_storytelling/utils/__init__.py",
        "src/tts_storytelling/utils/config_manager.py",
        "src/tts_storytelling/utils/logger.py",
        "src/tts_storytelling/main.py",
        "requirements.txt",
        "README.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
        else:
            print(f"   ✅ {file_path}")
    
    if missing_files:
        print(f"   ❌ Missing files: {missing_files}")
        return False
    else:
        print("   ✅ All required files present")
        return True

def test_dependencies():
    """Test if required dependencies are available."""
    print("\n📦 Testing dependencies...")
    
    required_packages = [
        'torch',
        'transformers',
        'soundfile',
        'numpy',
        'librosa',
        'pydub',
        'pyyaml',
        'rich'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"   ❌ {package} (not installed)")
    
    if missing_packages:
        print(f"\n   ⚠️  Missing packages: {missing_packages}")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("   ✅ All required packages available")
        return True

def main():
    """Run all installation tests."""
    print("🧪 TTS Storytelling Application - Installation Test")
    print("=" * 60)
    
    tests = [
        ("Project Structure", test_project_structure),
        ("Dependencies", test_dependencies),
        ("Module Imports", test_imports),
        ("Voice Customizer", test_voice_customizer),
        ("Config Manager", test_config_manager),
        ("Logger", test_logger)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"   ❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is successful.")
        print("\nNext steps:")
        print("1. Run: python examples/basic_usage.py")
        print("2. Or use CLI: python -m src.tts_storytelling.main --list-templates")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Check file permissions and paths")
        print("3. Ensure Python version is 3.8+")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 