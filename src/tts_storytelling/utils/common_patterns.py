"""
Common Patterns Utility Module

Provides shared utility functions to reduce code duplication across the TTS application.
This module addresses R0801 (duplicate-code) pylint warnings by centralizing commonly
repeated patterns such as logging setup, import handling, and initialization routines.

Functions:
- setup_performance_logger: Standard logging setup for performance modules
- setup_core_logger: Standard logging setup for core modules
- safe_import_with_fallback: Safe import handling with graceful fallbacks
- initialize_monitoring_component: Common monitoring component initialization
"""

import logging
from typing import Optional, Any, Dict, Callable, TypeVar, Type
from abc import ABC, abstractmethod


def setup_performance_logger(
    module_name: str,
    logger_instance: Optional[logging.Logger] = None,
    setup_logger: Optional[Callable] = None,
) -> logging.Logger:
    """
    Set up standardized logging for performance modules.

    This function reduces code duplication for the common logging setup pattern
    found throughout the performance modules.

    Args:
        module_name: The module name (typically __name__)
        logger_instance: Existing logger instance (optional)
        setup_logger: Setup logger function (optional)

    Returns:
        Configured logger instance
    """
    if logger_instance:
        return logger_instance

    try:
        if setup_logger:
            return setup_logger(module_name, component="performance")
        else:
            return logging.getLogger(module_name)
    except (ImportError, AttributeError):
        return logging.getLogger(module_name)


def setup_core_logger(
    module_name: str,
    logger_instance: Optional[logging.Logger] = None,
    setup_logger_func: Optional[Callable] = None,
    component: str = "voice_customizer",
) -> logging.Logger:
    """
    Set up standardized logging for core modules.

    This function reduces code duplication for the common logging setup pattern
    found throughout the core modules.

    Args:
        module_name: The module name (typically __name__)
        logger_instance: Existing logger instance (optional)
        setup_logger_func: Setup logger function (optional)
        component: Component name for logger

    Returns:
        Configured logger instance
    """
    if logger_instance:
        return logger_instance

    try:
        if setup_logger_func and logger_instance is None:
            from src.tts_storytelling.utils.common import setup_logger
            return setup_logger(module_name, component=component)
        else:
            return logger_instance or logging.getLogger(module_name)
    except (ImportError, AttributeError):
        return logger_instance or logging.getLogger(module_name)


def safe_import_with_fallback(
    module_name: str,
    fallback_classes: Optional[Dict[str, Any]] = None,
    availability_flag: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Safely import modules with graceful fallbacks.

    This function reduces code duplication for the common import pattern
    with fallback handling found throughout the application.

    Args:
        module_name: Name of the module to import
        fallback_classes: Dictionary of class names to None fallbacks
        availability_flag: Name of availability flag to set

    Returns:
        Dictionary containing imported classes or None values
    """
    result = {}

    try:
        imported_module = __import__(module_name, fromlist=[""])
        if fallback_classes:
            for class_name in fallback_classes:
                result[class_name] = getattr(imported_module, class_name, None)

        if availability_flag:
            result[availability_flag] = True

    except ImportError:
        if fallback_classes:
            for class_name in fallback_classes:
                result[class_name] = None

        if availability_flag:
            result[availability_flag] = False

    return result


def initialize_monitoring_component(
    component_class: Type,
    config_params: Dict[str, Any],
    logger: logging.Logger,
    component_name: str = "component",
) -> Optional[Any]:
    """
    Initialize monitoring components with standardized error handling.

    This function reduces code duplication for the common monitoring component
    initialization pattern found throughout the application.

    Args:
        component_class: Class to initialize
        config_params: Configuration parameters
        logger: Logger instance
        component_name: Name for logging purposes

    Returns:
        Initialized component instance or None
    """
    if not component_class:
        logger.warning(f"{component_name} class not available")
        return None

    try:
        instance = component_class(**config_params)
        logger.info(f"{component_name} initialized successfully")
        return instance
    except Exception as e:
        logger.warning(f"Failed to initialize {component_name}: {e}")
        return None


class StandardInitializationMixin:
    """
    Mixin class providing standard initialization patterns.

    This mixin reduces code duplication for common initialization patterns
    such as logger setup, thread locks, and monitoring flags.
    """

    def __init__(self, *args, **kwargs):
        """Initialize common attributes if not already present."""
        if not hasattr(self, "logger"):
            self.logger = logging.getLogger(self.__class__.__module__)

        if not hasattr(self, "_lock"):
            import threading

            self._lock = threading.RLock()

        if not hasattr(self, "is_monitoring"):
            self.is_monitoring = False

    def setup_logger(
        self,
        setup_logger_func: Optional[Callable] = None,
        component: str = "performance",
    ):
        """Set up logger using the standardized pattern."""
        self.logger = setup_performance_logger(
            self.__class__.__module__, getattr(self, "logger", None), setup_logger_func
        )


def create_standard_metrics_dict(
    component_name: str, start_time: float, **additional_metrics
) -> Dict[str, Any]:
    """
    Create standardized metrics dictionary.

    This function reduces code duplication for the common metrics creation
    pattern found throughout monitoring components.

    Args:
        component_name: Name of the component
        start_time: Start time for duration calculation
        **additional_metrics: Additional metrics to include

    Returns:
        Standardized metrics dictionary
    """
    import time

    base_metrics = {
        "component": component_name,
        "timestamp": time.time(),
        "duration": time.time() - start_time,
        "status": "active",
    }

    base_metrics.update(additional_metrics)
    return base_metrics


def handle_cleanup_gracefully(
    cleanup_func: Callable, component_name: str, logger: logging.Logger
) -> bool:
    """
    Handle component cleanup with standardized error handling.

    This function reduces code duplication for the common cleanup pattern
    found throughout the application.

    Args:
        cleanup_func: Function to call for cleanup
        component_name: Name for logging purposes
        logger: Logger instance

    Returns:
        True if cleanup succeeded, False otherwise
    """
    try:
        cleanup_func()
        logger.info(f"{component_name} cleaned up successfully")
        return True
    except Exception as e:
        logger.error(f"Error cleaning up {component_name}: {e}")
        return False


# Common exception handling patterns
def safe_execute_with_fallback(
    primary_func: Callable,
    fallback_func: Optional[Callable] = None,
    logger: Optional[logging.Logger] = None,
    operation_name: str = "operation",
) -> Any:
    """
    Execute function with standardized error handling and fallback.

    Args:
        primary_func: Primary function to execute
        fallback_func: Fallback function if primary fails
        logger: Logger for error reporting
        operation_name: Name for logging purposes

    Returns:
        Result of primary_func or fallback_func
    """
    try:
        return primary_func()
    except Exception as e:
        if logger:
            logger.warning(f"Failed to execute {operation_name}: {e}")

        if fallback_func:
            try:
                return fallback_func()
            except Exception as fallback_error:
                if logger:
                    logger.error(
                        f"Fallback for {operation_name} also failed: {fallback_error}"
                    )

        return None


# Monitoring thread patterns
def start_monitoring_thread(
    target_func: Callable,
    thread_name: str,
    daemon: bool = True,
    logger: Optional[logging.Logger] = None,
) -> bool:
    """
    Start monitoring thread with standardized pattern.

    Args:
        target_func: Function to run in thread
        thread_name: Name for the thread
        daemon: Whether thread should be daemon
        logger: Logger for status reporting

    Returns:
        True if thread started successfully, False otherwise
    """
    import threading

    try:
        thread = threading.Thread(target=target_func, daemon=daemon, name=thread_name)
        thread.start()

        if logger:
            logger.info(f"Started monitoring thread: {thread_name}")

        return True
    except Exception as e:
        if logger:
            logger.error(f"Failed to start monitoring thread {thread_name}: {e}")

        return False
