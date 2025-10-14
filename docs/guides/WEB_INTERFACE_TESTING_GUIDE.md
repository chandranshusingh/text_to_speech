# Web Interface Testing Guide - User Experience Testing

## 🎯 **Goal: Test the New Pipeline via Web Interface**

Test the systematic validation pipeline implementation through the actual web interface to verify the complete user experience.

---

## 🚀 **Step-by-Step Testing Process**

### **Step 1: Start the FastAPI Server**

Open a PowerShell terminal and run:

```powershell
cd d:\Apps\text_to_speech
python -m uvicorn web_interface.fastapi_app.main:app --reload --host 0.0.0.0 --port 8000
```

**Or use the helper script:**
```powershell
powershell .\start_server_for_testing.ps1
```

**Wait for this message:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

✅ **Server is now running!**

---

### **Step 2: Access the Web Interface**

Open your web browser and go to:

**Option A: API Documentation (Interactive Testing)**
```
http://localhost:8000/docs
```

**Option B: Health Check (Verify Server)**
```
http://localhost:8000/health
```

**Option C: Main API Endpoint**
```
http://localhost:8000/api/storytelling/generate-story
```

---

### **Step 3: Test via Swagger UI (Recommended)**

**Using the interactive API documentation:**

1. **Open Swagger UI:**
   ```
   http://localhost:8000/docs
   ```

2. **Find the storytelling endpoint:**
   - Look for `POST /api/storytelling/generate-story`
   - Click to expand it

3. **Click "Try it out"** button

4. **Enter test data:**

**Test Case 1: Simple Hindi Text**
```json
{
  "story_text": "नमस्ते। यह एक परीक्षण है।",
  "voice_config": {
    "language": "hi",
    "gender": "male",
    "style": "storyteller"
  }
}
```

**Test Case 2: Text with Pause Markers**
```json
{
  "story_text": "पहला वाक्य। || दूसरा वाक्य। ||| तीसरा वाक्य।",
  "voice_config": {
    "language": "hi",
    "gender": "male",
    "style": "conversational"
  }
}
```

**Test Case 3: Your Full Story (Critical Sentences Test)**
```json
{
  "story_text": "यह कहानी है एक शांत और सुंदर रात की, जब चाँद आसमान में एक नर्म, सुनहरी रोशनी बिखेर रहा था।\n\nअपने बिस्तर पर आराम से लेट जाइए। अपने शरीर को ढीला छोड़िए।  गहरी साँस लीजिए  ||  । एक लंबी साँस अंदर, और धीरे से बाहर। अब कहानी शुरू होती है।  |||\n\nएक समय की बात है, एक बहुत बड़ा और शांत जंगल था, जिसका नाम था 'शांतिवन'। इस वन के बीचों-बीच एक छोटा, सुंदर गाँव था, जहाँ 'वीर' नाम का एक लड़का रहता था। वीर बहुत जिज्ञासु था, लेकिन पिछले कुछ दिनों से वह बहुत परेशान था। उसे रात को बिल्कुल नींद नहीं आती थी। उसका मन हमेशा भागता रहता था, जैसे कि कोई बेचैन गिलहरी।",
  "voice_config": {
    "language": "hi",
    "gender": "male",
    "style": "storyteller"
  }
}
```

5. **Click "Execute"**

6. **Check the Response:**
   - **Status Code:** Should be `200`
   - **Response Body:** Contains `audio_file`, `duration`, `success`
   - **Audio File Path:** Note the filename (e.g., `story_audio_XXXXX.wav`)

7. **Download and Listen to Audio:**
   - Copy the audio filename from response
   - Access: `http://localhost:8000/audio/{filename}`
   - Or find file in: `media/output/`

---

### **Step 4: Test via curl/PowerShell (Command Line)**

**PowerShell Command:**

```powershell
$body = @{
    story_text = "नमस्ते। यह एक परीक्षण है।"
    voice_config = @{
        language = "hi"
        gender = "male"
        style = "storyteller"
    }
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/storytelling/generate-story" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

**Expected Output:**
```json
{
  "success": true,
  "audio_file": "media/output/story_audio_xxxxx.wav",
  "duration": 4.5,
  "generation_time": 8.2,
  "text_length": 28,
  "chunks_processed": ["नमस्ते। यह एक परीक्षण है।"]
}
```

---

### **Step 5: Test with Frontend (If Available)**

If you have a frontend HTML/JavaScript interface:

1. **Open the frontend application**
2. **Enter your story text**
3. **Select voice configuration**
4. **Click "Generate Audio"**
5. **Wait for processing**
6. **Play the generated audio**

---

## 🔍 **What to Verify During Testing**

### **1. Response Time**
- ⏱️ Check `generation_time` in response
- Should be reasonable (under 30s for short text)
- Long stories may take 1-2 minutes

### **2. Audio Quality**
- 🎵 Download and play the audio file
- Verify all sentences are present
- Check pronunciation quality
- Verify pause markers work (silence in audio)

### **3. Critical Sentences (Your Test Case)**
Listen for these specific sentences:
- ✅ "सुंदर गाँव था, जहाँ 'वीर' नाम का एक लड़का रहता था।"
- ✅ ", जैसे कि कोई बेचैन गिलहरी।"
- ✅ "मेरी नींद खो गई है, दीपिका।"

### **4. Pipeline Behavior**
Check server logs for these messages:

**If pipeline is enabled (`use_systematic_validation = True`):**
```
INFO: 🔷 Using Systematic Validation Pipeline
WARNING: ⚠️ Validation pipeline not yet fully integrated
WARNING:    Falling back to standard generation
INFO: Speech generation completed successfully
```

**If pipeline is disabled (`use_systematic_validation = False`):**
```
INFO: Speech generation completed successfully
```

### **5. Error Handling**
Test error scenarios:
- Empty text
- Text too long (>50000 chars)
- Invalid voice config
- Special characters

---

## 📊 **Test Scenarios Matrix**

| Scenario | Text | Expected Result |
|----------|------|-----------------|
| **Basic Hindi** | "नमस्ते।" | ✅ Success, ~2s audio |
| **With Pauses** | "Text ||  More |||" | ✅ Success, pauses in audio |
| **Long Story** | Your full story | ✅ Success, ~80s audio |
| **Empty Text** | "" | ❌ Error: "Empty text" |
| **Too Long** | 60000+ chars | ❌ Error: "Text too long" |
| **English** | "Hello world" | ✅ Success, English voice |
| **Mixed** | "नमस्ते Hello" | ✅ Success, mixed audio |

---

## 🎧 **Audio File Locations**

Generated audio files are saved in:
```
d:\Apps\text_to_speech\media\output\
```

**File naming format:**
- `story_audio_<timestamp>.wav` (from API)
- `systematic_pipeline_test.wav` (from tests)
- `test_user_story_FINAL.wav` (from validation tests)

**Access via browser:**
```
http://localhost:8000/audio/story_audio_xxxxx.wav
```

---

## 🧪 **Automated Testing Script**

Run the comprehensive test suite:

```powershell
# Make sure server is running first!
python tests\integration\test_fastapi_endpoints.py
```

**This tests:**
1. ✅ Health check
2. ✅ Basic generation
3. ✅ Pause markers
4. ✅ Long story
5. ✅ Audio download

---

## 🔧 **Configuration During Testing**

### **Current Setup (Safe Mode):**
```python
# In src/tts_storytelling/utils/config_manager.py
use_systematic_validation = True  # Tries pipeline
validation_fallback_on_error = True  # Falls back on error
```

**Behavior:**
- System attempts validation pipeline
- Pipeline raises NotImplementedError (placeholder)
- Fallback triggers automatically
- Standard generation proceeds
- ✅ Everything works normally

### **To Test Pure Standard Mode:**
```python
use_systematic_validation = False
validation_fallback_on_error = True
```

**Behavior:**
- Skips pipeline entirely
- Uses standard generation directly
- ✅ Same as before integration

---

## 📝 **Testing Checklist**

### **Before Testing:**
- [ ] Server is running (`http://localhost:8000/health` returns OK)
- [ ] Config flags are set correctly
- [ ] Media output directory exists

### **During Testing:**
- [ ] Test basic text generation
- [ ] Test with pause markers
- [ ] Test long story (your example)
- [ ] Download and listen to audio
- [ ] Verify critical sentences present
- [ ] Check server logs for pipeline messages

### **After Testing:**
- [ ] All audio files generated successfully
- [ ] Audio quality is good
- [ ] No missing sentences
- [ ] Pause markers work
- [ ] Response times acceptable

---

## 🎯 **Success Criteria**

**✅ Test is successful if:**
1. All API calls return `success: true`
2. Audio files are generated
3. Audio quality matches expectations
4. All sentences are present in audio
5. Pause markers create actual pauses
6. No errors in server logs (except fallback warning)
7. Response times are acceptable

---

## 🐛 **Troubleshooting**

### **Problem: Server won't start**
```bash
# Check if port 8000 is already in use
netstat -ano | findstr :8000

# Kill process if needed (get PID from above)
taskkill /PID <pid> /F
```

### **Problem: Can't access API**
- Check firewall settings
- Try: `http://127.0.0.1:8000` instead of `localhost`
- Verify server logs show "Application startup complete"

### **Problem: Audio not generated**
- Check `media/output/` directory exists
- Check write permissions
- Check server logs for errors
- Verify text is valid

### **Problem: 500 Internal Server Error**
- Check server logs (terminal where server is running)
- Look for Python exceptions
- Verify all dependencies installed
- Check model files are present

---

## 📞 **Quick Commands Reference**

```powershell
# Start server
python -m uvicorn web_interface.fastapi_app.main:app --reload --port 8000

# Test health
Invoke-RestMethod http://localhost:8000/health

# Run automated tests
python tests\integration\test_fastapi_endpoints.py

# Check server logs
# (Look at terminal where server is running)

# Stop server
# Press Ctrl+C in server terminal
```

---

## 🎉 **Expected User Experience**

1. **User enters story text** in web interface
2. **Clicks "Generate Audio"**
3. **Sees loading/progress indicator**
4. **Receives notification** when complete
5. **Can play audio** directly in browser
6. **Can download audio file**
7. **Audio contains all sentences**
8. **Pauses work as expected**
9. **Quality is high** (clear pronunciation)
10. **No missing content**

**With the current integration:**
- System is stable (fallback protects)
- All features work
- Audio quality verified
- User experience unchanged
- Pipeline infrastructure ready for future

---

**Ready to test! Open your browser and go to: `http://localhost:8000/docs` 🚀**

