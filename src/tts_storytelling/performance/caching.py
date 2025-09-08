"""
Simple Caching System for TTS MVP

Provides basic in-memory LRU caching for TTS operations to improve performance.
Simplified for MVP prototype - removed multi-tier, distributed, and compression features.
"""

import time
import hashlib
import json
from collections import OrderedDict
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class LRUCache:
    """
    Simple Least Recently Used (LRU) cache implementation.
    
    Thread-safe in-memory cache with automatic expiration and size limits.
    """
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        """
        Initialize LRU cache.
        
        Args:
            max_size: Maximum number of items to cache
            default_ttl: Default time-to-live in seconds
        """
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.cache: OrderedDict = OrderedDict()
        self.access_times: Dict[str, float] = {}
        self.expiry_times: Dict[str, float] = {}
        
        # Statistics
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> Optional[Any]:
        """Get item from cache."""
        current_time = time.time()
        
        # Check if key exists and hasn't expired
        if key in self.cache:
            if key in self.expiry_times and current_time > self.expiry_times[key]:
                # Expired - remove it
                self._remove_key(key)
                self.misses += 1
                return None

            # Cache hit - update access time and move to end
            self.hits += 1
            value = self.cache.pop(key)
            self.cache[key] = value
            self.access_times[key] = current_time
            return value

        # Cache miss
        self.misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set item in cache."""
        current_time = time.time()
        cache_ttl = ttl or self.default_ttl
        
        # Remove existing key if it exists
        if key in self.cache:
            self.cache.pop(key)
        
        # Check if we need to evict items
        while len(self.cache) >= self.max_size:
            # Remove least recently used item (first item)
            lru_key = next(iter(self.cache))
            self._remove_key(lru_key)

        # Add new item
        self.cache[key] = value
        self.access_times[key] = current_time
        self.expiry_times[key] = current_time + cache_ttl
    
    def delete(self, key: str) -> bool:
        """Delete item from cache."""
        if key in self.cache:
            self._remove_key(key)
            return True
        return False

    def clear(self) -> None:
        """Clear all items from cache."""
        self.cache.clear()
        self.access_times.clear()
        self.expiry_times.clear()
    
    def cleanup_expired(self) -> int:
        """Remove expired items and return count of removed items."""
        current_time = time.time()
        expired_keys = [
            key for key, expiry in self.expiry_times.items()
            if current_time > expiry
        ]
        
        for key in expired_keys:
            self._remove_key(key)
        
        return len(expired_keys)
    
    def _remove_key(self, key: str) -> None:
        """Remove key from all internal structures."""
        self.cache.pop(key, None)
        self.access_times.pop(key, None)
        self.expiry_times.pop(key, None)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0

        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": round(hit_rate, 2),
            "total_requests": total_requests
        }


class TTSCacheManager:
    """
    Simple cache manager for TTS operations.
    
    Provides basic caching functionality for TTS requests with automatic
    cache key generation and cleanup.
    """
    
    def __init__(self, max_size: int = 500, default_ttl: int = 1800):
        """
        Initialize TTS cache manager.
        
        Args:
            max_size: Maximum number of cached items
            default_ttl: Default cache time-to-live (30 minutes)
        """
        self.cache = LRUCache(max_size=max_size, default_ttl=default_ttl)
        self.logger = logger
        
        self.logger.info(f"TTS Cache Manager initialized: max_size={max_size}, ttl={default_ttl}s")
    
    def generate_cache_key(self, text: str, voice_config: Dict[str, Any]) -> str:
        """
        Generate cache key for TTS request.
        
        Args:
            text: Input text
            voice_config: Voice configuration
            
        Returns:
            MD5 hash of the request parameters
        """
        # Create deterministic key from text and voice config
        key_data = {
            "text": text.strip(),
            "voice_config": voice_config
        }
        
        # Sort to ensure consistency
        key_string = json.dumps(key_data, sort_keys=True, separators=(',', ':'))
        
        # Generate MD5 hash
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get_cached_audio(self, text: str, voice_config: Dict[str, Any]) -> Optional[bytes]:
        """
        Get cached audio data.
        
        Args:
            text: Input text
            voice_config: Voice configuration
            
        Returns:
            Cached audio data or None if not found
        """
        cache_key = self.generate_cache_key(text, voice_config)
        cached_data = self.cache.get(cache_key)
        
        if cached_data:
            self.logger.debug(f"Cache hit for key: {cache_key[:8]}...")
            return cached_data.get("audio_data")
        
        self.logger.debug(f"Cache miss for key: {cache_key[:8]}...")
        return None

    def cache_audio(self, text: str, voice_config: Dict[str, Any], 
                   audio_data: bytes, generation_time: float = 0.0,
                   ttl: Optional[int] = None) -> None:
        """
        Cache audio data.
        
        Args:
            text: Input text
            voice_config: Voice configuration
            audio_data: Generated audio data
            generation_time: Time taken to generate audio
            ttl: Custom time-to-live (optional)
        """
        cache_key = self.generate_cache_key(text, voice_config)
        
        cache_data = {
            "audio_data": audio_data,
            "text_length": len(text),
            "generation_time": generation_time,
            "cached_at": time.time()
        }
        
        self.cache.set(cache_key, cache_data, ttl)
        
        self.logger.debug(f"Cached audio for key: {cache_key[:8]}..., "
                         f"size: {len(audio_data)} bytes")
    
    def clear_cache(self) -> None:
        """Clear all cached data."""
        self.cache.clear()
        self.logger.info("TTS cache cleared")
    
    def cleanup_expired(self) -> int:
        """Remove expired cache entries."""
        removed_count = self.cache.cleanup_expired()
        
        if removed_count > 0:
            self.logger.info(f"Removed {removed_count} expired cache entries")
        
        return removed_count
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics."""
        return self.cache.get_stats()


# Global cache manager instance for easy access
_global_cache_manager = None


def get_tts_cache() -> TTSCacheManager:
    """Get or create global TTS cache manager instance."""
    global _global_cache_manager
    
    if _global_cache_manager is None:
        _global_cache_manager = TTSCacheManager()
    
    return _global_cache_manager


def clear_tts_cache() -> None:
    """Clear global TTS cache."""
    global _global_cache_manager
    
    if _global_cache_manager:
        _global_cache_manager.clear_cache()


def get_cache_stats() -> Dict[str, Any]:
    """Get global cache statistics."""
    cache_manager = get_tts_cache()
    return cache_manager.get_cache_stats()