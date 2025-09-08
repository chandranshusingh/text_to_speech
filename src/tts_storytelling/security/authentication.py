"""
Simple Authentication for TTS MVP

Provides basic API key authentication for TTS service.
Simplified for MVP - removed JWT, OAuth, sessions, and complex user management.
"""

import secrets
import time
from dataclasses import dataclass, field
from typing import Dict, Optional, List
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class AuthMethod(Enum):
    """Simple authentication methods."""
    API_KEY = "api_key"
    NONE = "none"  # For development/testing


@dataclass
class APIKey:
    """Simple API key structure."""
    key_id: str
    key_value: str
    name: str = ""
    is_active: bool = True
    created_at: float = field(default_factory=time.time)
    last_used: Optional[float] = None
    usage_count: int = 0
    
    def is_valid(self) -> bool:
        """Check if API key is valid."""
        return self.is_active and bool(self.key_value)


@dataclass
class AuthResult:
    """Authentication result."""
    success: bool
    api_key_id: Optional[str] = None
    error: Optional[str] = None
    

class SimpleAuthenticator:
    """
    Simple API key authenticator for TTS MVP.
    
    Provides basic API key generation, validation, and management.
    """
    
    def __init__(self, require_auth: bool = True):
        """
        Initialize simple authenticator.

        Args:
            require_auth: Whether to require authentication (False for dev/testing)
        """
        self.require_auth = require_auth
        self.api_keys: Dict[str, APIKey] = {}
        
        # Create a default API key for MVP testing
        if not require_auth:
            default_key = self._generate_api_key("default", "Default MVP Key")
            logger.info("Created default API key for testing: %s", default_key)
        
        logger.info("Simple authenticator initialized (require_auth=%s)", require_auth)
    
    def authenticate_api_key(self, api_key: str) -> AuthResult:
        """
        Authenticate using API key.

        Args:
            api_key: API key to validate

        Returns:
            Authentication result
        """
        if not self.require_auth:
            return AuthResult(success=True, api_key_id="default")
        
        if not api_key:
            return AuthResult(success=False, error="API key required")

        # Find matching API key
        for key_obj in self.api_keys.values():
            if key_obj.key_value == api_key:
                if key_obj.is_valid():
                # Update usage statistics
                    key_obj.last_used = time.time()
                    key_obj.usage_count += 1
                    
                    return AuthResult(success=True, api_key_id=key_obj.key_id)
                else:
                    return AuthResult(success=False, error="Invalid or inactive API key")
        
        return AuthResult(success=False, error="API key not found")
    
    def generate_api_key(self, name: str) -> str:
        """
        Generate new API key.
        
        Args:
            name: Human-readable name for the key
            
        Returns:
            Generated API key string
        """
        return self._generate_api_key(name, f"API key: {name}")
    
    def _generate_api_key(self, key_id: str, name: str) -> str:
        """Internal method to generate API key."""
        # Generate secure random key
        key_value = f"tts_{''.join(secrets.token_hex(16))}"

        # Create API key object
        api_key = APIKey(
            key_id=key_id,
            key_value=key_value,
            name=name
        )
        
        # Store the key
        self.api_keys[key_id] = api_key

        logger.info("Generated API key: %s (%s)", key_id, name)
        return key_value

    def revoke_api_key(self, key_id: str) -> bool:
        """
        Revoke an API key.
        
        Args:
            key_id: ID of key to revoke
            
        Returns:
            True if key was revoked
        """
        if key_id in self.api_keys:
            self.api_keys[key_id].is_active = False
            logger.info("Revoked API key: %s", key_id)
            return True
        
        return False

    def list_api_keys(self) -> List[Dict[str, any]]:
        """Get list of API keys (without sensitive data)."""
        return [
            {
                "key_id": key.key_id,
                "name": key.name,
                "is_active": key.is_active,
                "created_at": key.created_at,
                "last_used": key.last_used,
                "usage_count": key.usage_count
            }
            for key in self.api_keys.values()
        ]
    
    def get_stats(self) -> Dict[str, any]:
        """Get authentication statistics."""
        active_keys = sum(1 for key in self.api_keys.values() if key.is_active)
        total_usage = sum(key.usage_count for key in self.api_keys.values())

        return {
            "total_keys": len(self.api_keys),
            "active_keys": active_keys,
            "total_usage": total_usage,
            "require_auth": self.require_auth
        }


# Global authenticator instance
_global_authenticator: Optional[SimpleAuthenticator] = None


def get_authenticator() -> SimpleAuthenticator:
    """Get or create global authenticator instance."""
    global _global_authenticator  # pylint: disable=global-statement # Required for singleton pattern
    
    if _global_authenticator is None:
        # Default to no auth required for MVP development
        _global_authenticator = SimpleAuthenticator(require_auth=False)
    
    return _global_authenticator


def init_authenticator(require_auth: bool = True) -> SimpleAuthenticator:
    """Initialize global authenticator with specific settings."""
    global _global_authenticator  # pylint: disable=global-statement # Required for singleton pattern
    _global_authenticator = SimpleAuthenticator(require_auth=require_auth)
    return _global_authenticator


def authenticate_request(api_key: Optional[str] = None) -> AuthResult:
    """
    Authenticate a request with optional API key.
    
    Args:
        api_key: API key from request header
        
    Returns:
        Authentication result
    """
    authenticator = get_authenticator()
    return authenticator.authenticate_api_key(api_key or "")


def generate_api_key(name: str) -> str:
    """Generate new API key."""
    authenticator = get_authenticator()
    return authenticator.generate_api_key(name)


def revoke_api_key(key_id: str) -> bool:
    """Revoke API key.""" 
    authenticator = get_authenticator()
    return authenticator.revoke_api_key(key_id)
