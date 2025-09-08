#!/usr/bin/env python3
"""
TDD RED PHASE: Test for Real Audio Quality Metrics Calculation

This test is designed to FAIL initially to demonstrate the need for 
real audio quality metrics calculation instead of hardcoded values.

US-001-03: Audio Quality Enhancement
Priority: HIGH
TDD Phase: RED (Write failing test first)
"""

import numpy as np
import pytest

from src.tts_storytelling.main import TTSStorytellingApp


class TestRealAudioQualityMetrics:
    """
    TDD RED PHASE: Tests that should FAIL initially to prove hardcoded metrics issue.

    These tests verify that quality metrics are ACTUALLY CALCULATED from audio data,
    not hardcoded constant values.
    """

    @pytest.fixture
    def tts_app(self):
        """Fixture to provide TTS application instance."""
        return TTSStorytellingApp()

    def test_snr_varies_with_different_audio_content(self, tts_app):
        """
        RED PHASE TEST: SNR should vary based on actual audio content.

        This test should FAIL if SNR is hardcoded (always returns same value).
        Real SNR calculation should produce different values for different audio.

        Expected to FAIL initially with hardcoded SNR = 18.5
        """
        # Arrange - Two very different texts that should produce different SNR
        quiet_text = "whisper"  # Short, simple content
        complex_text = "The quick brown fox jumps over the lazy dog with tremendous energy and enthusiasm!"  # Complex, longer content

        # Act - Generate speech for both texts
        result1 = tts_app.generate_speech(text=quiet_text, voice_description="default")
        result2 = tts_app.generate_speech(
            text=complex_text, voice_description="default"
        )

        # Assert - Both should succeed
        assert result1.get(
            "success", False
        ), f"First generation failed: {result1.get('error', 'Unknown error')}"
        assert result2.get(
            "success", False
        ), f"Second generation failed: {result2.get('error', 'Unknown error')}"

        # Assert - Both should have quality metrics
        assert "quality_metrics" in result1, "First result missing quality_metrics"
        assert "quality_metrics" in result2, "Second result missing quality_metrics"

        snr1 = result1["quality_metrics"]["snr_db"]
        snr2 = result2["quality_metrics"]["snr_db"]

        # CRITICAL TEST: SNR values should be DIFFERENT for different audio content
        # If this fails, it means SNR is hardcoded (always returns same value)
        assert snr1 != snr2, (
            f"SNR values are identical ({snr1:.2f}dB vs {snr2:.2f}dB). "
            f"This indicates hardcoded SNR instead of real calculation. "
            f"Real SNR should vary based on actual audio content."
        )

        # Additional validation - both should be reasonable values
        assert (
            0.0 <= snr1 <= 60.0
        ), f"SNR1 {snr1:.2f}dB is outside reasonable range (0-60dB)"
        assert (
            0.0 <= snr2 <= 60.0
        ), f"SNR2 {snr2:.2f}dB is outside reasonable range (0-60dB)"

        print("✅ REAL SNR CALCULATION WORKING:")
        print(f"   Text 1 ('{quiet_text}'): {snr1:.2f}dB")
        print(f"   Text 2 ('{complex_text}'): {snr2:.2f}dB")
        print(f"   Difference: {abs(snr1-snr2):.2f}dB")

    def test_hardcoded_snr_detection(self, tts_app):
        """
        RED PHASE TEST: Detect if SNR is hardcoded constant value.

        This test should FAIL if SNR is always returning 18.5 (hardcoded value).
        Real audio analysis should produce varied, calculated SNR values.

        Expected to FAIL initially, demonstrating need for real calculation.
        """
        # Arrange - Generate multiple samples
        test_cases = [
            "Hello world",
            "A",
            "The quick brown fox jumps over the lazy dog",
            "Testing audio quality metrics with different content lengths and complexity patterns",
        ]

        snr_values = []

        # Act - Generate speech for all test cases
        for i, text in enumerate(test_cases):
            result = tts_app.generate_speech(text=text, voice_description="default")

            assert result.get(
                "success", False
            ), f"Generation {i+1} failed: {result.get('error')}"
            assert (
                "quality_metrics" in result
            ), f"Generation {i+1} missing quality_metrics"

            snr_db = result["quality_metrics"]["snr_db"]
            snr_values.append(snr_db)
            print(f"Text {i+1}: '{text[:20]}...' -> SNR: {snr_db:.2f}dB")

        # Assert - Check for hardcoded constant value (18.5)
        hardcoded_value = 18.5
        hardcoded_count = sum(
            1 for snr in snr_values if abs(snr - hardcoded_value) < 0.01
        )

        # CRITICAL FAILURE POINT: If all values are 18.5, it's hardcoded
        assert hardcoded_count < len(snr_values), (
            f"All SNR values are hardcoded to {hardcoded_value}dB. "
            f"Found {hardcoded_count}/{len(snr_values)} instances of exactly {hardcoded_value}dB. "
            f"Real audio analysis should produce varied calculated values based on actual audio content."
        )

        # Assert - Values should show some variation for different content
        snr_std = np.std(snr_values)
        assert snr_std > 0.1, (
            f"SNR values show no variation (std dev: {snr_std:.3f}). "
            f"This indicates hardcoded values instead of real audio analysis. "
            f"Values: {snr_values}"
        )

        print("✅ REAL SNR CALCULATION CONFIRMED:")
        print(f"   Values: {[f'{snr:.2f}' for snr in snr_values]}")
        print(f"   Standard Deviation: {snr_std:.3f}dB")
        print(f"   Range: {min(snr_values):.2f} - {max(snr_values):.2f}dB")

    def test_audio_processor_integration(self, tts_app):
        """
        RED PHASE TEST: Verify AudioProcessor is actually being used for quality metrics.

        This test should FAIL if quality metrics are not coming from AudioProcessor.
        Real implementation should use AudioProcessor.analyze_quality().

        Expected to FAIL initially, showing need for proper integration.
        """
        # Arrange
        test_text = "Integration test for AudioProcessor quality metrics"

        # Act
        result = tts_app.generate_speech(text=test_text, voice_description="default")

        # Assert - Basic success
        assert result.get("success", False), f"Generation failed: {result.get('error')}"
        assert "quality_metrics" in result, "Result missing quality_metrics"

        quality_metrics = result["quality_metrics"]

        # Assert - Should have comprehensive AudioProcessor metrics, not just basic ones
        expected_metrics = [
            "snr_db",
            "dynamic_range_db",
            "spectral_clarity",
            "naturalness_score",
            "overall_quality",
        ]

        missing_metrics = [
            metric for metric in expected_metrics if metric not in quality_metrics
        ]

        # This assertion will FAIL if only basic hardcoded metrics are provided
        assert len(missing_metrics) == 0, (
            f"Quality metrics missing AudioProcessor calculations. "
            f"Missing: {missing_metrics}. "
            f"Current metrics: {list(quality_metrics.keys())}. "
            f"This indicates hardcoded basic metrics instead of full AudioProcessor integration."
        )

        # Assert - Values should be in expected ranges for real calculations
        snr_db = quality_metrics["snr_db"]
        dynamic_range = quality_metrics.get("dynamic_range_db", 0)
        spectral_clarity = quality_metrics.get("spectral_clarity", 0)

        assert 0.0 <= snr_db <= 60.0, f"SNR {snr_db:.2f}dB outside valid range"
        assert (
            0.0 <= dynamic_range <= 100.0
        ), f"Dynamic range {dynamic_range:.2f}dB outside valid range"
        assert (
            0.0 <= spectral_clarity <= 1.0
        ), f"Spectral clarity {spectral_clarity:.3f} outside valid range"

        print("✅ AUDIOPROCESSOR INTEGRATION WORKING:")
        print(f"   SNR: {snr_db:.2f}dB")
        print(f"   Dynamic Range: {dynamic_range:.2f}dB")
        print(f"   Spectral Clarity: {spectral_clarity:.3f}")
        print(f"   Overall Quality: {quality_metrics.get('overall_quality', 'N/A')}")
