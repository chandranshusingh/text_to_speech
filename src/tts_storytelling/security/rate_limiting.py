"""
Simple Rate Limiting for TTS MVP

Provides basic rate limiting functionality to prevent API abuse.
Simplified for MVP - removed complex strategies and enterprise features.
"""

import time
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Dict, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class RateLimitScope(Enum):
    """Rate limiting scopes."""
    IP_ADDRESS = "ip_address"
    API_KEY = "api_key" 
    GLOBAL = "global"


@dataclass
class RateLimitResult:
    """Result of rate limit check."""
    allowed: bool
    remaining_requests: int
    reset_time: float
    retry_after: int = 0


class TokenBucket:
    """Simple token bucket for rate limiting."""
    
    def __init__(self, capacity: int, refill_rate: float):
        """
        Initialize token bucket.
        
        Args:
            capacity: Maximum number of tokens
            refill_rate: Tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity
        self.last_refill = time.time()
    
    def consume(self, tokens: int = 1) -> bool:
        """
        Consume tokens from bucket.
        
        Args:
            tokens: Number of tokens to consume
            
        Returns:
            True if tokens were consumed successfully
        """
        # Refill tokens based on time passed
        now = time.time()
        time_passed = now - self.last_refill
        self.tokens = min(
            self.capacity, 
            self.tokens + time_passed * self.refill_rate
        )
        self.last_refill = now
        
        # Check if we have enough tokens
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        
        return False
    
    def get_remaining(self) -> int:
        """Get remaining tokens."""
        now = time.time()
        time_passed = now - self.last_refill
        current_tokens = min(
            self.capacity,
            self.tokens + time_passed * self.refill_rate
        )
        return int(current_tokens)
    
    def get_reset_time(self) -> float:
        """Get time until bucket is full."""
        if self.tokens >= self.capacity:
            return 0.0
        
        tokens_needed = self.capacity - self.tokens
        return tokens_needed / self.refill_rate


class SlidingWindow:
    """Simple sliding window rate limiter."""
    
    def __init__(self, max_requests: int, window_seconds: int):
        """
        Initialize sliding window.
        
        Args:
            max_requests: Maximum requests in window
            window_seconds: Window size in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: deque = deque()
    
    def allow_request(self) -> bool:
        """
        Check if request is allowed.
        
        Returns:
            True if request is within limits
        """
        now = time.time()
        cutoff = now - self.window_seconds
        
        # Remove old requests
        while self.requests and self.requests[0] < cutoff:
            self.requests.popleft()
        
        # Check if we can accept new request
        if len(self.requests) < self.max_requests:
            self.requests.append(now)
            return True
        
        return False
    
    def get_remaining(self) -> int:
        """Get remaining requests in window."""
        now = time.time()
        cutoff = now - self.window_seconds
        
        # Remove old requests
        while self.requests and self.requests[0] < cutoff:
            self.requests.popleft()
        
        return max(0, self.max_requests - len(self.requests))
    
    def get_reset_time(self) -> float:
        """Get time until oldest request expires."""
        if not self.requests:
            return 0.0
        
        oldest_request = self.requests[0]
        reset_time = oldest_request + self.window_seconds - time.time()
        return max(0.0, reset_time)


class SimpleRateLimiter:
    """
    Simple rate limiter for TTS MVP.
    
    Provides basic rate limiting using token bucket algorithm.
    """
    
    def __init__(
        self,
        default_requests_per_minute: int = 60,
        default_burst_size: int = 10,
        enable_rate_limiting: bool = True
    ):
        """
        Initialize rate limiter.
        
        Args:
            default_requests_per_minute: Default rate limit
            default_burst_size: Default burst allowance
            enable_rate_limiting: Whether to enable rate limiting
        """
        self.default_rpm = default_requests_per_minute
        self.default_burst = default_burst_size
        self.enabled = enable_rate_limiting
        
        # Storage for rate limit data
        self.buckets: Dict[str, TokenBucket] = {}
        self.windows: Dict[str, SlidingWindow] = {}
        
        # Statistics
        self.total_requests = 0
        self.blocked_requests = 0
        
        logger.info(f"Rate limiter initialized: {default_requests_per_minute} req/min, "
                   f"burst={default_burst_size}, enabled={enable_rate_limiting}")
    
    def check_rate_limit(
        self,
        identifier: str,
        scope: RateLimitScope = RateLimitScope.IP_ADDRESS,
        requests_per_minute: Optional[int] = None,
        burst_size: Optional[int] = None
    ) -> RateLimitResult:
        """
        Check if request is within rate limits.
        
        Args:
            identifier: Unique identifier (IP, API key, etc.)
            scope: Rate limiting scope
            requests_per_minute: Custom rate limit
            burst_size: Custom burst size
            
        Returns:
            Rate limit check result
        """
        self.total_requests += 1
        
        if not self.enabled:
            return RateLimitResult(
                allowed=True,
                remaining_requests=999,
                reset_time=0.0
            )
        
        # Use provided limits or defaults
        rpm = requests_per_minute or self.default_rpm
        burst = burst_size or self.default_burst
        
        # Create unique key for this identifier and scope
        key = f"{scope.value}:{identifier}"
        
        # Get or create token bucket
        if key not in self.buckets:
            # Convert requests per minute to tokens per second
            refill_rate = rpm / 60.0
            self.buckets[key] = TokenBucket(capacity=burst, refill_rate=refill_rate)
        
        bucket = self.buckets[key]
        
        # Try to consume a token
        if bucket.consume(1):
            return RateLimitResult(
                allowed=True,
                remaining_requests=bucket.get_remaining(),
                reset_time=time.time() + bucket.get_reset_time()
            )
        
        # Rate limit exceeded
        self.blocked_requests += 1
        retry_after = int(bucket.get_reset_time()) + 1
        
        logger.warning(f"Rate limit exceeded for {scope.value}: {identifier}")
        
        return RateLimitResult(
            allowed=False,
            remaining_requests=0,
            reset_time=time.time() + bucket.get_reset_time(),
            retry_after=retry_after
        )
    
    def check_ip_limit(self, ip_address: str) -> RateLimitResult:
        """Check rate limit for IP address."""
        return self.check_rate_limit(ip_address, RateLimitScope.IP_ADDRESS)
    
    def check_api_key_limit(self, api_key: str) -> RateLimitResult:
        """Check rate limit for API key."""
        return self.check_rate_limit(api_key, RateLimitScope.API_KEY)
    
    def check_global_limit(self) -> RateLimitResult:
        """Check global rate limit."""
        return self.check_rate_limit("global", RateLimitScope.GLOBAL, 
                                   requests_per_minute=1000, burst_size=100)
    
    def reset_limits(self, identifier: str, scope: RateLimitScope) -> None:
        """Reset rate limits for specific identifier."""
        key = f"{scope.value}:{identifier}"
        if key in self.buckets:
            self.buckets[key].tokens = self.buckets[key].capacity
            logger.info(f"Reset rate limit for {scope.value}: {identifier}")
    
    def get_stats(self) -> Dict[str, any]:
        """Get rate limiting statistics."""
        block_rate = 0.0
        if self.total_requests > 0:
            block_rate = (self.blocked_requests / self.total_requests) * 100
        
        return {
            "enabled": self.enabled,
            "total_requests": self.total_requests,
            "blocked_requests": self.blocked_requests,
            "block_rate_percent": round(block_rate, 2),
            "active_limiters": len(self.buckets),
            "default_rpm": self.default_rpm,
            "default_burst": self.default_burst
        }
    
    def cleanup_expired(self) -> int:
        """Remove expired rate limit entries."""
        # Simple cleanup - in production would be more sophisticated
        removed = 0
        keys_to_remove = []
        
        for key, bucket in self.buckets.items():
            # Remove buckets that haven't been used recently and are full
            if (bucket.tokens >= bucket.capacity and 
                time.time() - bucket.last_refill > 3600):  # 1 hour
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.buckets[key]
            removed += 1
        
        if removed > 0:
            logger.info(f"Cleaned up {removed} expired rate limit entries")
        
        return removed


# Global rate limiter instance
_global_rate_limiter: Optional[SimpleRateLimiter] = None


def get_rate_limiter() -> SimpleRateLimiter:
    """Get or create global rate limiter instance."""
    global _global_rate_limiter
    
    if _global_rate_limiter is None:
        _global_rate_limiter = SimpleRateLimiter()
    
    return _global_rate_limiter


def check_rate_limit(identifier: str, scope: RateLimitScope = RateLimitScope.IP_ADDRESS) -> RateLimitResult:
    """Check rate limit using global limiter."""
    limiter = get_rate_limiter()
    return limiter.check_rate_limit(identifier, scope)


def init_rate_limiter(requests_per_minute: int = 60, burst_size: int = 10, 
                     enabled: bool = True) -> SimpleRateLimiter:
    """Initialize global rate limiter with custom settings."""
    global _global_rate_limiter
    _global_rate_limiter = SimpleRateLimiter(
        default_requests_per_minute=requests_per_minute,
        default_burst_size=burst_size,
        enable_rate_limiting=enabled
    )
    return _global_rate_limiter
