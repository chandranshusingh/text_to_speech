"""
Configuration Management System

Implements SF-003: Configuration Management with hierarchical loading
and environment-specific overrides following SOLID principles.

References:
- SF-003: Configuration Management
- TDD-2.0: Configuration Architecture
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod


@dataclass
class TTSConfiguration:
    """Main TTS configuration structure."""

    # XTTS Engine Configuration
    xtts_model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    xtts_device: str = "cpu"
    xtts_temperature: float = 0.75
    xtts_length_penalty: float = 1.0
    xtts_repetition_penalty: float = 5.0
    xtts_top_k: int = 50
    xtts_top_p: float = 0.85
    xtts_enable_text_splitting: bool = True

    # Audio Configuration
    audio_sample_rate: int = 24000
    audio_output_format: str = "wav"
    audio_cache_dir: str = "media/cache"
    audio_output_dir: str = "media/output"

    # Voice Configuration
    voice_templates_path: str = "config/voice_templates.json"
    voice_cache_enabled: bool = True
    voice_cache_size: int = 100

    # Performance Configuration
    max_text_length: int = 50000  # Extended for long story support
    min_text_length: int = 1
    generation_timeout: int = 30
    batch_size: int = 10

    # Logging Configuration
    log_level: str = "INFO"
    log_dir: str = "logs"
    log_rotation_size: str = "10MB"
    log_retention_days: int = 30

    # System Configuration
    temp_dir: str = "temp"
    max_memory_usage: str = "2GB"
    enable_gpu: bool = True
    gpu_memory_fraction: float = 0.8
    
    # Validation Pipeline Configuration
    use_systematic_validation: bool = True  # Enable systematic validation pipeline
    validation_fallback_on_error: bool = True  # Fallback to legacy if validation fails
    validation_min_completeness: float = 95.0  # Minimum completeness percentage required


class ConfigurationException(Exception):
    """Exception for configuration-related errors."""

    pass


class ConfigurationLoader(ABC):
    """Abstract base class for configuration loaders."""

    @abstractmethod
    def load(self, source: str) -> Dict[str, Any]:
        """Load configuration from source."""

    @abstractmethod
    def can_handle(self, source: str) -> bool:
        """Check if loader can handle the source."""


class JSONConfigurationLoader(ConfigurationLoader):
    """JSON configuration file loader."""

    def load(self, source: str) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(source, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError as e:
            raise ConfigurationException(
                f"Configuration file not found: {source}"
            ) from e
        except json.JSONDecodeError as e:
            raise ConfigurationException(
                f"Invalid JSON in configuration file: {source}"
            ) from e

    def can_handle(self, source: str) -> bool:
        """Check if source is a JSON file."""
        return source.endswith(".json")


class EnvironmentConfigurationLoader(ConfigurationLoader):
    """Environment variables configuration loader."""

    def load(self, source: str = None) -> Dict[str, Any]:
        """Load configuration from environment variables."""
        config = {}
        prefix = "TTS_"

        for key, value in os.environ.items():
            if key.startswith(prefix):
                config_key = key[len(prefix) :].lower()

                # Type conversion
                if value.lower() in ("true", "false"):
                    config[config_key] = value.lower() == "true"
                elif value.isdigit():
                    config[config_key] = int(value)
                elif self._is_float(value):
                    config[config_key] = float(value)
                else:
                    config[config_key] = value

        return config

    def can_handle(self, source: str) -> bool:
        """Environment loader can always handle any source."""
        return True

    def _is_float(self, value: str) -> bool:
        """Check if string represents a float."""
        try:
            float(value)
            return True
        except ValueError:
            return False


class ConfigurationManager:
    """
    Hierarchical configuration management system.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on configuration loading and management.

    Features:
    - Hierarchical configuration loading
    - Environment-specific overrides
    - Type-safe configuration structure
    - Multiple configuration sources
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize configuration manager.

        Args:
            logger: Optional logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
        self.loaders = [JSONConfigurationLoader(), EnvironmentConfigurationLoader()]
        self._config: Optional[TTSConfiguration] = None
        self._config_sources: list = []

    def load_configuration(
        self, config_files: Optional[list] = None, environment: Optional[str] = None
    ) -> TTSConfiguration:
        """
        Load configuration with hierarchical loading and environment overrides.

        Args:
            config_files: List of configuration file paths
            environment: Environment name (dev, test, prod)

        Returns:
            TTSConfiguration: Loaded configuration
        """
        # Start with default configuration
        config_dict = asdict(TTSConfiguration())
        self._config_sources = ["defaults"]

        # Load base configuration files
        if config_files:
            for config_file in config_files:
                if Path(config_file).exists():
                    config_dict.update(self._load_from_file(config_file))
                    self._config_sources.append(config_file)

        # Load environment-specific configuration
        if environment:
            env_config_file = f"config/config_{environment}.json"
            if Path(env_config_file).exists():
                config_dict.update(self._load_from_file(env_config_file))
                self._config_sources.append(env_config_file)

        # Load environment variables (highest priority)
        env_config = self._load_from_environment()
        if env_config:
            config_dict.update(env_config)
            self._config_sources.append("environment_variables")

        # Create typed configuration
        try:
            self._config = TTSConfiguration(**config_dict)
        except TypeError as e:
            raise ConfigurationException(f"Invalid configuration structure: {e}") from e

        self._validate_configuration()
        self._create_directories()

        self.logger.info(f"Configuration loaded from sources: {self._config_sources}")
        return self._config

    def get_configuration(self) -> TTSConfiguration:
        """
        Get current configuration.

        Returns:
            TTSConfiguration: Current configuration
        """
        if self._config is None:
            self._config = self.load_configuration()

        return self._config

    def update_configuration(self, updates: Dict[str, Any]) -> None:
        """
        Update configuration with new values.

        Args:
            updates: Dictionary of configuration updates
        """
        if self._config is None:
            self._config = self.load_configuration()

        # Update configuration
        for key, value in updates.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
                self.logger.debug("Updated configuration: %s = %s", key, value)
            else:
                self.logger.warning("Unknown configuration key: %s", key)

        self._validate_configuration()

    def save_configuration(self, file_path: str) -> None:
        """
        Save current configuration to file.

        Args:
            file_path: Path to save configuration
        """
        if self._config is None:
            raise ConfigurationException("No configuration loaded")

        config_dict = asdict(self._config)

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(config_dict, f, indent=2)

            self.logger.info("Configuration saved to: %s", file_path)
        except IOError as e:
            raise ConfigurationException(f"Failed to save configuration: {e}") from e

    def get_config_sources(self) -> list:
        """
        Get list of configuration sources.

        Returns:
            list: List of configuration sources
        """
        return self._config_sources.copy()

    def _load_from_file(self, file_path: str) -> Dict[str, Any]:
        """Load configuration from file using appropriate loader."""
        for loader in self.loaders:
            if loader.can_handle(file_path):
                return loader.load(file_path)

        raise ConfigurationException(f"No loader available for file: {file_path}")

    def _load_from_environment(self) -> Dict[str, Any]:
        """Load configuration from environment variables."""
        env_loader = EnvironmentConfigurationLoader()
        return env_loader.load()

    def _validate_configuration(self) -> None:
        """Validate configuration values."""
        if self._config is None:
            return

        # Validate text length limits
        if self._config.min_text_length >= self._config.max_text_length:
            raise ConfigurationException(
                "min_text_length must be less than max_text_length"
            )

        # Validate directories
        required_dirs = [
            self._config.audio_cache_dir,
            self._config.audio_output_dir,
            self._config.log_dir,
            self._config.temp_dir,
        ]

        for dir_path in required_dirs:
            if not dir_path or not isinstance(dir_path, str):
                raise ConfigurationException(f"Invalid directory path: {dir_path}")

        # Validate audio format
        if self._config.audio_output_format not in ["wav", "mp3", "flac"]:
            raise ConfigurationException(
                f"Unsupported audio format: {self._config.audio_output_format}"
            )

        # Validate log level
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self._config.log_level not in valid_log_levels:
            raise ConfigurationException(f"Invalid log level: {self._config.log_level}")

    def _create_directories(self) -> None:
        """Create required directories if they don't exist."""
        if self._config is None:
            return

        directories = [
            self._config.audio_cache_dir,
            self._config.audio_output_dir,
            self._config.log_dir,
            self._config.temp_dir,
        ]

        for directory in directories:
            try:
                Path(directory).mkdir(parents=True, exist_ok=True)
                self.logger.debug(f"Created directory: {directory}")
            except OSError as e:
                self.logger.warning(f"Failed to create directory {directory}: {e}")


# Factory function for easy configuration creation
def create_configuration_manager(
    config_files: Optional[list] = None,
    environment: Optional[str] = None,
    logger: Optional[logging.Logger] = None,
) -> ConfigurationManager:
    """
    Create and initialize configuration manager.

    Args:
        config_files: List of configuration file paths
        environment: Environment name
        logger: Optional logger instance

    Returns:
        ConfigurationManager: Configured manager instance
    """
    manager = ConfigurationManager(logger=logger)
    manager.load_configuration(config_files=config_files, environment=environment)
    return manager
