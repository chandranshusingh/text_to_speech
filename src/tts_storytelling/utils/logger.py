"""
Logger Utility - Comprehensive logging setup for TTS application.

This module provides advanced logging capabilities including file rotation,
multiple log levels, and structured logging for the TTS storytelling application.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional, Dict, Any
import json
from datetime import datetime

# Global logger instance
_global_logger = None


def setup_logger(
    name: str = "tts_storytelling",
    level: str = "INFO",
    log_file: Optional[Path] = None,
    log_format: Optional[str] = None,
    max_file_size: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5,
    console_output: bool = True,
) -> logging.Logger:
    """
    Set up comprehensive logging for the TTS application.

    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        log_format: Custom log format (optional)
        max_file_size: Maximum log file size in bytes
        backup_count: Number of backup files to keep
        console_output: Whether to output to console

    Returns:
        Configured logger instance
    """
    global _global_logger

    if _global_logger is not None:
        return _global_logger

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Clear existing handlers
    logger.handlers.clear()

    # Default format
    if log_format is None:
        log_format = (
            "%(asctime)s - %(name)s - %(levelname)s - "
            "%(filename)s:%(lineno)d - %(funcName)s - %(message)s"
        )

    formatter = logging.Formatter(log_format)

    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler with rotation
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)

        # Use RotatingFileHandler for automatic log rotation
        file_handler = logging.handlers.RotatingFileHandler(
            str(log_file),
            maxBytes=max_file_size,
            backupCount=backup_count,
            encoding="utf-8",
        )
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Prevent propagation to root logger
    logger.propagate = False

    _global_logger = logger

    logger.info(f"Logger '{name}' initialized with level {level}")
    if log_file:
        logger.info(f"Log file: {log_file}")

    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get the global logger instance.

    Args:
        name: Logger name (optional, uses default if None)

    Returns:
        Logger instance
    """
    if name is None:
        name = "tts_storytelling"

    return logging.getLogger(name)


class StructuredLogger:
    """
    Structured logger for JSON-formatted log entries.

    Useful for log aggregation and analysis tools.
    """

    def __init__(self, logger: logging.Logger):
        """
        Initialize structured logger.

        Args:
            logger: Base logger instance
        """
        self.logger = logger

    def log_event(
        self, event_type: str, message: str, level: str = "INFO", **kwargs
    ) -> None:
        """
        Log a structured event.

        Args:
            event_type: Type of event (e.g., 'tts_generation', 'voice_analysis')
            message: Human-readable message
            level: Log level
            **kwargs: Additional structured data
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "message": message,
            "level": level,
            **kwargs,
        }

        log_method = getattr(self.logger, level.lower())
        log_method(json.dumps(log_entry, ensure_ascii=False))

    def log_tts_generation(
        self,
        text: str,
        voice_description: str,
        output_path: str,
        duration: float,
        success: bool,
        error: Optional[str] = None,
    ) -> None:
        """
        Log TTS generation event.

        Args:
            text: Input text (truncated for privacy)
            voice_description: Voice description used
            output_path: Output file path
            duration: Generation duration in seconds
            success: Whether generation was successful
            error: Error message if failed
        """
        self.log_event(
            event_type="tts_generation",
            message=f"TTS generation {'completed' if success else 'failed'}",
            level="INFO" if success else "ERROR",
            text_preview=text[:100] + "..." if len(text) > 100 else text,
            voice_description=voice_description,
            output_path=output_path,
            duration=duration,
            success=success,
            error=error,
        )

    def log_voice_analysis(
        self, file_path: str, analysis_result: Dict[str, Any], success: bool
    ) -> None:
        """
        Log voice analysis event.

        Args:
            file_path: Path to analyzed file
            analysis_result: Analysis results
            success: Whether analysis was successful
        """
        self.log_event(
            event_type="voice_analysis",
            message=f"Voice analysis {'completed' if success else 'failed'}",
            level="INFO" if success else "ERROR",
            file_path=file_path,
            analysis_result=analysis_result,
            success=success,
        )

    def log_performance_metric(
        self,
        metric_name: str,
        value: float,
        unit: str = "",
        context: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log performance metric.

        Args:
            metric_name: Name of the metric
            value: Metric value
            unit: Unit of measurement
            context: Additional context
        """
        self.log_event(
            event_type="performance_metric",
            message=f"Performance metric: {metric_name} = {value}{unit}",
            level="INFO",
            metric_name=metric_name,
            value=value,
            unit=unit,
            context=context or {},
        )


def log_function_call(func):
    """
    Decorator to log function calls with parameters and timing.

    Args:
        func: Function to decorate

    Returns:
        Decorated function
    """

    def wrapper(*args, **kwargs):
        logger = get_logger()

        # Log function call
        logger.debug(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")

        try:
            start_time = datetime.utcnow()
            result = func(*args, **kwargs)
            end_time = datetime.utcnow()

            duration = (end_time - start_time).total_seconds()
            logger.debug(f"{func.__name__} completed in {duration:.3f}s")

            return result

        except Exception as e:
            logger.error(f"{func.__name__} failed with error: {e}")
            raise

    return wrapper


def log_exceptions(logger_name: Optional[str] = None):
    """
    Decorator to log exceptions with full context.

    Args:
        logger_name: Logger name to use

    Returns:
        Decorator function
    """

    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = get_logger(logger_name)

            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.exception(f"Exception in {func.__name__}: {e}")
                raise

        return wrapper

    return decorator


def create_log_summary(log_file: Path) -> Dict[str, Any]:
    """
    Create a summary of log file contents.

    Args:
        log_file: Path to log file

    Returns:
        Dictionary with log summary
    """
    summary = {
        "total_lines": 0,
        "error_count": 0,
        "warning_count": 0,
        "info_count": 0,
        "debug_count": 0,
        "error_messages": [],
        "warning_messages": [],
    }

    try:
        with open(log_file, "r", encoding="utf-8") as f:
            for line in f:
                summary["total_lines"] += 1

                if "ERROR" in line:
                    summary["error_count"] += 1
                    summary["error_messages"].append(line.strip())
                elif "WARNING" in line:
                    summary["warning_count"] += 1
                    summary["warning_messages"].append(line.strip())
                elif "INFO" in line:
                    summary["info_count"] += 1
                elif "DEBUG" in line:
                    summary["debug_count"] += 1

        # Limit message lists to prevent memory issues
        summary["error_messages"] = summary["error_messages"][-10:]  # Last 10 errors
        summary["warning_messages"] = summary["warning_messages"][
            -10:
        ]  # Last 10 warnings

    except Exception as e:
        summary["error"] = str(e)

    return summary
