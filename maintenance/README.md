# Maintenance Directory

This directory contains files and components that are not actively used in the main application but are kept for reference or potential future use.

## Django Implementation

The project originally included both Django and FastAPI implementations. The FastAPI implementation is now the primary web interface, but the Django code is preserved here for reference.

### Django Files

- `django/start_django.py` - Django startup script
- `django/db.sqlite3` - Django SQLite database
- `django/manage.py` - Django management script
- `django/apps/django_app/` - Django application configuration
- `django/apps/tts_web/` - Django TTS web application

## Why Preserved?

These files are maintained for:
1. Reference purposes
2. Backward compatibility
3. Potential future integration
4. Educational comparison between Django and FastAPI implementations

## Using Django Implementation

If you need to use the Django implementation instead of FastAPI:

1. Copy the contents of `maintenance/django/` back to the `web_interface/` directory
2. Run Django with: `python web_interface/start_django.py`

Note: The Django implementation may require additional setup and may not be maintained with the latest features.