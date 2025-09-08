"""
Simple Security Monitoring for TTS MVP

Provides basic security event logging and monitoring for TTS service.
Simplified for MVP - removed complex threat detection and enterprise features.
"""

import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime, timedelta
import logging

# Setup security logger
security_logger = logging.getLogger("tts_security")
security_logger.setLevel(logging.INFO)


class SecurityEventType(Enum):
    """Basic security event types."""
    AUTH_SUCCESS = "auth_success"
    AUTH_FAILURE = "auth_failure"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    INVALID_INPUT = "invalid_input"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    API_ABUSE = "api_abuse"


class SecuritySeverity(Enum):
    """Security event severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class SecurityEvent:
    """Simple security event."""
    event_type: SecurityEventType
    severity: SecuritySeverity
    message: str
    timestamp: datetime
    source_ip: Optional[str] = None
    user_id: Optional[str] = None
    api_key_id: Optional[str] = None
    additional_data: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for logging."""
        return {
            "event_type": self.event_type.value,
            "severity": self.severity.value,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "source_ip": self.source_ip,
            "user_id": self.user_id,
            "api_key_id": self.api_key_id,
            "additional_data": self.additional_data or {}
        }


class SimpleSecurityMonitor:
    """
    Simple security monitoring for TTS MVP.
    
    Provides basic security event logging with simple pattern detection.
    """
    
    def __init__(self, max_events: int = 1000):
        """
        Initialize security monitor.
        
        Args:
            max_events: Maximum events to keep in memory
        """
        self.max_events = max_events
        self.events: List[SecurityEvent] = []
        self.event_counts: Dict[str, int] = {}
        self.suspicious_ips: Dict[str, int] = {}
        
        security_logger.info("Security monitor initialized")
    
    def log_event(
        self,
        event_type: SecurityEventType,
        severity: SecuritySeverity,
        message: str,
        source_ip: Optional[str] = None,
        user_id: Optional[str] = None,
        api_key_id: Optional[str] = None,
        additional_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log a security event.
        
        Args:
            event_type: Type of security event
            severity: Severity level
            message: Human-readable message
            source_ip: Source IP address
            user_id: User identifier
            api_key_id: API key identifier
            additional_data: Additional event data
        """
        event = SecurityEvent(
            event_type=event_type,
            severity=severity,
            message=message,
            timestamp=datetime.now(),
            source_ip=source_ip,
            user_id=user_id,
            api_key_id=api_key_id,
            additional_data=additional_data
        )
        
        # Add to events list
        self.events.append(event)
        
        # Maintain max events limit
        if len(self.events) > self.max_events:
            self.events.pop(0)
        
        # Update statistics
        event_key = f"{event_type.value}:{severity.value}"
        self.event_counts[event_key] = self.event_counts.get(event_key, 0) + 1
        
        # Track suspicious IPs
        if source_ip and severity in [SecuritySeverity.WARNING, SecuritySeverity.ERROR, SecuritySeverity.CRITICAL]:
            self.suspicious_ips[source_ip] = self.suspicious_ips.get(source_ip, 0) + 1
        
        # Log to system logger
        log_level = self._get_log_level(severity)
        security_logger.log(log_level, f"SECURITY_EVENT: {event.to_dict()}")
        
        # Check for simple patterns
        self._check_simple_patterns(event)
    
    def _get_log_level(self, severity: SecuritySeverity) -> int:
        """Convert severity to logging level."""
        mapping = {
            SecuritySeverity.INFO: logging.INFO,
            SecuritySeverity.WARNING: logging.WARNING,
            SecuritySeverity.ERROR: logging.ERROR,
            SecuritySeverity.CRITICAL: logging.CRITICAL
        }
        return mapping.get(severity, logging.INFO)
    
    def _check_simple_patterns(self, event: SecurityEvent) -> None:
        """Check for simple suspicious patterns."""
        if not event.source_ip:
            return
        
        # Check for too many failures from same IP
        recent_failures = self._count_recent_events(
            event.source_ip,
            [SecurityEventType.AUTH_FAILURE, SecurityEventType.RATE_LIMIT_EXCEEDED],
            minutes=5
        )
        
        if recent_failures >= 5:
            self.log_event(
                SecurityEventType.SUSPICIOUS_ACTIVITY,
                SecuritySeverity.WARNING,
                f"Multiple security events from IP: {event.source_ip} ({recent_failures} events in 5 minutes)",
                source_ip=event.source_ip,
                additional_data={"pattern": "repeated_failures", "count": recent_failures}
            )
    
    def _count_recent_events(self, source_ip: str, event_types: List[SecurityEventType], minutes: int) -> int:
        """Count recent events from specific IP."""
        cutoff = datetime.now() - timedelta(minutes=minutes)
        
        count = 0
        for event in self.events:
            if (event.source_ip == source_ip and 
                event.event_type in event_types and 
                event.timestamp > cutoff):
                count += 1
        
        return count
    
    def log_auth_success(self, api_key_id: str, source_ip: Optional[str] = None) -> None:
        """Log successful authentication."""
        self.log_event(
            SecurityEventType.AUTH_SUCCESS,
            SecuritySeverity.INFO,
            "Authentication successful",
            source_ip=source_ip,
            api_key_id=api_key_id
        )
    
    def log_auth_failure(self, reason: str, source_ip: Optional[str] = None, user_id: Optional[str] = None) -> None:
        """Log authentication failure."""
        self.log_event(
            SecurityEventType.AUTH_FAILURE,
            SecuritySeverity.WARNING,
            f"Authentication failed: {reason}",
            source_ip=source_ip,
            user_id=user_id,
            additional_data={"failure_reason": reason}
        )
    
    def log_rate_limit_exceeded(self, identifier: str, source_ip: Optional[str] = None) -> None:
        """Log rate limit exceeded."""
        self.log_event(
            SecurityEventType.RATE_LIMIT_EXCEEDED,
            SecuritySeverity.WARNING,
            f"Rate limit exceeded for: {identifier}",
            source_ip=source_ip,
            additional_data={"identifier": identifier}
        )
    
    def log_invalid_input(self, input_type: str, source_ip: Optional[str] = None, details: Optional[str] = None) -> None:
        """Log invalid input detected."""
        message = f"Invalid input detected: {input_type}"
        if details:
            message += f" - {details}"
        
        self.log_event(
            SecurityEventType.INVALID_INPUT,
            SecuritySeverity.WARNING,
            message,
            source_ip=source_ip,
            additional_data={"input_type": input_type, "details": details}
        )
    
    def log_api_abuse(self, abuse_type: str, source_ip: Optional[str] = None, api_key_id: Optional[str] = None) -> None:
        """Log API abuse detected."""
        self.log_event(
            SecurityEventType.API_ABUSE,
            SecuritySeverity.ERROR,
            f"API abuse detected: {abuse_type}",
            source_ip=source_ip,
            api_key_id=api_key_id,
            additional_data={"abuse_type": abuse_type}
        )
    
    def get_recent_events(self, hours: int = 24, severity: Optional[SecuritySeverity] = None) -> List[SecurityEvent]:
        """Get recent security events."""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        events = [
            event for event in self.events 
            if event.timestamp > cutoff
        ]
        
        if severity:
            events = [event for event in events if event.severity == severity]
        
        return events
    
    def get_suspicious_ips(self, min_events: int = 3) -> Dict[str, int]:
        """Get IPs with suspicious activity."""
        return {
            ip: count for ip, count in self.suspicious_ips.items()
            if count >= min_events
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get security monitoring statistics."""
        recent_events = self.get_recent_events(hours=24)
        
        severity_counts = {}
        for severity in SecuritySeverity:
            severity_counts[severity.value] = sum(
                1 for event in recent_events if event.severity == severity
            )
        
        event_type_counts = {}
        for event_type in SecurityEventType:
            event_type_counts[event_type.value] = sum(
                1 for event in recent_events if event.event_type == event_type
            )
        
        return {
            "total_events": len(self.events),
            "recent_events_24h": len(recent_events),
            "severity_counts": severity_counts,
            "event_type_counts": event_type_counts,
            "suspicious_ip_count": len(self.get_suspicious_ips()),
            "max_events": self.max_events
        }
    
    def clear_old_events(self, hours: int = 168) -> int:  # Default 1 week
        """Clear events older than specified hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        original_count = len(self.events)
        self.events = [event for event in self.events if event.timestamp > cutoff]
        
        removed_count = original_count - len(self.events)
        
        if removed_count > 0:
            security_logger.info(f"Cleared {removed_count} old security events")
        
        return removed_count


# Global security monitor instance
_global_security_monitor: Optional[SimpleSecurityMonitor] = None


def get_security_monitor() -> SimpleSecurityMonitor:
    """Get or create global security monitor instance."""
    global _global_security_monitor
    
    if _global_security_monitor is None:
        _global_security_monitor = SimpleSecurityMonitor()
    
    return _global_security_monitor


def log_security_event(
    event_type: SecurityEventType,
    severity: SecuritySeverity,
    message: str,
    source_ip: Optional[str] = None,
    user_id: Optional[str] = None,
    api_key_id: Optional[str] = None,
    additional_data: Optional[Dict[str, Any]] = None
) -> None:
    """Log security event using global monitor."""
    monitor = get_security_monitor()
    monitor.log_event(
        event_type=event_type,
        severity=severity,
        message=message,
        source_ip=source_ip,
        user_id=user_id,
        api_key_id=api_key_id,
        additional_data=additional_data
    )


# Convenience functions
def log_auth_success(api_key_id: str, source_ip: Optional[str] = None) -> None:
    """Log authentication success."""
    get_security_monitor().log_auth_success(api_key_id, source_ip)


def log_auth_failure(reason: str, source_ip: Optional[str] = None) -> None:
    """Log authentication failure."""
    get_security_monitor().log_auth_failure(reason, source_ip)


def log_rate_limit_exceeded(identifier: str, source_ip: Optional[str] = None) -> None:
    """Log rate limit exceeded."""
    get_security_monitor().log_rate_limit_exceeded(identifier, source_ip)


def get_security_stats() -> Dict[str, Any]:
    """Get security statistics."""
    return get_security_monitor().get_statistics()
