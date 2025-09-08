# 🎤 Voice Sample Replacement Guide

## 📋 Current Status
- ✅ **Backup Created**: Original samples backed up to `media/voice_samples_backup/`
- ✅ **Analysis Complete**: 8 voice samples need replacement
- ✅ **Requirements Defined**: Technical specifications documented

## 🎯 Files to Replace

| File | Description | Suggested Text | Duration |
|------|-------------|----------------|----------|
| `child_female_sample.wav` | Young girl voice, clear and innocent | "Hello, my name is Emma and I love reading stories" | 3-5s |
| `child_male_sample.wav` | Young boy voice, energetic and clear | "Hi there! I'm Alex and I love adventures" | 3-5s |
| `elderly_female_storyteller.wav` | Wise grandmother voice, warm storytelling | "Once upon a time, in a land far away, there lived a kind old woman" | 6-8s |
| `elderly_male_storyteller.wav` | Wise grandfather voice, deep storytelling | "Let me tell you a tale from long ago, when I was just a young man" | 6-8s |
| `female_professional.wav` | Professional businesswoman, confident | "Good morning, welcome to our presentation on quarterly results" | 4-6s |
| `female_storyteller.wav` | Engaging female narrator, expressive | "In the heart of the enchanted forest, where magic still dwells" | 5-7s |
| `male_dramatic.wav` | Dramatic male voice, intense theatrical | "The storm was approaching, and danger lurked in every shadow" | 4-6s |
| `male_professional.wav` | Professional businessman, authoritative | "Thank you for joining today's board meeting, let's begin with the agenda" | 5-7s |

## 🔧 Technical Requirements

**All samples must be:**
- **Format**: WAV (uncompressed)
- **Sample Rate**: 22,050 Hz (22kHz)
- **Bit Depth**: 16-bit
- **Channels**: Mono (1 channel)
- **File Size**: 200KB - 500KB
- **Duration**: 3-10 seconds
- **Quality**: Clear, no background noise

## 🌐 Recommended Sources

### 1. 🆓 **ElevenLabs (Free Tier)**
**Best Option - AI Generated, High Quality**

1. Visit: https://elevenlabs.io
2. Sign up for free account (10,000 characters/month)
3. Use these voice suggestions:
   - **Child Female**: Dorothy (adjust age slider)
   - **Child Male**: Thomas (adjust age slider)
   - **Elderly Female**: Dorothy (aged up)
   - **Elderly Male**: Sam (aged up)
   - **Female Professional**: Rachel
   - **Female Storyteller**: Bella
   - **Male Dramatic**: Antoni
   - **Male Professional**: Josh

4. Generate each sample with suggested text
5. Download as WAV format
6. Convert to 22kHz mono if needed

### 2. 🎵 **Freesound.org (Free)**
**Community Samples**

1. Visit: https://freesound.org
2. Search terms for each sample:
   - "child girl voice clear speech"
   - "child boy voice clear speech"
   - "elderly woman storyteller grandmother"
   - "elderly man storyteller grandfather"
   - "professional woman business voice"
   - "female narrator storyteller expressive"
   - "male dramatic theatrical intense"
   - "professional man business authoritative"

3. Filter: WAV format, Creative Commons license
4. Download and convert as needed

### 3. 🤖 **Uberduck.ai (Free Tier)**
**AI Voice Generation**

1. Visit: https://uberduck.ai
2. Choose appropriate voice types
3. Generate with suggested text
4. Download and convert

## 🛠️ Audio Conversion Tools

### Option 1: FFmpeg (Command Line)
```bash
# Convert any audio file to required format
ffmpeg -i input_file.wav -ar 22050 -ac 1 -sample_fmt s16 output_file.wav
```

### Option 2: Audacity (Free GUI)
1. Download: https://www.audacityteam.org/
2. Open audio file
3. **Tracks** → **Resample** → Set to **22050 Hz**
4. **Tracks** → **Mix** → **Mix and Render to Mono**
5. **File** → **Export** → **Export as WAV** → **16-bit PCM**

### Option 3: Online Converters
- https://convertio.co/wav-converter/
- https://cloudconvert.com/wav-converter

## 📝 Step-by-Step Replacement Process

### Step 1: Generate/Download New Samples
1. Choose your preferred source (ElevenLabs recommended)
2. Generate/download each of the 8 voice samples
3. Use the exact suggested text for consistency

### Step 2: Convert to Required Format
1. Use FFmpeg, Audacity, or online converter
2. Ensure: 22kHz, 16-bit, mono WAV format
3. Check file size is 200KB-500KB

### Step 3: Replace Files
```powershell
# Navigate to project directory
cd D:\Apps\text_to_speech

# Replace each file (example)
Copy-Item "path\to\new\child_female_sample.wav" "media\voice_samples\child_female_sample.wav"
# Repeat for all 8 files
```

### Step 4: Validate Replacement
```powershell
# Run validation script
.\replace_voice_samples.ps1 -ValidateOnly
```

### Step 5: Test with TTS
1. Restart TTS server: `.\start_tts_application.ps1`
2. Generate speech with different voice types
3. Verify new samples are being used

## 🚨 Quick Fix: Use Existing Good Samples

If you want a quick solution, you can copy existing good samples:

```powershell
# Use existing high-quality samples as templates
Copy-Item "media\voice_samples\female_sample_high_quality.wav" "media\voice_samples\child_female_sample.wav"
Copy-Item "media\voice_samples\male_sample_high_quality.wav" "media\voice_samples\child_male_sample.wav"
Copy-Item "media\voice_samples\female_narrator.wav" "media\voice_samples\elderly_female_storyteller.wav"
Copy-Item "media\voice_samples\male_narrator.wav" "media\voice_samples\elderly_male_storyteller.wav"
# Continue for other samples...
```

## ✅ Verification Checklist

After replacement, verify:
- [ ] All 8 files exist in `media/voice_samples/`
- [ ] File sizes are reasonable (200KB-500KB)
- [ ] Files are WAV format, 22kHz, 16-bit, mono
- [ ] TTS server can load samples without errors
- [ ] Voice generation uses new samples correctly
- [ ] Audio quality is clear and professional

## 🆘 Troubleshooting

**Issue**: "File too small/large"
- **Solution**: Check conversion settings, ensure proper format

**Issue**: "TTS not using new samples"
- **Solution**: Restart TTS server, clear cache

**Issue**: "Poor audio quality"
- **Solution**: Use higher quality source, check conversion settings

**Issue**: "File format errors"
- **Solution**: Ensure WAV format, not MP3 or other formats

---

**Need Help?** Run `.\replace_voice_samples.ps1` for interactive guidance!
