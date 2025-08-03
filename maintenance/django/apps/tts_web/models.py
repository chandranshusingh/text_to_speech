"""
Django models for TTS Storytelling Web Interface.
"""

from django.db import models
from django.utils import timezone
from django.core.validators import MinLengthValidator, MaxLengthValidator


class TTSGeneration(models.Model):
    """Model to store TTS generation requests and results."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    text = models.TextField(
        validators=[
            MinLengthValidator(1, message="Text cannot be empty"),
            MaxLengthValidator(1000, message="Text too long (max 1000 characters)")
        ]
    )
    voice_description = models.TextField(
        validators=[
            MinLengthValidator(1, message="Voice description cannot be empty"),
            MaxLengthValidator(500, message="Voice description too long (max 500 characters)")
        ]
    )
    language = models.CharField(max_length=50, blank=True, null=True)
    output_file = models.FileField(upload_to='tts_output/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(blank=True, null=True)
    processing_time = models.FloatField(blank=True, null=True)  # in seconds
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'TTS Generation'
        verbose_name_plural = 'TTS Generations'
    
    def __str__(self):
        return f"TTS Generation {self.id} - {self.status}"
    
    def mark_completed(self, output_file_path=None, processing_time=None):
        """Mark the generation as completed."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        if output_file_path:
            self.output_file = output_file_path
        if processing_time:
            self.processing_time = processing_time
        self.save()
    
    def mark_failed(self, error_message):
        """Mark the generation as failed."""
        self.status = 'failed'
        self.completed_at = timezone.now()
        self.error_message = error_message
        self.save()


class VoiceTemplate(models.Model):
    """Model to store predefined voice templates."""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    voice_description = models.TextField()
    language = models.CharField(max_length=50, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Voice Template'
        verbose_name_plural = 'Voice Templates'
    
    def __str__(self):
        return self.name 