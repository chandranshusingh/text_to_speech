"""
Performance Module - MVP Prototype Version

Simplified performance utilities for TTS storytelling application MVP.
Contains only essential functionality needed for basic TTS operations.

Components:
- Basic caching for TTS requests
- Simple performance profiling 
- Task models and utilities

Author: TTS Team
Version: MVP-1.0.0 (Simplified)
"""

# Basic caching functionality
try:
    from .caching import (
        LRUCache,
        TTSCacheManager,
        get_tts_cache,
        clear_tts_cache,
        get_cache_stats
    )
except ImportError as e:
    # Graceful fallback if caching has issues
    print(f"Warning: Could not import caching module: {e}")
    LRUCache = None
    TTSCacheManager = None
    get_tts_cache = None
    clear_tts_cache = None
    get_cache_stats = None

# Performance profiling
try:
    from .performance_profiler import PerformanceProfiler
except ImportError as e:
    print(f"Warning: Could not import profiler: {e}")
    PerformanceProfiler = None

# Task models and utilities
try:
    from .task_models import (
        TaskResult,
        ProcessingPriority,
        WorkflowStage,
        WorkflowResult
    )
except ImportError as e:
    print(f"Warning: Could not import task models: {e}")
    TaskResult = None
    ProcessingPriority = None
    WorkflowStage = None
    WorkflowResult = None

try:
    from .task_utils import execute_task
except ImportError as e:
    print(f"Warning: Could not import task utils: {e}")
    execute_task = None

# Version info
__version__ = "1.0.0-mvp"
__all__ = [
    # Caching
    "LRUCache",
    "TTSCacheManager", 
    "get_tts_cache",
    "clear_tts_cache",
    "get_cache_stats",
    
    # Profiling
    "PerformanceProfiler",
    
    # Task management
    "TaskResult",
    "ProcessingPriority",
    "WorkflowStage", 
    "WorkflowResult",
    "execute_task"
]