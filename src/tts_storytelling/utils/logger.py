"""
Centralized Logging Infrastructure

Implements SF-004: Logging Infrastructure with structured logging,
configurable levels, and log rotation following SOLID principles.

References:
- SF-004: Logging Infrastructure
- TDD-2.0: Logging Architecture
"""

import sys
import json
import logging
import logging.handlers
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass


@dataclass
class LoggingConfig:
    """Configuration for logging system."""

    # Basic Configuration
    level: str = "INFO"
    format_style: str = "structured"  # 'structured' or 'simple'
    enable_console: bool = True
    enable_file: bool = True

    # File Configuration
    log_dir: str = "logs"
    log_filename: str = "tts_app.log"
    max_file_size: str = "10MB"
    backup_count: int = 5

    # Component-specific Configuration
    component_logs: Dict[str, str] = None

    # Performance Configuration
    buffer_size: int = 1000
    flush_interval: float = 1.0

    def __post_init__(self):
        """Initialize component logs if not provided."""
        if self.component_logs is None:
            self.component_logs = {
                "tts_engine": "tts_engine.log",
                "voice_customizer": "voice_customizer.log",
                "audio_processor": "audio_processor.log",
                "web_interface": "web_interface.log",
                "performance": "performance.log",
                "errors": "errors.log",
            }


class StructuredFormatter(logging.Formatter):
    """
    Structured JSON formatter for logs.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on log formatting.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as structured JSON.

        Args:
            record: Log record to format

        Returns:
            str: Formatted JSON log entry
        """
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "thread": record.thread,
            "process": record.process,
        }

        # Add exception information if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        # Add extra fields
        for key, value in record.__dict__.items():
            if key not in [
                "name",
                "msg",
                "args",
                "levelname",
                "levelno",
                "pathname",
                "filename",
                "module",
                "lineno",
                "funcName",
                "created",
                "msecs",
                "relativeCreated",
                "thread",
                "threadName",
                "processName",
                "process",
                "exc_info",
                "exc_text",
                "stack_info",
            ]:
                log_entry[key] = value

        return json.dumps(log_entry)


class SimpleFormatter(logging.Formatter):
    """
    Simple formatter for human-readable logs.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on simple log formatting.
    """

    def __init__(self):
        """Initialize simple formatter."""
        super().__init__(
            fmt="%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )


class PerformanceLogFilter(logging.Filter):
    """Filter for performance-related logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Filter performance logs."""
        return (
            hasattr(record, "performance")
            or "performance" in record.getMessage().lower()
        )


class ErrorLogFilter(logging.Filter):
    """Filter for error-related logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Filter error logs."""
        return record.levelno >= logging.ERROR


class ComponentLogManager:
    """
    Manager for component-specific logging.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on component log management.
    """

    def __init__(self, config: LoggingConfig):
        """
        Initialize component log manager.

        Args:
            config: Logging configuration
        """
        self.config = config
        self.component_loggers: Dict[str, logging.Logger] = {}
        self._setup_component_loggers()

    def get_component_logger(self, component: str) -> logging.Logger:
        """
        Get logger for specific component.

        Args:
            component: Component name

        Returns:
            logging.Logger: Component logger
        """
        if component not in self.component_loggers:
            self._create_component_logger(component)

        return self.component_loggers[component]

    def _setup_component_loggers(self) -> None:
        """Set up all component loggers."""
        for component in self.config.component_logs:
            self._create_component_logger(component)

    def _create_component_logger(self, component: str) -> None:
        """Create logger for specific component."""
        logger = logging.getLogger(f"tts.{component}")
        logger.setLevel(getattr(logging, self.config.level))

        # Create component-specific file handler
        log_file = Path(self.config.log_dir) / self.config.component_logs.get(
            component, f"{component}.log"
        )

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=self._parse_size(self.config.max_file_size),
            backupCount=self.config.backup_count,
        )

        # Set formatter
        if self.config.format_style == "structured":
            formatter = StructuredFormatter()
        else:
            formatter = SimpleFormatter()

        file_handler.setFormatter(formatter)

        # Add component-specific filters
        if component == "performance":
            file_handler.addFilter(PerformanceLogFilter())
        elif component == "errors":
            file_handler.addFilter(ErrorLogFilter())

        logger.addHandler(file_handler)
        self.component_loggers[component] = logger

    def _parse_size(self, size_str: str) -> int:
        """Parse size string to bytes."""
        size_str = size_str.upper()
        if size_str.endswith("KB"):
            return int(size_str[:-2]) * 1024
        elif size_str.endswith("MB"):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith("GB"):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        else:
            return int(size_str)


class LoggingManager:
    """
    Centralized logging management system.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on logging system management and Singleton Pattern
    for centralized access.

    Features:
    - Structured and simple logging formats
    - Component-specific loggers
    - Configurable log levels and rotation
    - Performance and error filtering
    - Console and file output
    """

    _instance: Optional["LoggingManager"] = None
    _initialized: bool = False

    def __new__(cls, config: Optional[LoggingConfig] = None) -> "LoggingManager":
        """Implement Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config: Optional[LoggingConfig] = None):
        """
        Initialize logging manager.

        Args:
            config: Logging configuration
        """
        if self._initialized:
            return

        self.config = config or LoggingConfig()
        self.component_manager = ComponentLogManager(self.config)
        self._setup_logging()
        self._initialized = True

    def setup_logger(
        self, name: str, component: Optional[str] = None, level: Optional[str] = None
    ) -> logging.Logger:
        """
        Set up logger with centralized configuration.

        Args:
            name: Logger name
            component: Component name for component-specific logging
            level: Optional log level override

        Returns:
            logging.Logger: Configured logger
        """
        if component:
            return self.component_manager.get_component_logger(component)

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, level or self.config.level))

        # Prevent duplicate handlers
        if logger.handlers:
            return logger

        # Console handler
        if self.config.enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, self.config.level))

            if self.config.format_style == "structured":
                console_formatter = StructuredFormatter()
            else:
                console_formatter = SimpleFormatter()

            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)

        # File handler
        if self.config.enable_file:
            log_file = Path(self.config.log_dir) / self.config.log_filename

            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=self._parse_size(self.config.max_file_size),
                backupCount=self.config.backup_count,
            )
            file_handler.setLevel(getattr(logging, self.config.level))

            if self.config.format_style == "structured":
                file_formatter = StructuredFormatter()
            else:
                file_formatter = SimpleFormatter()

            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)

        return logger

    def get_component_logger(self, component: str) -> logging.Logger:
        """
        Get component-specific logger.

        Args:
            component: Component name

        Returns:
            logging.Logger: Component logger
        """
        return self.component_manager.get_component_logger(component)

    def log_performance(
        self, operation: str, duration: float, metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log performance metrics.

        Args:
            operation: Operation name
            duration: Operation duration in seconds
            metadata: Additional metadata
        """
        perf_logger = self.get_component_logger("performance")

        log_data = {
            "operation": operation,
            "duration_seconds": duration,
            "performance": True,
        }

        if metadata:
            log_data.update(metadata)

        perf_logger.info("Performance metric", extra=log_data)

    def log_error(
        self, error: Exception, context: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log error with context.

        Args:
            error: Exception to log
            context: Additional context
        """
        error_logger = self.get_component_logger("errors")

        log_data = {"error_type": type(error).__name__, "error_message": str(error)}

        if context:
            log_data.update(context)

        error_logger.error("Error occurred", extra=log_data, exc_info=error)

    def update_log_level(self, level: str) -> None:
        """
        Update log level for all loggers.

        Args:
            level: New log level
        """
        self.config.level = level
        log_level = getattr(logging, level)

        # Update all component loggers
        for logger in self.component_manager.component_loggers.values():
            logger.setLevel(log_level)
            for handler in logger.handlers:
                handler.setLevel(log_level)

    def _setup_logging(self) -> None:
        """Set up basic logging configuration."""
        # Create log directory
        Path(self.config.log_dir).mkdir(parents=True, exist_ok=True)

        # Configure root logger
        logging.basicConfig(
            level=getattr(logging, self.config.level),
            format="%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    def _parse_size(self, size_str: str) -> int:
        """Parse size string to bytes."""
        size_str = size_str.upper()
        if size_str.endswith("KB"):
            return int(size_str[:-2]) * 1024
        elif size_str.endswith("MB"):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith("GB"):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        else:
            return int(size_str)


# Factory functions for easy access
def setup_logger(
    name: str,
    component: Optional[str] = None,
    config: Optional[LoggingConfig] = None,
    level: Optional[str] = None,
) -> logging.Logger:
    """
    Set up logger with centralized configuration.

    Args:
        name: Logger name
        component: Component name for component-specific logging
        config: Optional logging configuration
        level: Optional log level override

    Returns:
        logging.Logger: Configured logger
    """
    manager = LoggingManager(config)
    return manager.setup_logger(name, component, level)


def get_component_logger(
    component: str, config: Optional[LoggingConfig] = None
) -> logging.Logger:
    """
    Get component-specific logger.

    Args:
        component: Component name
        config: Optional logging configuration

    Returns:
        logging.Logger: Component logger
    """
    manager = LoggingManager(config)
    return manager.get_component_logger(component)


def log_performance(
    operation: str,
    duration: float,
    metadata: Optional[Dict[str, Any]] = None,
    config: Optional[LoggingConfig] = None,
) -> None:
    """
    Log performance metrics.

    Args:
        operation: Operation name
        duration: Operation duration in seconds
        metadata: Additional metadata
        config: Optional logging configuration
    """
    manager = LoggingManager(config)
    manager.log_performance(operation, duration, metadata)


def log_error(
    error: Exception,
    context: Optional[Dict[str, Any]] = None,
    config: Optional[LoggingConfig] = None,
) -> None:
    """
    Log error with context.

    Args:
        error: Exception to log
        context: Additional context
        config: Optional logging configuration
    """
    manager = LoggingManager(config)
    manager.log_error(error, context)
