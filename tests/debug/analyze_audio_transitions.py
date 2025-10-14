"""
Analyze audio transitions to identify glitches.

Examines the audio file to find transition points and detect artifacts.
"""
import sys
import os
import numpy as np
import scipy.io.wavfile as wavfile
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


def analyze_audio_transitions(audio_path):
    """
    Analyze audio file for transition artifacts.
    
    Looks for:
    - Sudden amplitude jumps
    - Discontinuities in waveform
    - Click/pop artifacts
    """
    print("=" * 80)
    print("AUDIO TRANSITION ANALYSIS")
    print("=" * 80)
    print()
    
    if not os.path.exists(audio_path):
        print(f"❌ Audio file not found: {audio_path}")
        return
    
    # Read audio file
    sample_rate, audio_data = wavfile.read(audio_path)
    
    print(f"File: {audio_path}")
    print(f"Sample rate: {sample_rate} Hz")
    print(f"Duration: {len(audio_data)/sample_rate:.2f} seconds")
    print(f"Total samples: {len(audio_data):,}")
    print()
    
    # Convert to float for analysis
    if audio_data.dtype == np.int16:
        audio_float = audio_data.astype(np.float32) / 32768.0
    else:
        audio_float = audio_data.astype(np.float32)
    
    # Calculate amplitude envelope (moving average)
    window_size = int(0.01 * sample_rate)  # 10ms window
    envelope = np.convolve(np.abs(audio_float), np.ones(window_size)/window_size, mode='same')
    
    # Find sudden amplitude changes (potential glitches)
    amplitude_diff = np.diff(envelope)
    threshold = np.std(amplitude_diff) * 3  # 3 standard deviations
    
    glitch_candidates = np.where(np.abs(amplitude_diff) > threshold)[0]
    
    print(f"📊 GLITCH DETECTION:")
    print(f"  Amplitude change threshold: {threshold:.6f}")
    print(f"  Detected {len(glitch_candidates)} potential glitches")
    print()
    
    if len(glitch_candidates) > 0:
        print("⚠️  GLITCH LOCATIONS (first 10):")
        for i, glitch_idx in enumerate(glitch_candidates[:10]):
            time_seconds = glitch_idx / sample_rate
            amplitude_before = envelope[glitch_idx]
            amplitude_after = envelope[glitch_idx + 1]
            jump = amplitude_after - amplitude_before
            
            print(f"  {i+1}. Time: {time_seconds:.3f}s")
            print(f"     Amplitude jump: {jump:.6f} ({abs(jump)/amplitude_before*100:.1f}% change)")
            print()
    
    # Analyze zero-crossing rate (indicates clicks/pops)
    zero_crossings = np.where(np.diff(np.signbit(audio_float)))[0]
    zcr_per_second = len(zero_crossings) / (len(audio_data) / sample_rate)
    
    print(f"📊 ZERO-CROSSING RATE:")
    print(f"  Total zero crossings: {len(zero_crossings):,}")
    print(f"  ZCR per second: {zcr_per_second:.2f}")
    print(f"  Expected for speech: 50-200/s")
    print()
    
    # Calculate spectral centroid changes (indicates timbral discontinuities)
    # Simplified version - look at frequency content changes
    fft_window = int(0.02 * sample_rate)  # 20ms FFT window
    hop_size = int(0.01 * sample_rate)    # 10ms hop
    
    num_frames = (len(audio_float) - fft_window) // hop_size
    spectral_centroids = []
    
    for i in range(num_frames):
        start = i * hop_size
        end = start + fft_window
        frame = audio_float[start:end]
        
        # Apply window
        window = np.hanning(len(frame))
        frame_windowed = frame * window
        
        # Calculate FFT
        fft = np.fft.rfft(frame_windowed)
        magnitude = np.abs(fft)
        
        # Calculate spectral centroid
        freqs = np.fft.rfftfreq(len(frame_windowed), 1/sample_rate)
        if np.sum(magnitude) > 0:
            centroid = np.sum(freqs * magnitude) / np.sum(magnitude)
            spectral_centroids.append(centroid)
        else:
            spectral_centroids.append(0)
    
    spectral_centroids = np.array(spectral_centroids)
    spectral_changes = np.diff(spectral_centroids)
    spectral_threshold = np.std(spectral_changes) * 3
    
    spectral_glitches = np.where(np.abs(spectral_changes) > spectral_threshold)[0]
    
    print(f"📊 SPECTRAL ANALYSIS:")
    print(f"  Spectral change threshold: {spectral_threshold:.2f} Hz")
    print(f"  Detected {len(spectral_glitches)} spectral discontinuities")
    print()
    
    # Identify likely chunk boundaries (where multiple indicators align)
    print("📊 LIKELY CHUNK BOUNDARIES:")
    
    # Convert spectral glitch indices to sample indices
    spectral_glitch_samples = spectral_glitches * hop_size
    
    # Find where amplitude and spectral glitches are close (within 100ms)
    boundary_window = int(0.1 * sample_rate)  # 100ms window
    
    boundaries = []
    for amp_glitch in glitch_candidates:
        for spec_glitch in spectral_glitch_samples:
            if abs(amp_glitch - spec_glitch) < boundary_window:
                boundaries.append((amp_glitch + spec_glitch) // 2)
                break
    
    if boundaries:
        print(f"  Found {len(boundaries)} likely chunk boundaries:")
        for i, boundary in enumerate(boundaries[:5]):
            time_seconds = boundary / sample_rate
            print(f"  {i+1}. At {time_seconds:.3f}s (sample {boundary})")
    else:
        print("  ⚠️  No clear chunk boundaries detected")
        print("  This suggests transitions may be abrupt concatenations")
    print()
    
    # Generate visualization
    print("📊 GENERATING VISUALIZATION...")
    fig, axes = plt.subplots(3, 1, figsize=(15, 10))
    
    # Plot 1: Waveform with glitch markers
    time_axis = np.arange(len(audio_float)) / sample_rate
    axes[0].plot(time_axis, audio_float, linewidth=0.5, alpha=0.7)
    if len(glitch_candidates) > 0:
        glitch_times = glitch_candidates / sample_rate
        axes[0].scatter(glitch_times[:50], audio_float[glitch_candidates[:50]], 
                       color='red', s=50, marker='x', label='Amplitude glitches')
    axes[0].set_xlabel('Time (seconds)')
    axes[0].set_ylabel('Amplitude')
    axes[0].set_title('Audio Waveform with Detected Glitches')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Plot 2: Amplitude envelope
    axes[1].plot(time_axis, envelope, linewidth=1)
    axes[1].set_xlabel('Time (seconds)')
    axes[1].set_ylabel('Amplitude Envelope')
    axes[1].set_title('Amplitude Envelope (shows transitions)')
    axes[1].grid(True, alpha=0.3)
    
    # Plot 3: Spectral centroid
    spec_time = np.arange(len(spectral_centroids)) * hop_size / sample_rate
    axes[2].plot(spec_time, spectral_centroids, linewidth=1)
    if len(spectral_glitches) > 0:
        spec_glitch_times = spectral_glitches * hop_size / sample_rate
        axes[2].scatter(spec_glitch_times[:50], spectral_centroids[spectral_glitches[:50]], 
                       color='red', s=50, marker='x', label='Spectral discontinuities')
    axes[2].set_xlabel('Time (seconds)')
    axes[2].set_ylabel('Spectral Centroid (Hz)')
    axes[2].set_title('Spectral Centroid (shows timbral changes)')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_path = "media/output/audio_transition_analysis.png"
    plt.savefig(output_path, dpi=150)
    print(f"✅ Visualization saved: {output_path}")
    print()
    
    # Summary
    print("=" * 80)
    print("ANALYSIS SUMMARY")
    print("=" * 80)
    print()
    
    glitch_severity = "LOW"
    if len(glitch_candidates) > 20:
        glitch_severity = "HIGH"
    elif len(glitch_candidates) > 10:
        glitch_severity = "MEDIUM"
    
    print(f"Glitch Severity: {glitch_severity}")
    print(f"  - Amplitude glitches: {len(glitch_candidates)}")
    print(f"  - Spectral discontinuities: {len(spectral_glitches)}")
    print(f"  - Likely chunk boundaries: {len(boundaries)}")
    print()
    
    if len(glitch_candidates) > 0 or len(spectral_glitches) > 0:
        print("❌ TRANSITIONS ARE GLITCHY")
        print()
        print("RECOMMENDED FIXES:")
        print("  1. Implement crossfading between chunks (fade out + fade in)")
        print("  2. Add silence padding between chunks")
        print("  3. Normalize amplitude across chunks")
        print("  4. Apply high-pass filter to remove DC offset")
        print()
    else:
        print("✅ TRANSITIONS APPEAR SMOOTH")
        print()


if __name__ == "__main__":
    audio_file = "media/output/e2e_validation_missing_words_fix.wav"
    analyze_audio_transitions(audio_file)

