#!/usr/bin/env python3
"""
Test script for TTS Storytelling Web Interface.
"""

import os
import sys
import time
import requests
import subprocess
from pathlib import Path

def test_django_setup():
    """Test Django web interface setup."""
    print("🧪 Testing Django Web Interface Setup...")
    
    try:
        # Check if Django is installed
        import django
        print("✓ Django is available")
    except ImportError:
        print("❌ Django is not installed")
        return False
    
    # Check if manage.py exists
    manage_py = Path("manage.py")
    if not manage_py.exists():
        print("❌ manage.py not found")
        return False
    print("✓ manage.py found")
    
    # Check if settings module exists
    settings_file = Path("django_app/settings.py")
    if not settings_file.exists():
        print("❌ Django settings not found")
        return False
    print("✓ Django settings found")
    
    # Check if TTS web app exists
    tts_web_dir = Path("tts_web")
    if not tts_web_dir.exists():
        print("❌ TTS web app not found")
        return False
    print("✓ TTS web app found")
    
    return True

def test_fastapi_setup():
    """Test FastAPI web interface setup."""
    print("🧪 Testing FastAPI Web Interface Setup...")
    
    try:
        # Check if FastAPI is installed
        import fastapi
        import uvicorn
        print("✓ FastAPI is available")
    except ImportError:
        print("❌ FastAPI is not installed")
        return False
    
    # Check if FastAPI app exists
    fastapi_app = Path("fastapi_app/main.py")
    if not fastapi_app.exists():
        print("❌ FastAPI app not found")
        return False
    print("✓ FastAPI app found")
    
    return True

def test_web_interface_files():
    """Test web interface file structure."""
    print("🧪 Testing Web Interface File Structure...")
    
    required_files = [
        "start_django.py",
        "start_fastapi.py",
        "README.md",
        "templates/tts_web/index.html"
    ]
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✓ {file_path} found")
        else:
            print(f"❌ {file_path} not found")
            return False
    
    return True

def test_api_endpoints():
    """Test API endpoints (if servers are running)."""
    print("🧪 Testing API Endpoints...")
    
    # Test Django API (if running on port 8000)
    try:
        response = requests.get("http://localhost:8000/api/info/", timeout=5)
        if response.status_code == 200:
            print("✓ Django API is accessible")
            data = response.json()
            print(f"  - TTS Available: {data.get('tts_available', False)}")
            print(f"  - Supported Languages: {len(data.get('supported_languages', []))}")
        else:
            print("⚠️ Django API returned non-200 status")
    except requests.exceptions.RequestException:
        print("⚠️ Django API not accessible (server may not be running)")
    
    # Test FastAPI (if running on port 8001)
    try:
        response = requests.get("http://localhost:8001/api/info/", timeout=5)
        if response.status_code == 200:
            print("✓ FastAPI is accessible")
            data = response.json()
            print(f"  - TTS Available: {data.get('tts_available', False)}")
            print(f"  - Supported Languages: {len(data.get('supported_languages', []))}")
        else:
            print("⚠️ FastAPI returned non-200 status")
    except requests.exceptions.RequestException:
        print("⚠️ FastAPI not accessible (server may not be running)")

def test_tts_integration():
    """Test TTS integration."""
    print("🧪 Testing TTS Integration...")
    
    try:
        # Add src to path
        sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
        
        # Try to import TTS modules
        from tts_storytelling.main import TTSStorytellingApp
        from tts_storytelling.core.voice_customizer import VoiceCustomizer
        
        print("✓ TTS modules can be imported")
        
        # Test TTS app initialization
        try:
            tts_app = TTSStorytellingApp()
            print("✓ TTS app can be initialized")
        except Exception as e:
            print(f"⚠️ TTS app initialization failed: {e}")
        
        # Test voice customizer
        try:
            voice_customizer = VoiceCustomizer()
            templates = voice_customizer.list_voice_templates()
            print(f"✓ Voice customizer initialized with {len(templates)} templates")
        except Exception as e:
            print(f"⚠️ Voice customizer initialization failed: {e}")
            
    except ImportError as e:
        print(f"❌ TTS modules import failed: {e}")
        return False
    
    return True

def test_web_interface_startup():
    """Test web interface startup scripts."""
    print("🧪 Testing Web Interface Startup Scripts...")
    
    # Test Django startup script
    django_script = Path("start_django.py")
    if django_script.exists():
        print("✓ Django startup script found")
        try:
            # Test script syntax
            subprocess.run([sys.executable, "-m", "py_compile", str(django_script)], 
                         check=True, capture_output=True)
            print("✓ Django startup script syntax is valid")
        except subprocess.CalledProcessError:
            print("❌ Django startup script has syntax errors")
    else:
        print("❌ Django startup script not found")
    
    # Test FastAPI startup script
    fastapi_script = Path("start_fastapi.py")
    if fastapi_script.exists():
        print("✓ FastAPI startup script found")
        try:
            # Test script syntax
            subprocess.run([sys.executable, "-m", "py_compile", str(fastapi_script)], 
                         check=True, capture_output=True)
            print("✓ FastAPI startup script syntax is valid")
        except subprocess.CalledProcessError:
            print("❌ FastAPI startup script has syntax errors")
    else:
        print("❌ FastAPI startup script not found")

def main():
    """Main test function."""
    print("🎙️ TTS Storytelling Web Interface - Test Suite")
    print("=" * 60)
    
    # Change to web_interface directory
    os.chdir(Path(__file__).parent)
    
    # Run tests
    tests = [
        ("File Structure", test_web_interface_files),
        ("Django Setup", test_django_setup),
        ("FastAPI Setup", test_fastapi_setup),
        ("TTS Integration", test_tts_integration),
        ("Startup Scripts", test_web_interface_startup),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Test API endpoints (if servers are running)
    print("\nAPI Endpoints:")
    test_api_endpoints()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary:")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Web interface is ready to use.")
        print("\n🚀 To start the web interfaces:")
        print("  Django:   python start_django.py")
        print("  FastAPI:  python start_fastapi.py")
    else:
        print("⚠️ Some tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 