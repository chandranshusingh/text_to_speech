"""
URL patterns for TTS Storytelling Web Interface.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'generations', views.TTSGenerationViewSet)
router.register(r'templates', views.VoiceTemplateViewSet)

# URL patterns
urlpatterns = [
    # Web interface
    path('', views.index_view, name='index'),
    
    # API endpoints
    path('info/', views.api_info, name='api_info'),
    path('generate/', views.generate_speech_api, name='generate_speech'),
    path('generations/<int:generation_id>/status/', views.get_generation_status, name='generation_status'),
    path('generations/', views.list_generations, name='list_generations'),
    path('templates/', views.list_voice_templates, name='list_templates'),
    path('languages/', views.get_supported_languages, name='supported_languages'),
    path('', include(router.urls)),
] 