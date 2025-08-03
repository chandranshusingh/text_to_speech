"""
Django REST Framework serializers for TTS Storytelling Web Interface.
"""

from rest_framework import serializers
from .models import TTSGeneration, VoiceTemplate


class TTSGenerationSerializer(serializers.ModelSerializer):
    """Serializer for TTS Generation model."""
    
    output_file_url = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = TTSGeneration
        fields = [
            'id', 'text', 'voice_description', 'language', 'output_file',
            'output_file_url', 'status', 'status_display', 'error_message',
            'created_at', 'completed_at', 'processing_time'
        ]
        read_only_fields = [
            'id', 'output_file', 'output_file_url', 'status', 'status_display',
            'error_message', 'created_at', 'completed_at', 'processing_time'
        ]
    
    def get_output_file_url(self, obj):
        """Get the URL for the output file."""
        if obj.output_file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.output_file.url)
            return obj.output_file.url
        return None
    
    def validate_text(self, value):
        """Validate the text field."""
        if not value.strip():
            raise serializers.ValidationError("Text cannot be empty")
        return value.strip()
    
    def validate_voice_description(self, value):
        """Validate the voice description field."""
        if not value.strip():
            raise serializers.ValidationError("Voice description cannot be empty")
        return value.strip()


class VoiceTemplateSerializer(serializers.ModelSerializer):
    """Serializer for Voice Template model."""
    
    class Meta:
        model = VoiceTemplate
        fields = ['id', 'name', 'description', 'voice_description', 'language', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class TTSGenerationRequestSerializer(serializers.Serializer):
    """Serializer for TTS generation requests."""
    
    text = serializers.CharField(
        max_length=1000,
        help_text="Text to convert to speech"
    )
    voice_description = serializers.CharField(
        max_length=500,
        help_text="Description of the voice characteristics"
    )
    language = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        help_text="Language for the text (optional)"
    )
    template_id = serializers.IntegerField(
        required=False,
        help_text="ID of a predefined voice template to use"
    )
    
    def validate_text(self, value):
        """Validate the text field."""
        if not value.strip():
            raise serializers.ValidationError("Text cannot be empty")
        return value.strip()
    
    def validate_voice_description(self, value):
        """Validate the voice description field."""
        if not value.strip():
            raise serializers.ValidationError("Voice description cannot be empty")
        return value.strip()


class TTSGenerationResponseSerializer(serializers.Serializer):
    """Serializer for TTS generation responses."""
    
    id = serializers.IntegerField()
    status = serializers.CharField()
    output_file_url = serializers.CharField(allow_null=True)
    error_message = serializers.CharField(allow_null=True)
    processing_time = serializers.FloatField(allow_null=True)
    created_at = serializers.DateTimeField()
    completed_at = serializers.DateTimeField(allow_null=True) 