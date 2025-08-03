"""
Django views for TTS Storytelling Web Interface.
"""

import sys
import time
import threading
from pathlib import Path
from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import TTSGeneration, VoiceTemplate
from .serializers import (
    TTSGenerationSerializer, VoiceTemplateSerializer,
    TTSGenerationRequestSerializer
)

# Add the src directory to Python path for TTS imports
SRC_PATH = str(Path(__file__).parent.parent.parent / 'src')
sys.path.insert(0, SRC_PATH)

try:
    from tts_storytelling.main import TTSStorytellingApp
    from tts_storytelling.core.voice_customizer import VoiceCustomizer
    TTS_AVAILABLE = True
except ImportError as e:
    print(f"TTS import failed: {e}")
    print("Note: This is expected if parler-tts is not installed. The web interface will still work for testing.")
    TTS_AVAILABLE = False


class TTSWebInterface:
    """Interface class for TTS functionality."""
    
    def __init__(self):
        """Initialize TTS web interface."""
        self.tts_app = None
        self.voice_customizer = None
        self._initialize_tts()
    
    def _initialize_tts(self):
        """Initialize TTS application."""
        if not TTS_AVAILABLE:
            print("TTS not available - skipping initialization")
            return
        
        try:
            print("Initializing TTS application...")
            self.tts_app = TTSStorytellingApp()
            self.voice_customizer = VoiceCustomizer()
            print("TTS application initialized successfully")
        except (ImportError, RuntimeError, OSError) as e:
            print(f"Failed to initialize TTS: {e}")
            self.tts_app = None
            self.voice_customizer = None
    
    def generate_speech(self, text, voice_description, language=None):
        """Generate speech using TTS engine."""
        if not self.tts_app:
            raise RuntimeError("TTS application not available")
        
        try:
            # Initialize TTS engine if not already done
            if not hasattr(self.tts_app, 'tts_engine') or self.tts_app.tts_engine is None:
                try:
                    self.tts_app.initialize_tts_engine()
                except Exception as e:
                    raise RuntimeError(f"Failed to initialize TTS engine: {e}") from e
            
            # Generate output filename
            timestamp = int(time.time())
            output_filename = f"tts_output_{timestamp}.wav"
            
            # Create output directory if it doesn't exist
            output_dir = Path("media/tts_output")
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / output_filename
            
            # Generate speech using the correct method signature
            result = self.tts_app.generate_speech(
                text=text,
                voice_description=voice_description,  # Add the missing voice_description parameter
                output_path=str(output_path),
                language=language
            )
            
            if result.get('success'):
                return {
                    'success': True,
                    'output_file': str(output_path),
                    'processing_time': result.get('processing_time', 0)
                }
            raise RuntimeError(result.get('error', 'Unknown error'))
                
        except (RuntimeError, OSError, ValueError) as e:
            raise RuntimeError(f"TTS generation failed: {str(e)}") from e


# Global TTS interface instance
tts_interface = TTSWebInterface()


def index_view(request):
    """Main web interface view."""
    context = {
        'supported_languages': [
            'hindi', 'bengali', 'tamil', 'telugu', 'marathi', 'gujarati',
            'kannada', 'malayalam', 'punjabi', 'urdu', 'english', 'assamese',
            'bodo', 'dogri', 'konkani', 'kashmiri', 'maithili', 'manipuri',
            'nepali', 'odia', 'sanskrit', 'santali', 'sindhi'
        ],
        'tts_available': TTS_AVAILABLE,
        'max_text_length': 1000
    }
    return render(request, 'tts_web/index.html', context)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_info(request):
    """API information endpoint."""
    return Response({
        'name': 'TTS Storytelling API',
        'version': '1.0.0',
        'description': 'Text-to-Speech API for storytelling with voice customization',
        'tts_available': TTS_AVAILABLE,
        'supported_languages': [
            'hindi', 'bengali', 'tamil', 'telugu', 'marathi', 'gujarati',
            'kannada', 'malayalam', 'punjabi', 'urdu', 'english', 'assamese',
            'bodo', 'dogri', 'konkani', 'kashmiri', 'maithili', 'manipuri',
            'nepali', 'odia', 'sanskrit', 'santali', 'sindhi'
        ],
        'max_text_length': 1000
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def generate_speech_api(request):
    """API endpoint for generating speech."""
    serializer = TTSGenerationRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    
    # Create TTS generation record
    tts_generation = TTSGeneration.objects.create(
        text=data['text'],
        voice_description=data['voice_description'],
        language=data.get('language', '')
    )
    
    # Start processing in background thread
    def process_tts():
        """Process TTS generation in background thread."""
        try:
            tts_generation.status = 'processing'
            tts_generation.save()
            
            start_time = time.time()
            result = tts_interface.generate_speech(
                text=data['text'],
                voice_description=data['voice_description'],
                language=data.get('language')
            )
            processing_time = time.time() - start_time
            
            if result['success']:
                tts_generation.mark_completed(
                    output_file_path=result['output_file'],
                    processing_time=processing_time
                )
            else:
                tts_generation.mark_failed("TTS generation failed")
                
        except (RuntimeError, OSError, ValueError) as e:
            tts_generation.mark_failed(str(e))
    
    # Start processing in background
    thread = threading.Thread(target=process_tts)
    thread.daemon = True
    thread.start()
    
    return Response({
        'id': tts_generation.id,
        'status': tts_generation.status,
        'message': 'TTS generation started'
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_generation_status(request, generation_id):
    """Get the status of a TTS generation."""
    try:
        tts_generation = TTSGeneration.objects.get(id=generation_id)
        serializer = TTSGenerationSerializer(tts_generation, context={'request': request})
        return Response(serializer.data)
    except TTSGeneration.DoesNotExist:
        return Response({'error': 'Generation not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_generations(request):
    """List all TTS generations."""
    generations = TTSGeneration.objects.all()[:50]  # Limit to last 50
    serializer = TTSGenerationSerializer(generations, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_voice_templates(request):
    """List available voice templates."""
    # pylint: disable=unused-argument
    templates = VoiceTemplate.objects.filter(is_active=True)
    serializer = VoiceTemplateSerializer(templates, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_supported_languages(request):
    """Get list of supported languages."""
    # pylint: disable=unused-argument
    return Response({
        'languages': [
            'hindi', 'bengali', 'tamil', 'telugu', 'marathi', 'gujarati',
            'kannada', 'malayalam', 'punjabi', 'urdu', 'english', 'assamese',
            'bodo', 'dogri', 'konkani', 'kashmiri', 'maithili', 'manipuri',
            'nepali', 'odia', 'sanskrit', 'santali', 'sindhi'
        ]
    })


class TTSGenerationViewSet(ModelViewSet):
    """ViewSet for TTS Generation model."""
    queryset = TTSGeneration.objects.all()
    serializer_class = TTSGenerationSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """Filter queryset based on request parameters."""
        queryset = TTSGeneration.objects.all()
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset.order_by('-created_at')


class VoiceTemplateViewSet(ModelViewSet):
    """ViewSet for Voice Template model."""
    queryset = VoiceTemplate.objects.filter(is_active=True)
    serializer_class = VoiceTemplateSerializer
    permission_classes = [AllowAny] 