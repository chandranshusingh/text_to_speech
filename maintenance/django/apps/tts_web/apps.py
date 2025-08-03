"""
Django app configuration for TTS Web Interface.
"""

from django.apps import AppConfig


class TtsWebConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tts_web'
    verbose_name = 'TTS Storytelling Web Interface' 