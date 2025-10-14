# Coqui TTS Setup for Hindi Storytelling
**Following Official Coqui Documentation: https://docs.coqui.ai/en/latest/**

## ✅ **Current Implementation Status**

Our implementation now follows Coqui TTS best practices for Hindi storytelling.

---

## 📋 **XTTS Configuration (Coqui-Compliant)**

### **Core XTTS Parameters**

Based on [Coqui XTTS Documentation](https://docs.coqui.ai/en/dev/models/xtts.html):

```python
from src.tts_storytelling.core.tts_engine import XTTSConfig

# Coqui-compliant configuration
config = XTTSConfig(
    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
    device="cuda",  # or "cpu"
    language="hi",  # Hindi language code
    
    # Coqui recommended parameters for natural speech
    temperature=0.75,        # 0.65-0.85 for natural speech (Coqui docs)
    length_penalty=1.0,      # Balanced sentence length
    repetition_penalty=5.0,  # Prevents repetition
    top_k=50,                # Top-k sampling (default)
    top_p=0.85,              # Top-p sampling (default)
    
    # Storytelling-specific
    speed=0.90,              # Calm, soothing pace (0.85-0.95 recommended)
    
    # Voice cloning
    speaker_wav="path/to/hindi/voice/sample.wav"
)
```

### **Key Settings Explained**

| Parameter | Value | Why | Reference |
|-----------|-------|-----|-----------|
| `temperature` | 0.75 | Natural, expressive speech (not robotic) | [XTTS Docs](https://docs.coqui.ai/en/dev/models/xtts.html) |
| `split_sentences` | True | **CRITICAL**: Let XTTS handle sentence boundaries | [Inference Guide](https://docs.coqui.ai/en/latest/synthesizing_speech.html) |
| `speed` | 0.90 | Calm storytelling pace | Best practice for narration |
| `repetition_penalty` | 5.0 | Prevents word repetition in stories | XTTS parameter |
| `top_p` | 0.85 | Balanced token selection | Default from Coqui |

---

## 🎯 **Hindi Storytelling Setup**

### **1. Installation**

```bash
# Install Coqui TTS
pip install TTS

# Verify installation
python -c "from TTS.api import TTS; print('✅ Coqui TTS installed')"
```

Reference: [Installation Guide](https://docs.coqui.ai/en/latest/installation.html)

### **2. Model Selection**

XTTS v2 supports **16 languages** including Hindi:

```python
from TTS.api import TTS

# Initialize XTTS v2 (supports Hindi)
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

# Available languages
supported_languages = [
    "en", "es", "fr", "de", "it", "pt", "pl", "tr", 
    "ru", "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko"
]
# Note: Hindi uses "hi" code
```

Reference: [XTTS Model Documentation](https://docs.coqui.ai/en/dev/models/xtts.html)

### **3. Voice Cloning Setup**

XTTS supports voice cloning with short audio samples (3-10 seconds):

```python
# Prepare Hindi voice sample
speaker_wav = "media/voice_samples/male_hindi_sample_narration.wav"

# Generate with voice cloning
audio = tts.tts(
    text="एक समय की बात है।",
    language="hi",
    speaker_wav=speaker_wav,
    split_sentences=True  # Let XTTS handle sentences
)
```

Reference: [Voice Cloning Guide](https://docs.coqui.ai/en/latest/synthesizing_speech.html)

---

## 🚀 **Usage Example**

### **Basic Hindi Generation**

```python
from src.tts_storytelling.core.tts_engine import XTTSEngine, XTTSConfig

# Initialize engine
config = XTTSConfig(
    language="hi",
    temperature=0.75,  # Natural speech
    speed=0.90         # Calm narration
)
engine = XTTSEngine(config=config)

# Generate Hindi speech
result = engine.generate_speech(
    text="एक समय की बात है। एक छोटा सा गाँव था।",
    voice_params={
        "language": "hi",
        "gender": "male",
        "style": "storyteller"
    },
    output_path="output.wav"
)

print(f"✅ Generated: {result['duration']:.2f}s audio")
```

### **Storytelling with Voice Cloning**

```python
# Use specific Hindi voice sample
result = engine.generate_speech(
    text="गाँव में एक बुद्धिमान बूढ़ा रहता था।",
    voice_params={
        "language": "hi",
        "speaker_wav": "media/voice_samples/male_hindi_sample_storyteller.wav",
        "style": "storyteller"
    },
    output_path="story.wav"
)
```

---

## 📊 **Configuration Validation**

### **Verify Correct Setup**

```python
# Check configuration
print(f"Temperature: {config.temperature}")  # Should be 0.75
print(f"Speed: {config.speed}")              # Should be 0.90
print(f"Language: {config.language}")        # Should be 'hi'

# Test generation
result = engine.generate_speech(
    text="परीक्षण।",  # Test
    voice_params={"language": "hi"}
)

assert result['success'], "Generation failed"
assert result['duration'] > 0, "No audio generated"
print("✅ Configuration verified")
```

---

## 🎭 **Storytelling Features**

### **Genre-Based Configuration**

```python
from src.tts_storytelling.storytelling import (
    XTTSStoryCustomizer, 
    XTTSStoryConfig,
    StoryGenre,
    StoryMood
)

# Create storytelling customizer
customizer = XTTSStoryCustomizer()

# Configure for specific genre
config = XTTSStoryConfig(
    temperature=0.75,      # Coqui recommended
    language="hi",
    narrator_voice="media/voice_samples/male_hindi_sample_narration.wav"
)

# Get genre-specific parameters
mystery_params = customizer.get_genre_preset(StoryGenre.MYSTERY)
# Returns: {'temperature': 0.65, 'speed': 0.85, ...}

horror_params = customizer.get_genre_preset(StoryGenre.HORROR)
# Returns: {'temperature': 0.60, 'speed': 0.80, ...}
```

---

## 🔧 **Common Issues & Solutions**

### **Issue 1: Missing Sentences**
❌ **Cause**: `split_sentences=False`  
✅ **Fix**: Always use `split_sentences=True` (XTTS handles internally)

```python
# ❌ WRONG
audio = tts.tts(text="...", split_sentences=False)

# ✅ CORRECT
audio = tts.tts(text="...", split_sentences=True)
```

### **Issue 2: Robotic Voice**
❌ **Cause**: `temperature` too low (0.01-0.1)  
✅ **Fix**: Use 0.65-0.85 for natural speech

```python
# ❌ WRONG
temperature = 0.01  # Too robotic

# ✅ CORRECT
temperature = 0.75  # Natural, expressive
```

### **Issue 3: Too Fast Narration**
❌ **Cause**: `speed=1.0` (default)  
✅ **Fix**: Use 0.85-0.95 for storytelling

```python
# ❌ WRONG
speed = 1.0  # Too fast for stories

# ✅ CORRECT
speed = 0.90  # Calm, soothing
```

### **Issue 4: Chopped Word Endings**
❌ **Cause**: Custom chunking or fade effects  
✅ **Fix**: Let XTTS handle everything

```python
# ✅ CORRECT: Simple, let XTTS do the work
audio = tts.tts(
    text=full_story_text,
    language="hi",
    speaker_wav=speaker_wav,
    split_sentences=True  # XTTS handles chunking
)
```

---

## 📚 **Dataset Preparation (Optional)**

For fine-tuning XTTS with custom Hindi voices:

### **Dataset Requirements**

Based on [Dataset Guide](https://docs.coqui.ai/en/stable/formatting_your_dataset.html):

1. **Audio Format**: WAV, 22050Hz, mono
2. **Duration**: 5-15 seconds per clip
3. **Quality**: Clear speech, low noise
4. **Quantity**: 100+ clips for fine-tuning

### **Dataset Structure**

```
dataset/
├── wavs/
│   ├── hindi_001.wav
│   ├── hindi_002.wav
│   └── ...
└── metadata.csv
```

**metadata.csv**:
```
wavs/hindi_001.wav|एक समय की बात है।
wavs/hindi_002.wav|एक छोटा सा गाँव था।
```

Reference: [What Makes a Good TTS Dataset](https://docs.coqui.ai/en/stable/what_makes_a_good_tts_dataset.html)

---

## 🎯 **Best Practices Summary**

### **DO ✅**
- Use `split_sentences=True` (let XTTS handle sentences)
- Set `temperature=0.75` for natural speech
- Use `speed=0.85-0.95` for calm narration
- Provide quality voice samples (3-10 seconds)
- Let XTTS handle text processing internally

### **DON'T ❌**
- Don't use `split_sentences=False`
- Don't set `temperature` below 0.5 (robotic)
- Don't apply custom chunking (XTTS handles it)
- Don't add complex post-processing layers
- Don't override XTTS's internal processing

---

## 📖 **Official Coqui Resources**

| Resource | URL |
|----------|-----|
| Main Documentation | https://docs.coqui.ai/en/latest/ |
| XTTS Model Docs | https://docs.coqui.ai/en/dev/models/xtts.html |
| Installation Guide | https://docs.coqui.ai/en/latest/installation.html |
| Synthesis Guide | https://docs.coqui.ai/en/latest/synthesizing_speech.html |
| Configuration | https://docs.coqui.ai/en/stable/configuration.html |
| Dataset Guide | https://docs.coqui.ai/en/stable/formatting_your_dataset.html |
| Fine-Tuning | https://docs.coqui.ai/en/latest/finetuning.html |

---

## ✅ **Verification Checklist**

- [x] XTTS v2 model installed
- [x] `temperature=0.75` configured
- [x] `speed=0.90` for storytelling
- [x] `split_sentences=True` enabled
- [x] Hindi language code ("hi") set
- [x] Voice samples prepared
- [x] No custom optimizers/enhancers
- [x] Simple, direct XTTS usage

---

**Summary**: Our implementation now follows Coqui TTS best practices with proper XTTS configuration, no over-engineering, and direct usage of XTTS's powerful features for Hindi storytelling.

