#!/usr/bin/env python3
"""
🤖 Advanced ML Capabilities Module

This module provides state-of-the-art machine learning and AI capabilities
for text-to-speech synthesis including neural voice synthesis, emotion transfer,
accent adaptation, real-time voice conversion, custom model training,
voice style transfer, voice quality enhancement, and neural vocoder management.

Components:
- NeuralVoiceSynthesizer: Deep learning-based voice synthesis
- EmotionTransferEngine: Emotion detection and transfer
- AccentAdaptationSystem: Accent modification and adaptation
- RealTimeVoiceConverter: Real-time voice transformation
- CustomModelTrainer: Model training and fine-tuning
- VoiceStyleTransfer: Style transfer between voices
- VoiceQualityEnhancer: ML-based quality improvement
- NeuralVocoderManager: Neural vocoder management
- AdvancedMLSystem: Complete ML system integration

Author: TTS Enterprise Platform Team
Version: 1.0.0
"""

from .neural_voice_synthesizer import NeuralVoiceSynthesizer, NeuralSynthesisConfig
from .emotion_transfer_engine import EmotionTransferEngine, EmotionConfig
from .accent_adaptation_system import AccentAdaptationSystem, AccentConfig
from .realtime_voice_converter import RealTimeVoiceConverter, ConversionConfig
from .custom_model_trainer import CustomModelTrainer, TrainingConfig
from .voice_style_transfer import VoiceStyleTransfer, StyleConfig
from .voice_quality_enhancer import VoiceQualityEnhancer, QualityConfig
from .neural_vocoder_manager import NeuralVocoderManager, VocoderConfig
from .advanced_ml_system import AdvancedMLSystem, MLSystemConfig

__all__ = [
    'NeuralVoiceSynthesizer',
    'NeuralSynthesisConfig',
    'EmotionTransferEngine',
    'EmotionConfig',
    'AccentAdaptationSystem',
    'AccentConfig',
    'RealTimeVoiceConverter',
    'ConversionConfig',
    'CustomModelTrainer',
    'TrainingConfig',
    'VoiceStyleTransfer',
    'StyleConfig',
    'VoiceQualityEnhancer',
    'QualityConfig',
    'NeuralVocoderManager',
    'VocoderConfig',
    'AdvancedMLSystem',
    'MLSystemConfig'
]
