"""
Simple Input Validation for TTS MVP

Provides basic input validation and sanitization for TTS service.
Simplified for MVP - removed complex validation rules and enterprise features.
"""

import re
import html
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    """Validation issue severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationResult:
    """Result of input validation."""
    is_valid: bool
    sanitized_input: str
    issues: List[Dict[str, Any]]
    warnings: List[str]
    
    def has_errors(self) -> bool:
        """Check if there are any validation errors."""
        return any(issue["severity"] in ["error", "critical"] for issue in self.issues)
    
    def get_error_messages(self) -> List[str]:
        """Get all error messages."""
        return [
            issue["message"] for issue in self.issues 
            if issue["severity"] in ["error", "critical"]
        ]


class SimpleInputValidator:
    """
    Simple input validator for TTS MVP.
    
    Provides basic validation and sanitization for TTS inputs.
    """
    
    def __init__(
        self,
        max_text_length: int = 50000,  # Extended for long story support
        max_voice_description_length: int = 200,
        enable_html_sanitization: bool = True
    ):
        """
        Initialize input validator.
        
        Args:
            max_text_length: Maximum allowed text length (default: 50000 for long stories)
            max_voice_description_length: Maximum voice description length
            enable_html_sanitization: Whether to sanitize HTML
        """
        self.max_text_length = max_text_length
        self.max_voice_desc_length = max_voice_description_length
        self.enable_html_sanitization = enable_html_sanitization
        
        # Validation statistics
        self.validations_performed = 0
        self.validations_failed = 0
        self.issues_found = 0
        
        # Define basic dangerous patterns
        self.dangerous_patterns = [
            r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>',  # Script tags
            r'javascript:',  # JavaScript URLs
            r'vbscript:',   # VBScript URLs
            r'on\w+\s*=',   # Event handlers
            r'\beval\s*\(',  # eval() calls
            r'\bexec\s*\(',  # exec() calls
        ]
        
        logger.info(f"Input validator initialized: max_text={max_text_length}, "
                   f"max_voice_desc={max_voice_description_length}, "
                   f"html_sanitization={enable_html_sanitization}")
    
    def validate_text_input(self, text: str, input_type: str = "text") -> ValidationResult:
        """
        Validate text input for TTS.
        
        Args:
            text: Text to validate
            input_type: Type of input ("text", "voice_description", etc.)
            
        Returns:
            Validation result with sanitized text
        """
        self.validations_performed += 1
        
        if not isinstance(text, str):
            self.validations_failed += 1
            return ValidationResult(
                is_valid=False,
                sanitized_input="",
                issues=[{
                    "type": "invalid_type",
                    "severity": "error",
                    "message": f"Input must be string, got {type(text).__name__}"
                }],
                warnings=[]
            )
        
        issues = []
        warnings = []
        sanitized_text = text
        
        # Basic length validation
        max_length = self._get_max_length(input_type)
        if len(text) > max_length:
            issues.append({
                "type": "length_exceeded",
                "severity": "error", 
                "message": f"Input too long: {len(text)} characters (max: {max_length})"
            })
            # Truncate for sanitization
            sanitized_text = sanitized_text[:max_length]
            warnings.append(f"Input truncated to {max_length} characters")
        
        # Check for empty input
        if not text.strip():
            issues.append({
                "type": "empty_input",
                "severity": "error",
                "message": "Input cannot be empty"
            })
        
        # Check for potentially dangerous patterns
        dangerous_found = self._check_dangerous_patterns(text)
        if dangerous_found:
            issues.extend(dangerous_found)
        
        # HTML sanitization
        if self.enable_html_sanitization:
            sanitized_text = self._sanitize_html(sanitized_text)
            if sanitized_text != text:
                warnings.append("HTML content was sanitized")
        
        # Basic character validation
        suspicious_chars = self._check_suspicious_characters(sanitized_text)
        if suspicious_chars:
            warnings.extend(suspicious_chars)
        
        # Update statistics
        if issues:
            self.validations_failed += 1
            self.issues_found += len(issues)
        
        is_valid = not any(issue["severity"] in ["error", "critical"] for issue in issues)
        
        return ValidationResult(
            is_valid=is_valid,
            sanitized_input=sanitized_text,
            issues=issues,
            warnings=warnings
        )
    
    def validate_voice_description(self, voice_desc: str) -> ValidationResult:
        """Validate voice description input."""
        return self.validate_text_input(voice_desc, "voice_description")
    
    def validate_api_parameters(self, params: Dict[str, Any]) -> Dict[str, ValidationResult]:
        """
        Validate API parameters.
        
        Args:
            params: Dictionary of parameters to validate
            
        Returns:
            Dictionary of validation results for each parameter
        """
        results = {}
        
        for param_name, param_value in params.items():
            if isinstance(param_value, str):
                results[param_name] = self.validate_text_input(param_value, param_name)
            else:
                # For non-string parameters, do basic validation
                results[param_name] = self._validate_non_string_param(param_name, param_value)
        
        return results
    
    def _get_max_length(self, input_type: str) -> int:
        """Get maximum length for input type."""
        type_limits = {
            "text": self.max_text_length,
            "voice_description": self.max_voice_desc_length,
            "voice_id": 100,
            "language": 10,
            "speed": 10,
            "pitch": 10
        }
        return type_limits.get(input_type, 1000)
    
    def _check_dangerous_patterns(self, text: str) -> List[Dict[str, Any]]:
        """Check for dangerous patterns in text."""
        issues = []
        
        for pattern in self.dangerous_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append({
                    "type": "dangerous_pattern",
                    "severity": "critical",
                    "message": f"Potentially dangerous content detected"
                })
                break  # One critical issue is enough
        
        return issues
    
    def _sanitize_html(self, text: str) -> str:
        """Basic HTML sanitization."""
        # HTML escape the text
        sanitized = html.escape(text)
        
        # Remove any remaining script-like content
        sanitized = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '', sanitized, flags=re.IGNORECASE)
        
        return sanitized
    
    def _check_suspicious_characters(self, text: str) -> List[str]:
        """Check for suspicious character patterns."""
        warnings = []
        
        # Check for excessive special characters
        special_char_count = len(re.findall(r'[^\w\s.,!?;:\'"()-]', text))
        if special_char_count > len(text) * 0.1:  # More than 10% special chars
            warnings.append("High percentage of special characters detected")
        
        # Check for very long words (potential data exfiltration)
        words = text.split()
        long_words = [word for word in words if len(word) > 50]
        if long_words:
            warnings.append(f"Unusually long words detected ({len(long_words)} words)")
        
        # Check for repeated characters (potential DoS)
        if re.search(r'(.)\1{20,}', text):  # Same character repeated 20+ times
            warnings.append("Excessive character repetition detected")
        
        return warnings
    
    def _validate_non_string_param(self, param_name: str, param_value: Any) -> ValidationResult:
        """Validate non-string parameters."""
        issues = []
        warnings = []
        
        # Basic type validation
        if param_name in ["speed", "pitch", "volume"]:
            if not isinstance(param_value, (int, float)):
                issues.append({
                    "type": "invalid_type",
                    "severity": "error",
                    "message": f"{param_name} must be numeric, got {type(param_value).__name__}"
                })
            elif not 0.1 <= param_value <= 10.0:
                issues.append({
                    "type": "invalid_range",
                    "severity": "error",
                    "message": f"{param_name} must be between 0.1 and 10.0"
                })
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            sanitized_input=str(param_value),
            issues=issues,
            warnings=warnings
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validation statistics."""
        success_rate = 0.0
        if self.validations_performed > 0:
            success_rate = ((self.validations_performed - self.validations_failed) / 
                          self.validations_performed * 100)
        
        return {
            "validations_performed": self.validations_performed,
            "validations_failed": self.validations_failed,
            "success_rate_percent": round(success_rate, 2),
            "total_issues_found": self.issues_found,
            "max_text_length": self.max_text_length,
            "max_voice_desc_length": self.max_voice_desc_length,
            "html_sanitization_enabled": self.enable_html_sanitization
        }
    
    def reset_stats(self) -> None:
        """Reset validation statistics."""
        self.validations_performed = 0
        self.validations_failed = 0
        self.issues_found = 0


# Global validator instance
_global_validator: Optional[SimpleInputValidator] = None


def get_input_validator() -> SimpleInputValidator:
    """Get or create global input validator instance."""
    global _global_validator
    
    if _global_validator is None:
        _global_validator = SimpleInputValidator()
    
    return _global_validator


def validate_text(text: str, input_type: str = "text") -> ValidationResult:
    """Validate text using global validator."""
    validator = get_input_validator()
    return validator.validate_text_input(text, input_type)


def validate_voice_description(voice_desc: str) -> ValidationResult:
    """Validate voice description using global validator."""
    validator = get_input_validator()
    return validator.validate_voice_description(voice_desc)


def init_validator(max_text_length: int = 5000, enable_html_sanitization: bool = True) -> SimpleInputValidator:
    """Initialize global validator with custom settings."""
    global _global_validator
    _global_validator = SimpleInputValidator(
        max_text_length=max_text_length,
        enable_html_sanitization=enable_html_sanitization
    )
    return _global_validator
