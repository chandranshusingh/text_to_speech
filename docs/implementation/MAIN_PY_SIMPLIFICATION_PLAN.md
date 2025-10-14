# main.py Simplification Plan

## 🔴 **Critical Issues Found**

### **Massive Amount of Dead Code**

The file is **2002 lines** with ~60% DEAD CODE marked as "disabled for MVP prototype"

## 📊 **Code to Remove**

### **1. Dead Performance Adapters (500+ lines)**

All marked "disabled for MVP prototype" but methods still exist:
- `_initialize_cache_adapter()` - Lines 233-236
- `_initialize_async_adapter()` - Lines 238-241
- `_initialize_memory_adapter()` - Lines 243-246
- `_initialize_cpu_adapter()` - Lines 248-251
- `_initialize_gpu_adapter()` - Lines 253-256
- `_initialize_load_balancer()` - Lines 258-261
- `_initialize_auto_scaler()` - Lines 263-266
- `_initialize_connection_pool()` - Lines 268-272
- `_initialize_background_tasks()` - Lines 274-277
- `_initialize_performance_monitor()` - Lines 279-283

**Delete all** - They do nothing!

### **2. Redundant Text Chunking (238 lines)**

Lines 740-978 - ALL REDUNDANT:
- `_chunk_long_text()` - Lines 740-826
- `_split_long_sentence_safely()` - Lines 828-885
- `_ensure_proper_hindi_chunk_ending()` - Lines 887-920
- `_split_sentences_by_language()` - Lines 922-978

**Why Delete**: XTTS handles chunking internally with `split_sentences=True`

### **3. Dead Load Balancer Code (184 lines)**

- `_generate_speech_with_load_balancer()` - Lines 638-686
- `_process_batch_with_load_balancer()` - Lines 1051-1126
- Load balancer health checks - Lines 1396-1456

**All disabled** - remove completely

### **4. Dead Async Processing (87 lines)**

- `_process_batch_async()` - Lines 1128-1186
- `process_speech_async()` - Lines 1188-1213
- Async health checks - Lines 1290-1343

**All disabled** - remove completely

### **5. Redundant Initialization Methods (50 lines)**

- `_initialize_tts_engine()` - Lines 173-200 (redundant with __init__)
- `_initialize_voice_customizer()` - Lines 202-222 (redundant with __init__)

### **6. Complex Health Checks (400+ lines)**

Lines 1215-1512 - Overly complex for disabled components

### **7. Dead Background Tasks (138 lines)**

- `_cache_cleanup_task()` - Lines 1514-1551
- `_performance_monitoring_task()` - Lines 1553-1576
- Related helper methods - Lines 1578-1639

All for disabled background tasks system

### **8. Overly Complex Cleanup (98 lines)**

Lines 1914-1989 - Cleanup for adapters that don't exist

## ✅ **What to Keep (Essential)**

1. **Core initialization** - Simple XTTS setup
2. **`generate_speech()`** - Main method (simplified)
3. **`_execute_speech_generation()`** - Core logic (simplified)
4. **`_validate_text_input()`** - Input validation
5. **`_prepare_generation_response()`** - Response formatting
6. **`generate_speech_with_custom_voice()`** - Custom voice feature
7. **Simple health check** - Just core components

## 📈 **Impact**

### **Before**
```
Total lines: 2002
Dead code: ~1200 lines (60%)
Complexity: Very High
Methods: 50+
```

### **After (Target)**
```
Total lines: ~600 (70% reduction)
Dead code: 0 lines
Complexity: Low
Methods: ~15
Essential code only
```

## 🎯 **Simplification Strategy**

1. Remove all "disabled for MVP" adapter code
2. Remove redundant chunking (XTTS handles it)
3. Remove load balancer/async code
4. Remove complex health checks
5. Remove background task system
6. Simplify cleanup
7. Keep only core TTS functionality

Following Coqui TTS documentation: Direct, simple XTTS usage.

