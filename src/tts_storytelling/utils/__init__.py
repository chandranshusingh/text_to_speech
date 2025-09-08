"""
Utils Module - TTS Storytelling Application

This module provides utility functions and classes for the TTS application.

Author: TTS Team  
Version: MVP-1.0.0
"""

# Export main utility functions
__all__ = [
    'apply_pytorch_2_6_compatibility_fix',
]

# Import the main utility function
try:
    from .pytorch_utils import apply_pytorch_2_6_compatibility_fix
except ImportError:
    # Fallback if pytorch_utils is not available
    def apply_pytorch_2_6_compatibility_fix():
        """Dummy compatibility fix if pytorch_utils not available."""
        pass

__version__ = "MVP-1.0.0"
