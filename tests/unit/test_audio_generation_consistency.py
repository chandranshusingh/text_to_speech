"""
TEST: Audio Generation Consistency Fix (TDD Approach)

This test module reproduces and validates the fix for audio generation inconsistency
where the same text produces different quality results on multiple generations.

TDD Flow:
1. RED: Write failing test that reproduces inconsistent generation behavior
2. GREEN: Fix the implementation to ensure consistent results
3. REFACTOR: Improve the solution while keeping tests green

Issue Description:
- Same text produces different quality metrics each generation
- Audio characteristics vary unpredictably between generations
- Non-deterministic behavior affects reliability and testing

Root Cause Analysis:
- Random number generation in quality metrics fallback
- Uninitialized random seeds causing non-deterministic behavior
- Random values used in ML capabilities and voice processing
"""

import os
import time
import tempfile
import pytest
import numpy as np
from src.tts_storytelling.main import TTSStorytellingApp


class TestAudioGenerationConsistency:
    """Test audio generation consistency and deterministic behavior."""
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    @pytest.fixture
    def temp_output_dir(self):
        """Fixture providing temporary directory for test outputs."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def consistent_test_text(self):
        """Fixed test text for consistency testing."""
        return "यह एक स्थिरता परीक्षण है। हमें समान परिणाम मिलने चाहिए।"
    
    def test_RED_quality_metrics_consistency(self, tts_app, consistent_test_text):
        """
        RED PHASE TEST: Reproduce inconsistent quality metrics.
        
        This test should FAIL initially, showing that the same text
        produces different quality metrics on multiple generations.
        
        Expected to FAIL: Quality metrics vary between generations
        """
        # Generate the same text multiple times
        results = []
        num_generations = 3
        
        for i in range(num_generations):
            result = tts_app.generate_speech(
                text=consistent_test_text,
                voice_description="hindi storyteller",
                use_cache=False  # Ensure fresh generation each time
            )
            
            assert result['success'] is True, f"Generation {i+1} failed"
            
            quality_metrics = result.get('quality_metrics', {})
            results.append({
                'iteration': i+1,
                'snr_db': quality_metrics.get('snr_db', 0),
                'overall_quality': quality_metrics.get('overall_quality', 0),
                'spectral_clarity': quality_metrics.get('spectral_clarity', 0),
                'naturalness_score': quality_metrics.get('naturalness_score', 0)
            })
            
            # Small delay to ensure different random states
            time.sleep(0.1)
        
        # Analyze consistency
        snr_values = [r['snr_db'] for r in results]
        quality_values = [r['overall_quality'] for r in results]
        
        # Calculate variation
        snr_variance = np.var(snr_values)
        quality_variance = np.var(quality_values)
        
        print(f"\nCONSISTENCY ANALYSIS for '{consistent_test_text}':")
        for i, result in enumerate(results):
            print(f"  Generation {i+1}: SNR={result['snr_db']:.2f}dB, Quality={result['overall_quality']:.3f}")
        
        print(f"\nVARIANCE ANALYSIS:")
        print(f"  SNR variance: {snr_variance:.6f}")
        print(f"  Quality variance: {quality_variance:.6f}")
        
        # THIS ASSERTION SHOULD FAIL initially - indicating inconsistent behavior
        assert snr_variance < 0.01, (
            f"SNR values are inconsistent across generations: variance {snr_variance:.6f} > 0.01. "
            f"Values: {snr_values}. This indicates non-deterministic behavior in quality metrics."
        )
        
        assert quality_variance < 0.01, (
            f"Quality values are inconsistent across generations: variance {quality_variance:.6f} > 0.01. "
            f"Values: {quality_values}. This indicates non-deterministic behavior in quality calculation."
        )
        
        print("✓ Quality metrics consistency validated")
    
    def test_RED_audio_data_consistency(self, tts_app, consistent_test_text):
        """
        RED PHASE TEST: Check if audio data itself is consistent.
        
        This test should FAIL initially if the underlying audio generation
        produces different waveforms for the same input.
        
        Expected to FAIL: Audio waveforms differ between generations
        """
        # Generate the same text twice
        result1 = tts_app.generate_speech(
            text=consistent_test_text,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        # Small delay
        time.sleep(0.1)
        
        result2 = tts_app.generate_speech(
            text=consistent_test_text,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        assert result1['success'] is True and result2['success'] is True
        
        # Get audio data
        audio1 = result1.get('audio_data')
        audio2 = result2.get('audio_data')
        
        if audio1 is not None and audio2 is not None:
            # Convert to numpy arrays if needed
            if hasattr(audio1, 'numpy'):
                audio1 = audio1.numpy()
            else:
                audio1 = np.asarray(audio1)
                
            if hasattr(audio2, 'numpy'):
                audio2 = audio2.numpy()
            else:
                audio2 = np.asarray(audio2)
            
            # Check if arrays are identical or very similar
            if len(audio1) == len(audio2):
                # Calculate similarity
                correlation = np.corrcoef(audio1, audio2)[0, 1] if len(audio1) > 1 else 1.0
                mse = np.mean((audio1 - audio2) ** 2)
                
                print(f"\nAUDIO DATA ANALYSIS:")
                print(f"  Length 1: {len(audio1)} samples")
                print(f"  Length 2: {len(audio2)} samples")
                print(f"  Correlation: {correlation:.6f}")
                print(f"  MSE: {mse:.8f}")
                
                # For truly consistent generation, correlation should be very high
                # THIS ASSERTION MAY FAIL if there's randomness in audio generation
                assert correlation > 0.99, (
                    f"Audio correlation {correlation:.6f} < 0.99 indicates inconsistent audio generation. "
                    f"Same text should produce highly similar audio waveforms."
                )
                
                assert mse < 0.001, (
                    f"Audio MSE {mse:.8f} > 0.001 indicates significant differences in audio generation. "
                    f"Same text should produce nearly identical audio data."
                )
            else:
                # Different lengths indicate inconsistent generation
                assert False, (
                    f"Audio length inconsistency: {len(audio1)} vs {len(audio2)} samples. "
                    f"Same text should produce same-length audio."
                )
        
        print("✓ Audio data consistency validated")
    
    def test_RED_processing_time_consistency(self, tts_app, consistent_test_text):
        """
        RED PHASE TEST: Check processing time consistency.
        
        This test checks if processing times are reasonably consistent
        for the same text (allowing for normal system variation).
        
        Expected to PASS or show reasonable variation: Processing times should be similar
        """
        processing_times = []
        num_tests = 3
        
        for i in range(num_tests):
            start_time = time.time()
            result = tts_app.generate_speech(
                text=consistent_test_text,
                voice_description="hindi storyteller",
                use_cache=False
            )
            end_time = time.time()
            
            assert result['success'] is True, f"Generation {i+1} failed"
            
            processing_time = end_time - start_time
            reported_time = result.get('processing_time', 0)
            
            processing_times.append({
                'measured': processing_time,
                'reported': reported_time
            })
        
        measured_times = [t['measured'] for t in processing_times]
        reported_times = [t['reported'] for t in processing_times]
        
        measured_variance = np.var(measured_times)
        reported_variance = np.var(reported_times)
        
        print(f"\nPROCESSING TIME ANALYSIS:")
        for i, times in enumerate(processing_times):
            print(f"  Generation {i+1}: Measured={times['measured']:.2f}s, Reported={times['reported']:.2f}s")
        
        print(f"\nVARIANCE ANALYSIS:")
        print(f"  Measured time variance: {measured_variance:.3f}")
        print(f"  Reported time variance: {reported_variance:.3f}")
        
        # Processing times should be reasonably consistent (allowing for normal system variation)
        mean_measured = np.mean(measured_times)
        max_deviation = max(abs(t - mean_measured) for t in measured_times)
        
        # Allow up to 50% variation in processing time (system-dependent)
        assert max_deviation < mean_measured * 0.5, (
            f"Processing time inconsistency too high: max deviation {max_deviation:.2f}s "
            f"exceeds 50% of mean {mean_measured:.2f}s. This may indicate resource issues."
        )
        
        print("✓ Processing time reasonably consistent")


class TestConsistencyFixValidation:
    """Validation tests for consistency fixes."""
    
    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()
    
    def test_deterministic_initialization_validation(self, tts_app):
        """
        GREEN PHASE TEST: Validate that deterministic initialization works.
        
        This test should PASS after implementing deterministic seeding,
        showing that random components are properly initialized.
        """
        # This test will validate our fix once implemented
        import random
        import numpy as np
        
        # Check if seeds can be set consistently
        test_text = "Deterministic test"
        
        # Set seeds before first generation
        random.seed(42)
        np.random.seed(42)
        
        result1 = tts_app.generate_speech(
            text=test_text,
            voice_description="hindi storyteller",
            use_cache=False
        )
        
        # Reset seeds to same values before second generation
        random.seed(42)
        np.random.seed(42)
        
        result2 = tts_app.generate_speech(
            text=test_text,
            voice_description="hindi storyteller", 
            use_cache=False
        )
        
        # Compare quality metrics
        quality1 = result1.get('quality_metrics', {})
        quality2 = result2.get('quality_metrics', {})
        
        snr1 = quality1.get('snr_db', 0)
        snr2 = quality2.get('snr_db', 0)
        
        print(f"\nDETERMINISTIC VALIDATION:")
        print(f"  Generation 1 SNR: {snr1:.6f}dB")
        print(f"  Generation 2 SNR: {snr2:.6f}dB")
        print(f"  Difference: {abs(snr1 - snr2):.6f}dB")
        
        # After fixing random seed issues, these should be identical
        assert abs(snr1 - snr2) < 0.0001, (
            f"SNR values differ by {abs(snr1 - snr2):.6f}dB even with same seed. "
            f"Deterministic seeding may not be working properly."
        )
        
        print("✓ Deterministic behavior validated")
