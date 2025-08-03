#!/usr/bin/env python3
"""
Startup script for Django TTS Storytelling Web Interface.
"""

import os
import sys
import subprocess
from pathlib import Path

def setup_django():
    """Setup Django environment and run migrations."""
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
    
    # Set Django settings module
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_app.settings')
    
    # Install Django dependencies if needed
    try:
        import django
        print("✓ Django is available")
    except ImportError:
        print("Installing Django dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "django", "djangorestframework", "django-cors-headers"], check=True)
    
    # Run Django migrations
    try:
        subprocess.run([sys.executable, "manage.py", "makemigrations"], check=True)
        subprocess.run([sys.executable, "manage.py", "migrate"], check=True)
        print("✓ Django migrations completed")
    except subprocess.CalledProcessError as e:
        print(f"Warning: Django migrations failed: {e}")
    
    # Create superuser if needed
    try:
        subprocess.run([sys.executable, "manage.py", "createsuperuser", "--noinput"], 
                      input=b"admin\nadmin@example.com\nadmin123\nadmin123\n", check=False)
        print("✓ Django superuser created (admin/admin123)")
    except:
        pass

def run_django():
    """Run Django development server."""
    print("🚀 Starting Django TTS Storytelling Web Interface...")
    print("📍 Web Interface: http://localhost:8000")
    print("📍 API Documentation: http://localhost:8000/api/")
    print("📍 Admin Interface: http://localhost:8000/admin/")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run([sys.executable, "manage.py", "runserver", "0.0.0.0:8000"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Django server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start Django server: {e}")

def main():
    """Main function."""
    print("🎙️ TTS Storytelling - Django Web Interface")
    print("=" * 50)
    
    # Setup Django
    setup_django()
    
    # Run Django server
    run_django()

if __name__ == "__main__":
    main() 