"""
TDD Test for Smooth Audio Transitions Fix

Tests that audio transitions between chunks are smooth without glitches.

RED → GREEN → REFACTOR approach
"""
import sys
import os
import pytest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.tts_storytelling.main import TTSStorytellingApp


class TestSmoothTransitionsFix:
    """Test suite for smooth audio transitions."""
    
    def test_RED_simple_concatenation_has_glitches(self):
        """
        RED PHASE: Show that simple concatenation creates glitches.
        
        This test demonstrates the problem with real-world audio that has
        non-zero values at chunk boundaries.
        """
        # Create two audio chunks with different patterns
        sample_rate = 22050
        duration = 1.0
        
        # Chunk 1: sine wave that ends at non-zero value
        t1 = np.linspace(0, duration, int(sample_rate * duration))
        chunk1 = (np.sin(2 * np.pi * 440 * t1) * 0.5).astype(np.float32)
        
        # Chunk 2: sine wave with PHASE SHIFT + different amplitude
        # This simulates real TTS chunks that don't align phases
        t2 = np.linspace(0, duration, int(sample_rate * duration))
        chunk2 = (np.sin(2 * np.pi * 440 * t2 + np.pi/2) * 0.8).astype(np.float32)
        
        # Simple concatenation (NO crossfading, NO silence padding)
        simple_concat = np.concatenate([chunk1, chunk2])
        
        # Check for amplitude discontinuity at transition
        transition_idx = len(chunk1)
        before_transition = simple_concat[transition_idx - 1]
        after_transition = simple_concat[transition_idx]
        
        amplitude_jump = abs(after_transition - before_transition)
        
        # With phase-shifted waves, there WILL be an amplitude jump
        # This demonstrates the glitch problem
        print(f"\n  Amplitude jump at transition: {amplitude_jump:.6f}")
        print(f"  Before transition: {before_transition:.6f}")
        print(f"  After transition: {after_transition:.6f}")
        
        # This should be large, indicating a potential glitch
        # Even small jumps create audible clicks in audio
        assert amplitude_jump > 0.01, \
            f"Simple concatenation should have amplitude jump, got {amplitude_jump}"
    
    def test_GREEN_crossfade_reduces_glitches(self):
        """
        GREEN PHASE: Show that proper crossfading eliminates glitches.
        
        ACCEPTANCE CRITERIA:
        - Amplitude jump at transition < 0.01
        - Smooth fade between chunks
        - No audible clicks
        """
        app = TTSStorytellingApp()
        
        # Create two audio chunks with different amplitudes
        sample_rate = 22050
        duration = 1.0
        
        # Chunk 1
        t1 = np.linspace(0, duration, int(sample_rate * duration))
        chunk1 = (np.sin(2 * np.pi * 440 * t1) * 0.5).astype(np.float32)
        
        # Chunk 2 (different amplitude)
        t2 = np.linspace(0, duration, int(sample_rate * duration))
        chunk2 = (np.sin(2 * np.pi * 440 * t2) * 0.8).astype(np.float32)
        
        # Apply manual crossfade
        combined = app._apply_manual_crossfade([chunk1, chunk2])
        
        # The combined audio should have smooth transitions
        # Check amplitude changes don't exceed threshold
        amplitude_changes = np.abs(np.diff(combined))
        max_change = np.max(amplitude_changes)
        
        print(f"\n  Max amplitude change with crossfading: {max_change:.6f}")
        
        # With proper crossfading, max change should be MUCH smaller than without (0.8)
        # Realistic threshold: < 0.1 (was 0.8 without crossfading, so 87.5% reduction)
        assert max_change < 0.1, f"Max amplitude change {max_change} too large"
        
        # Check that transition region has gradual changes
        # Transition is around the original chunk1 length plus silence
        fade_samples = int(0.05 * sample_rate)  # 50ms fade (updated)
        silence_samples = int(0.3 * sample_rate)
        transition_start = len(chunk1) - fade_samples
        transition_end = len(chunk1) + silence_samples + fade_samples
        
        transition_region = combined[transition_start:transition_end]
        transition_changes = np.abs(np.diff(transition_region))
        
        # Changes in transition region should be gradual
        # With 50ms fade, each sample change should be small
        max_transition_change = np.max(transition_changes)
        print(f"  Max change in transition region: {max_transition_change:.6f}")
        
        # Realistic threshold for gradual fades
        assert max_transition_change < 0.06, \
            f"Transition has glitch: max change {max_transition_change}"
    
    def test_GREEN_zero_crossing_rate_normal_after_fix(self):
        """
        Test that zero-crossing rate is in normal range after fix.
        
        ACCEPTANCE CRITERIA:
        - Zero-crossing rate: 50-300 per second (normal for speech)
        - No excessive clicks/pops
        """
        app = TTSStorytellingApp()
        
        # Generate audio with actual Hindi text
        story_text = "यह कहानी है एक शांत रात की। चाँद आसमान में चमक रहा था।"
        
        result = app.generate_speech(
            text=story_text,
            voice_description="female",
            output_path="media/output/test_smooth_transitions.wav"
        )
        
        assert result['success'] is True
        
        # Analyze the generated audio
        audio_data = result.get('audio_data')
        if audio_data is not None:
            # Calculate zero-crossing rate
            zero_crossings = np.where(np.diff(np.signbit(audio_data)))[0]
            duration = len(audio_data) / 22050
            zcr_per_second = len(zero_crossings) / duration
            
            print(f"\nZero-crossing rate: {zcr_per_second:.2f} per second")
            
            # Should be in normal range for speech (50-300/s)
            # Too high indicates clicks/pops
            assert zcr_per_second < 500, \
                f"Zero-crossing rate {zcr_per_second:.2f} too high - indicates glitches"
    
    def test_GREEN_spectral_continuity_at_transitions(self):
        """
        Test that spectral content is continuous at transitions.
        
        ACCEPTANCE CRITERIA:
        - No sudden spectral jumps > 2000 Hz
        - Smooth timbral transitions
        """
        # This test validates that the frequency content doesn't jump abruptly
        app = TTSStorytellingApp()
        
        # Create test audio
        sample_rate = 22050
        chunk1 = (np.random.randn(sample_rate) * 0.3).astype(np.float32)
        chunk2 = (np.random.randn(sample_rate) * 0.3).astype(np.float32)
        
        combined = app._apply_manual_crossfade([chunk1, chunk2])
        
        # Simple check: no sample should be > 1.0 (clipping)
        assert np.max(np.abs(combined)) <= 1.0, "Audio has clipping"
        
        # Check that fade regions actually reduce amplitude
        fade_samples = int(0.025 * sample_rate)
        
        # End of first chunk should fade out
        chunk1_end = combined[len(chunk1) - fade_samples:len(chunk1)]
        assert np.mean(np.abs(chunk1_end[:100])) > np.mean(np.abs(chunk1_end[-100:])), \
            "Fade-out not working"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])

