# Cursor Rules for TTS Application - Focused Task-Driven Implementation

## 🚨 **CRITICAL: NO UNNECESSARY DOCUMENTATION**

### **Documentation Rules (MANDATORY)**
- ❌ **NEVER create summary/guide documents** unless explicitly requested
- ❌ **NO lengthy explanations or narrations** after completing tasks
- ❌ **NO "benefits", "next steps", or marketing language**
- ✅ **Keep responses SHORT** - just report what changed
- ✅ **Create documentation ONLY when user asks**

---

## 🎯 Project Context & TDD-First Approach

**Text-to-Speech Module** - Systematic implementation of core TTS features using Test-Driven Development (TDD) with Python 3.8-3.10, multiple TTS engines (Coqui TTS, gTTS, pyttsx3), FastAPI web interface, and voice customization.

## 🚨 **CRITICAL: VIRTUAL ENVIRONMENT REQUIREMENT**

### **MANDATORY FIRST ACTIONS FOR EVERY REQUEST (IN ORDER)**

#### **ACTION 1: Terminate All Python Processes (CRITICAL)**
```powershell
# ALWAYS terminate ALL Python processes FIRST for clean environment
Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Stop-Process -Force

# Kill any remaining processes by image name
taskkill /F /IM python.exe; taskkill /F /IM pythonw.exe

# Verify no Python processes remain
Get-Process | Where-Object {$_.ProcessName -like "*python*"}
# Expected: No output (no Python processes running)
```

#### **ACTION 2: Activate Virtual Environment**
```powershell
# ONLY after terminating processes, activate virtual environment
.\activate_venv.ps1

# Verify activation - prompt should show (.venv)
# Expected: (.venv) PS D:\Apps\text_to_speech>
```

**⚠️ CRITICAL REQUIREMENTS FOR EVERY WORKFLOW:**
- **ALWAYS terminate Python processes FIRST** - Prevents port conflicts, caching issues, process interference
- **NEVER skip process termination** - Ensures completely fresh environment
- **NEVER run Python commands without virtual environment activated** - Prevents dependency conflicts
- **VERIFY clean state** - Check that no Python processes remain before proceeding

**🎯 BENEFITS OF CLEAN PROCESS TERMINATION:**
- Eliminates server deployment issues
- Prevents port occupation conflicts  
- Avoids PyTorch 2.6+ compatibility caching problems
- Ensures fresh XTTS initialization
- Prevents process interference between sessions

### Core TDD Principles (MANDATORY)
- **CLEAN SLATE FIRST**: Always terminate Python processes and activate virtual environment before any work
- **PROCESS TERMINATION**: Kill ALL Python processes before starting any new workflow
- **VIRTUAL ENV SECOND**: Only activate virtual environment AFTER process termination
- **RED-GREEN-REFACTOR**: Write failing test first, implement minimal code to pass, then refactor
- **FIRST-TIME-RIGHT**: Each step must be validated against acceptance criteria before proceeding
- **NO CIRCULAR APPROACHES**: If approach fails twice, implement alternative solution
- **SYSTEMATIC PROGRESSION**: Complete each user story fully before moving to next
- **REALITY-BASED**: All status updates based on actual test results, no assumptions

---

## 📊 **ACTUAL CURRENT STATUS (Updated from Latest Test Results)**

### **✅ US-001 COMPLETE - ALL TESTS PASSING (7/7 - 100% Complete)**
- ✅ **Generation Time <5s**: PASSED
- ✅ **WAV Format & SNR >15dB**: PASSED  
- ✅ **Text Length Validation**: PASSED
- ✅ **Clear Error Messages**: PASSED
- ✅ **Comprehensive Validation**: PASSED
- ✅ **Basic Functionality**: PASSED
- ✅ **Performance Baseline**: PASSED

### **🎯 CURRENT STATUS**
**US-001 Basic Speech Generation: FULLY IMPLEMENTED** - All acceptance criteria met

---

## 🔧 **FOCUSED WORKFLOW (No Redundancy)**

### **STEP 0: Clean Environment Setup (MANDATORY FIRST STEPS)**

#### **STEP 0A: Terminate All Python Processes**
```powershell
# CRITICAL: Kill ALL Python processes for fresh start
Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Stop-Process -Force
taskkill /F /IM python.exe; taskkill /F /IM pythonw.exe

# Verify clean state
Get-Process | Where-Object {$_.ProcessName -like "*python*"}
# Expected: No output (no processes)
```

#### **STEP 0B: Activate Virtual Environment**
```powershell
# ONLY after process termination, activate virtual environment
.\activate_venv.ps1

# Verify activation (should show (.venv) in prompt)
# Expected: (.venv) PS D:\Apps\text_to_speech>
```

### **STEP 1: Check Current Status**
```powershell
# Get actual current status (not assumptions)
python scripts/quick_status_check.py --next-task
```

### **STEP 2: TDD Cycle for Current Failing Test**
```powershell
# Focus on the failing test only
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py::TestUS001AcceptanceCriteriaValidation::test_acceptance_criteria_1_generation_time_within_5_seconds -v

# RED: Test is already failing (26.3s vs <5s target)
# GREEN: Implement minimal fix to make it pass
# REFACTOR: Optimize while keeping test green
```

### **STEP 3: Validate Fix**
```powershell
# Run the specific failing test to confirm fix
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py::TestUS001AcceptanceCriteriaValidation::test_acceptance_criteria_1_generation_time_within_5_seconds -v

# If passing, update status
python scripts/update_project_status.py --full-update
```

### **STEP 4: Move to Next Failing Test**
```powershell
# Only after previous test passes, move to next failing test
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py::TestUS001AcceptanceCriteriaValidation::test_acceptance_criteria_comprehensive_validation -v
```

---

## 🎯 **CURRENT STATUS: US-001 COMPLETE**

### **✅ ACHIEVEMENTS**
US-001 Basic Speech Generation has been successfully completed with all acceptance criteria met:

1. **Performance Target**: Generation time consistently <5 seconds ✅
2. **Audio Quality**: SNR >15dB consistently delivered ✅ 
3. **Format Validation**: WAV format properly implemented ✅
4. **Input Validation**: 1-1000 character limits with clear errors ✅
5. **Comprehensive Processing**: Complex text handling working ✅
6. **End-to-End Functionality**: Full TTS pipeline operational ✅
7. **Performance Baseline**: Benchmarks established and met ✅

### **Next Development Phase**
Ready to begin US-002 XTTS Engine Optimization or other user stories as needed.

---

## 📋 **TASK QUEUE (Priority Order)**

### **✅ COMPLETED**
1. ✅ **US-001 Basic Speech Generation** - All acceptance criteria met (7/7 tests passing)

### **🟡 NEXT USER STORIES (Future Development)**
2. **US-002: XTTS Engine Optimization** - Advanced engine features
3. **US-003: Audio Output Customization** - Multiple formats (MP3/OGG)
4. **US-004: Real-time Progress Tracking** - WebSocket implementation
5. **US-005: Voice Customization** - Natural language voice descriptions

---

## 🚨 **ANTI-HALLUCINATION MEASURES**

### **Reality Checks (MANDATORY)**
- ✅ **Status from actual test results** - No assumptions about completion
- ✅ **Specific test failures identified** - Focus on actual failing tests
- ✅ **Concrete metrics** - 26.3s vs <5s target (not vague "performance issues")
- ✅ **One task at a time** - No parallel work on multiple stories

### **Forbidden Actions**
- ❌ **Claiming completion without test evidence**
- ❌ **Working on multiple user stories simultaneously**
- ❌ **Assuming performance without measurement**
- ❌ **Generic "optimization" without specific targets**

### **Required Evidence for Task Completion**
```powershell
# MANDATORY: Provide test evidence for any completion claim
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py -v

# Expected output for completion:
# ✅ test_acceptance_criteria_1_generation_time_within_5_seconds PASSED
# ✅ test_acceptance_criteria_2_wav_format_with_snr_validation PASSED  
# ✅ test_acceptance_criteria_3_text_length_validation_1_to_1000_chars PASSED
# ✅ test_acceptance_criteria_4_clear_error_messages_for_invalid_input PASSED
# ✅ test_acceptance_criteria_comprehensive_validation PASSED
```

---

## 🔧 **ESSENTIAL COMMANDS (Minimal Set)**

### **Clean Environment Setup (ALWAYS FIRST - IN ORDER)**

#### **1. Terminate Python Processes (CRITICAL FIRST STEP)**
```powershell
# MANDATORY: Kill ALL Python processes before any work
Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Stop-Process -Force
taskkill /F /IM python.exe; taskkill /F /IM pythonw.exe

# Verify clean state
Get-Process | Where-Object {$_.ProcessName -like "*python*"}
```

#### **2. Activate Virtual Environment (ONLY AFTER TERMINATION)**
```powershell
# Activate virtual environment (ONLY after process termination)
.\activate_venv.ps1

# Quick activation (if environment already set up)
& d:/Apps/text_to_speech/.venv/Scripts/Activate.ps1
```

### **Status Check**
```powershell
# ONLY after virtual environment is activated
python scripts/quick_status_check.py
```

### **Run Failing Test**
```powershell
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py::TestUS001AcceptanceCriteriaValidation::test_acceptance_criteria_1_generation_time_within_5_seconds -v
```

### **Update Status After Fix**
```powershell
python scripts/update_project_status.py --full-update
```

### **Profile Performance (For Current Issue)**
```powershell
python -m cProfile -o performance.prof -c "
from src.tts_storytelling.main import TTSStorytellingApp
app = TTSStorytellingApp()
app.generate_speech('Performance test')
"
```

---

## ✅ **SUCCESS DEFINITION**

### **US-001 Complete When:**
- ✅ All 5 acceptance criteria tests pass
- ✅ Generation time consistently <5 seconds
- ✅ No test failures in US-001 test suite
- ✅ PROJECT_IMPLEMENTATION_TRACKER.md shows 100% completion

### **Task Complete When:**
- ✅ Specific failing test now passes
- ✅ No regression in previously passing tests
- ✅ Status tracker updated with actual results

---

## 🎯 **CURRENT STATUS: DEVELOPMENT READY**

**US-001 Complete: All acceptance criteria achieved**

### **For Future Development:**
0. **Clean environment setup** (MANDATORY FIRST STEPS)
   ```powershell
   # Step 0A: Terminate all Python processes
   Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Stop-Process -Force
   taskkill /F /IM python.exe; taskkill /F /IM pythonw.exe
   
   # Step 0B: Activate virtual environment
   .\tools\activate_venv.ps1
   ```

### **Verify Current Status:**
```powershell
# Confirm all tests still passing
python -m pytest tests/unit/test_us_001_acceptance_criteria_validation.py -v

# Expected: All 7/7 tests PASSED
```

**Next Phase: Ready to begin US-002 or other user stories**

---

**TTS Development Rules: US-001 successfully completed with all acceptance criteria met. Ready for next user story development using the same systematic TDD approach.**