#!/usr/bin/env python3
"""
Unit tests for AudioProcessor class.

Tests all methods and functionality of the Audio Processor
to ensure it works exactly as expected.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from tts_storytelling.core.audio_processor import AudioProcessor


class TestAudioProcessor(unittest.TestCase):
    """Test cases for AudioProcessor class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.processor = AudioProcessor()
        
        # Create test audio data
        self.sample_rate = 22050
        self.test_audio = np.random.rand(22050)  # 1 second of random audio
        self.test_file_path = os.path.join(self.temp_dir, "test_audio.wav")

    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up temp directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization(self):
        """Test audio processor initialization."""
        self.assertIsNotNone(self.processor)
        self.assertIsInstance(self.processor, AudioProcessor)

    @patch('tts_storytelling.core.audio_processor.sf.read')
    @patch('tts_storytelling.core.audio_processor.sf.write')
    def test_load_audio_file(self, mock_write, mock_read):
        """Test loading audio file."""
        # Mock soundfile read
        mock_read.return_value = (self.test_audio, self.sample_rate)
        
        # Create a temporary file
        with open(self.test_file_path, 'wb') as f:
            f.write(b'fake_audio_data')
        
        waveform, sample_rate = self.processor.load_audio_file(self.test_file_path)
        
        self.assertIsInstance(waveform, np.ndarray)
        self.assertEqual(sample_rate, self.sample_rate)
        self.assertEqual(len(waveform), len(self.test_audio))

    @patch('tts_storytelling.core.audio_processor.sf.write')
    def test_save_audio_file(self, mock_write):
        """Test saving audio file."""
        output_path = os.path.join(self.temp_dir, "output_audio.wav")
        
        result = self.processor.save_audio_file(
            self.test_audio, 
            self.sample_rate, 
            output_path
        )
        
        self.assertTrue(result)
        mock_write.assert_called_once()

    def test_save_audio_file_invalid_path(self):
        """Test saving audio file with invalid path."""
        # Test with invalid directory that contains invalid characters
        invalid_path = "C:/invalid/directory/with/invalid/chars/*/test.wav"
        
        result = self.processor.save_audio_file(
            self.test_audio, 
            self.sample_rate, 
            invalid_path
        )
        
        # Should return False for invalid path
        self.assertFalse(result)

    def test_enhance_audio(self):
        """Test audio enhancement."""
        # Create test audio with some noise
        noisy_audio = self.test_audio + np.random.normal(0, 0.1, len(self.test_audio))
        
        enhanced_audio = self.processor.enhance_audio(noisy_audio, self.sample_rate)
        
        self.assertIsInstance(enhanced_audio, np.ndarray)
        self.assertEqual(len(enhanced_audio), len(noisy_audio))
        
        # Enhanced audio should be different from original
        self.assertFalse(np.array_equal(enhanced_audio, noisy_audio))

    @patch('tts_storytelling.core.audio_processor.sf.read')
    @patch('tts_storytelling.core.audio_processor.sf.write')
    def test_enhance_audio_file(self, mock_write, mock_read):
        """Test enhancing audio file."""
        # Mock soundfile read
        mock_read.return_value = (self.test_audio, self.sample_rate)
        
        # Create a temporary file
        with open(self.test_file_path, 'wb') as f:
            f.write(b'fake_audio_data')
        
        result = self.processor.enhance_audio_file(self.test_file_path)
        
        self.assertTrue(result)
        mock_read.assert_called_once()
        mock_write.assert_called_once()

    def test_enhance_audio_file_nonexistent(self):
        """Test enhancing non-existent audio file."""
        nonexistent_path = os.path.join(self.temp_dir, "nonexistent.wav")
        
        result = self.processor.enhance_audio_file(nonexistent_path)
        
        self.assertFalse(result)

    def test_normalize_audio(self):
        """Test audio normalization."""
        # Create audio with varying amplitude
        varying_audio = self.test_audio * np.random.uniform(0.1, 2.0, len(self.test_audio))
        
        normalized_audio = self.processor._normalize_audio(varying_audio)
        
        self.assertIsInstance(normalized_audio, np.ndarray)
        self.assertEqual(len(normalized_audio), len(varying_audio))
        
        # Check that normalization worked
        max_amplitude = np.max(np.abs(normalized_audio))
        self.assertLessEqual(max_amplitude, 1.0)

    def test_remove_noise(self):
        """Test noise removal."""
        # Create noisy audio
        noisy_audio = self.test_audio + np.random.normal(0, 0.2, len(self.test_audio))
        
        cleaned_audio = self.processor._remove_noise(noisy_audio, self.sample_rate)
        
        self.assertIsInstance(cleaned_audio, np.ndarray)
        self.assertEqual(len(cleaned_audio), len(noisy_audio))

    def test_enhance_clarity(self):
        """Test clarity enhancement."""
        # Create muffled audio
        muffled_audio = self.test_audio * 0.5
        
        enhanced_audio = self.processor._enhance_clarity(muffled_audio, self.sample_rate)
        
        self.assertIsInstance(enhanced_audio, np.ndarray)
        self.assertEqual(len(enhanced_audio), len(muffled_audio))

    def test_analyze_audio(self):
        """Test audio analysis."""
        analysis = self.processor.analyze_audio(self.test_audio, self.sample_rate)
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('duration', analysis)
        self.assertIn('sample_rate', analysis)
        self.assertIn('amplitude_stats', analysis)
        self.assertIn('frequency_stats', analysis)
        
        # Check duration calculation
        expected_duration = len(self.test_audio) / self.sample_rate
        self.assertAlmostEqual(analysis['duration'], expected_duration, places=2)

    def test_analyze_audio_file(self):
        """Test analyzing audio file."""
        # Create a temporary file
        with open(self.test_file_path, 'wb') as f:
            f.write(b'fake_audio_data')
        
        with patch('tts_storytelling.core.audio_processor.sf.read') as mock_read:
            mock_read.return_value = (self.test_audio, self.sample_rate)
            
            analysis = self.processor.analyze_audio_file(self.test_file_path)
            
            self.assertIsInstance(analysis, dict)
            self.assertIn('duration', analysis)
            self.assertIn('sample_rate', analysis)

    def test_analyze_audio_file_nonexistent(self):
        """Test analyzing non-existent audio file."""
        nonexistent_path = os.path.join(self.temp_dir, "nonexistent.wav")
        
        analysis = self.processor.analyze_audio_file(nonexistent_path)
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('error', analysis)

    def test_validate_audio_file(self):
        """Test audio file validation."""
        # Create a temporary file
        with open(self.test_file_path, 'wb') as f:
            f.write(b'fake_audio_data')
        
        validation = self.processor.validate_audio_file(self.test_file_path)
        
        self.assertIsInstance(validation, dict)
        self.assertIn('valid', validation)
        self.assertIn('errors', validation)

    def test_validate_audio_file_nonexistent(self):
        """Test validating non-existent audio file."""
        nonexistent_path = os.path.join(self.temp_dir, "nonexistent.wav")
        
        validation = self.processor.validate_audio_file(nonexistent_path)
        
        self.assertIsInstance(validation, dict)
        self.assertFalse(validation['valid'])
        self.assertIn('errors', validation)
        self.assertGreater(len(validation['errors']), 0)

    @patch('tts_storytelling.core.audio_processor.AudioSegment')
    def test_convert_audio_format(self, mock_audio_segment):
        """Test audio format conversion."""
        output_path = os.path.join(self.temp_dir, "converted.mp3")
        
        # Mock AudioSegment
        mock_segment = Mock()
        mock_audio_segment.return_value = mock_segment
        
        result = self.processor.convert_audio_format(
            self.test_audio,
            self.sample_rate,
            output_path,
            'mp3'
        )
        
        self.assertTrue(result)
        mock_audio_segment.assert_called_once()
        mock_segment.export.assert_called_once_with(output_path, format='mp3')

    def test_convert_audio_format_unsupported(self):
        """Test audio format conversion with unsupported format."""
        output_path = os.path.join(self.temp_dir, "converted.xyz")
        
        result = self.processor.convert_audio_format(
            self.test_audio,
            self.sample_rate,
            output_path,
            'xyz'  # Unsupported format
        )
        
        self.assertFalse(result)

    def test_get_audio_info(self):
        """Test getting audio information."""
        info = self.processor.get_audio_info(self.test_audio, self.sample_rate)
        
        self.assertIsInstance(info, dict)
        self.assertIn('duration', info)
        self.assertIn('sample_rate', info)
        self.assertIn('channels', info)
        self.assertIn('dtype', info)

    def test_resample_audio(self):
        """Test audio resampling."""
        new_sample_rate = 44100
        
        resampled_audio = self.processor._resample_audio(
            self.test_audio, 
            self.sample_rate, 
            new_sample_rate
        )
        
        self.assertIsInstance(resampled_audio, np.ndarray)
        # Length should be proportional to sample rate change
        expected_length = int(len(self.test_audio) * new_sample_rate / self.sample_rate)
        self.assertEqual(len(resampled_audio), expected_length)

    def test_apply_filters(self):
        """Test applying audio filters."""
        # Test low-pass filter
        filtered_audio = self.processor._apply_filters(
            self.test_audio, 
            self.sample_rate, 
            filter_type='lowpass'
        )
        
        self.assertIsInstance(filtered_audio, np.ndarray)
        self.assertEqual(len(filtered_audio), len(self.test_audio))
        
        # Test high-pass filter
        filtered_audio = self.processor._apply_filters(
            self.test_audio, 
            self.sample_rate, 
            filter_type='highpass'
        )
        
        self.assertIsInstance(filtered_audio, np.ndarray)
        self.assertEqual(len(filtered_audio), len(self.test_audio))

    def test_error_handling_empty_audio(self):
        """Test error handling with empty audio."""
        empty_audio = np.array([])
        
        # Test enhance_audio with empty audio
        enhanced = self.processor.enhance_audio(empty_audio, self.sample_rate)
        self.assertIsInstance(enhanced, np.ndarray)
        self.assertEqual(len(enhanced), 0)
        
        # Test analyze_audio with empty audio
        analysis = self.processor.analyze_audio(empty_audio, self.sample_rate)
        self.assertIsInstance(analysis, dict)
        self.assertEqual(analysis['duration'], 0.0)

    def test_error_handling_invalid_sample_rate(self):
        """Test error handling with invalid sample rate."""
        # Test with zero sample rate
        enhanced = self.processor.enhance_audio(self.test_audio, 0)
        self.assertIsInstance(enhanced, np.ndarray)
        
        # Test with negative sample rate
        enhanced = self.processor.enhance_audio(self.test_audio, -1)
        self.assertIsInstance(enhanced, np.ndarray)

    def test_audio_quality_metrics(self):
        """Test audio quality metrics calculation."""
        metrics = self.processor._calculate_quality_metrics(self.test_audio, self.sample_rate)
        
        self.assertIsInstance(metrics, dict)
        self.assertIn('snr', metrics)  # Signal-to-noise ratio
        self.assertIn('dynamic_range', metrics)
        self.assertIn('clarity_score', metrics)

    def test_edge_cases(self):
        """Test edge cases in audio processing."""
        # Test with very short audio
        short_audio = np.random.rand(100)
        enhanced = self.processor.enhance_audio(short_audio, self.sample_rate)
        self.assertIsInstance(enhanced, np.ndarray)
        
        # Test with very long audio
        long_audio = np.random.rand(100000)
        enhanced = self.processor.enhance_audio(long_audio, self.sample_rate)
        self.assertIsInstance(enhanced, np.ndarray)
        
        # Test with NaN values
        nan_audio = np.full(1000, np.nan)
        enhanced = self.processor.enhance_audio(nan_audio, self.sample_rate)
        self.assertIsInstance(enhanced, np.ndarray)

    def test_performance_optimization(self):
        """Test performance optimization features."""
        # Test with large audio file
        large_audio = np.random.rand(100000)
        
        # Should complete within reasonable time
        import time
        start_time = time.time()
        enhanced = self.processor.enhance_audio(large_audio, self.sample_rate)
        end_time = time.time()
        
        self.assertIsInstance(enhanced, np.ndarray)
        self.assertLess(end_time - start_time, 10.0)  # Should complete within 10 seconds

    def test_audio_processor_edge_cases(self):
        """Test audio processor edge cases."""
        # Test empty audio data
        result = self.processor.analyze_audio(np.array([]))
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        
        # Test very short audio
        short_audio = np.array([0.1, 0.2, 0.3])
        result = self.processor.analyze_audio(short_audio)
        self.assertTrue(result['success'])
        
        # Test invalid file paths
        result = self.processor.get_audio_info("nonexistent_file.wav")
        self.assertFalse(result['success'])
        
        # Test None audio data
        result = self.processor.analyze_audio(None)
        self.assertFalse(result['success'])
        
        # Test zero audio data
        zero_audio = np.array([0.0, 0.0, 0.0])
        result = self.processor.analyze_audio(zero_audio)
        self.assertTrue(result['success'])

    def test_enhance_audio_edge_cases(self):
        """Test audio enhancement edge cases."""
        # Test empty audio
        with self.assertRaises((ValueError, TypeError)):
            self.processor.enhance_audio(np.array([]), self.sample_rate)
        
        # Test None audio
        with self.assertRaises((ValueError, TypeError, AttributeError)):
            self.processor.enhance_audio(None, self.sample_rate)
        
        # Test very short audio
        short_audio = np.array([0.1, 0.2])
        enhanced = self.processor.enhance_audio(short_audio, self.sample_rate)
        self.assertIsInstance(enhanced, np.ndarray)
        
        # Test audio with all zeros
        zero_audio = np.zeros(1000)
        enhanced = self.processor.enhance_audio(zero_audio, self.sample_rate)
        self.assertIsInstance(enhanced, np.ndarray)

    def test_load_audio_edge_cases(self):
        """Test audio loading edge cases."""
        # Test non-existent file
        with self.assertRaises((FileNotFoundError, OSError)):
            self.processor.load_audio_file("nonexistent_file.wav")
        
        # Test empty file path
        with self.assertRaises((ValueError, TypeError, FileNotFoundError, OSError)):
            self.processor.load_audio_file("")
        
        # Test None file path
        with self.assertRaises((ValueError, TypeError, AttributeError)):
            self.processor.load_audio_file(None)

    def test_save_audio_edge_cases(self):
        """Test audio saving edge cases."""
        # Test empty audio
        result = self.processor.save_audio_file(np.array([]), self.sample_rate, "test.wav")
        # Should handle gracefully
        
        # Test None audio
        result = self.processor.save_audio_file(None, self.sample_rate, "test.wav")
        self.assertFalse(result)
        
        # Test invalid sample rate
        result = self.processor.save_audio_file(self.test_audio, 0, "test.wav")
        self.assertFalse(result)
        
        # Test None file path
        result = self.processor.save_audio_file(self.test_audio, self.sample_rate, None)
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main() 