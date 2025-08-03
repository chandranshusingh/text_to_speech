"""
Configuration Manager - Centralized settings management for TTS application.

This module provides comprehensive configuration management including
default settings, user preferences, and environment-specific configurations.
"""

import logging
import json
from pathlib import Path
from typing import Dict, Any, Optional

# Try to import yaml
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

logger = logging.getLogger(__name__)


class ConfigManager:
    """
    Centralized configuration management for TTS storytelling application.

    Handles default settings, user preferences, and environment-specific
    configurations with support for multiple formats.
    """

    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize the configuration manager.

        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = config_dir or Path("config")
        self.config_dir.mkdir(parents=True, exist_ok=True)

        self.default_config = self._get_default_config()
        self.user_config = {}
        self.environment_config = {}

        logger.info(
            "Config Manager initialized with config directory: %s", self.config_dir
        )

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration settings."""
        return {
            "tts": {
                "model_path": "ai4bharat/indic-parler-tts-pretrained",
                "device": "auto",  # auto, cuda, cpu
                "batch_size": 1,
                "max_text_length": 1000,
                "sampling_rate": 22050,
            },
            "voice": {
                "default_gender": "male",
                "default_age": "adult",
                "default_tone": "neutral",
                "default_emotion": "neutral",
                "default_pace": "moderate",
                "default_pitch": "normal",
                "default_clarity": "clear",
            },
            "audio": {
                "output_format": "wav",
                "quality": "high",  # low, medium, high
                "normalize": True,
                "enhance_clarity": False,
                "remove_noise": False,
                "supported_formats": ["wav", "mp3", "flac", "ogg"],
            },
            "paths": {
                "output_dir": "output/generated_audio",
                "voice_samples_dir": "data/voice_samples",
                "logs_dir": "output/logs",
                "temp_dir": "temp",
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file": "tts_storytelling.log",
                "max_file_size": 10 * 1024 * 1024,  # 10MB
                "backup_count": 5,
            },
            "performance": {
                "enable_caching": True,
                "cache_size": 100,
                "parallel_processing": False,
                "memory_limit": 4 * 1024 * 1024 * 1024,  # 4GB
            },
            "languages": {
                "default": "hindi",
                "supported": [
                    "hindi",
                    "bengali",
                    "tamil",
                    "telugu",
                    "marathi",
                    "gujarati",
                    "kannada",
                    "malayalam",
                    "punjabi",
                    "urdu",
                    "english",
                    "assamese",
                    "bodo",
                    "dogri",
                    "konkani",
                    "kashmiri",
                    "maithili",
                    "manipuri",
                    "nepali",
                    "odia",
                    "sanskrit",
                    "santali",
                    "sindhi",
                ],
            },
        }

    def load_config(self, config_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Load configuration from file.

        Args:
            config_file: Name of configuration file (optional)

        Returns:
            Merged configuration dictionary
        """
        config_file = config_file or "settings.yaml"
        config_path = self.config_dir / config_file

        try:
            if config_path.exists():
                logger.info("Loading configuration from: %s", config_path)

                if config_path.suffix.lower() in [".yaml", ".yml"]:
                    if not YAML_AVAILABLE:
                        logger.error("YAML support not available. Please install PyYAML.")
                        self.user_config = {}
                    else:
                        with open(config_path, "r", encoding="utf-8") as f:
                            self.user_config = yaml.safe_load(f) or {}
                elif config_path.suffix.lower() == ".json":
                    with open(config_path, "r", encoding="utf-8") as f:
                        self.user_config = json.load(f)
                else:
                    logger.warning(
                        "Unsupported config file format: %s", config_path.suffix
                    )
                    self.user_config = {}
            else:
                logger.info("Config file not found: %s, using defaults", config_path)
                self.user_config = {}

        except (OSError, IOError, json.JSONDecodeError) as e:
            logger.error("Failed to load configuration: %s", e)
            self.user_config = {}
        except yaml.YAMLError as e:
            if YAML_AVAILABLE:
                logger.error("Failed to parse YAML configuration: %s", e)
            self.user_config = {}

        # Merge configurations
        return self._merge_configs()

    def save_config(
        self, config: Dict[str, Any], config_file: Optional[str] = None
    ) -> bool:
        """
        Save configuration to file.

        Args:
            config: Configuration dictionary to save
            config_file: Name of configuration file (optional)

        Returns:
            True if successful, False otherwise
        """
        config_file = config_file or "settings.yaml"
        config_path = self.config_dir / config_file

        try:
            logger.info("Saving configuration to: %s", config_path)

            # Create backup if file exists
            if config_path.exists():
                backup_path = config_path.with_suffix(config_path.suffix + ".backup")
                config_path.rename(backup_path)
                logger.info("Backup created: %s", backup_path)

            # Save new configuration
            if config_path.suffix.lower() in [".yaml", ".yml"]:
                if not YAML_AVAILABLE:
                    logger.error("YAML support not available. Please install PyYAML.")
                    return False
                with open(config_path, "w", encoding="utf-8") as f:
                    yaml.dump(config, f, default_flow_style=False, indent=2)
            elif config_path.suffix.lower() == ".json":
                with open(config_path, "w", encoding="utf-8") as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
            else:
                logger.error("Unsupported config file format: %s", config_path.suffix)
                return False

            logger.info("Configuration saved successfully")
            return True

        except (OSError, IOError, json.JSONDecodeError) as e:
            logger.error("Failed to save configuration: %s", e)
            return False
        except yaml.YAMLError as e:
            if YAML_AVAILABLE:
                logger.error("Failed to save YAML configuration: %s", e)
            return False

    def _merge_configs(self) -> Dict[str, Any]:
        """
        Merge default, user, and environment configurations.

        Returns:
            Merged configuration dictionary
        """
        merged = self.default_config.copy()

        # Deep merge user configuration
        self._deep_merge(merged, self.user_config)

        # Deep merge environment configuration
        self._deep_merge(merged, self.environment_config)

        return merged

    def _deep_merge(self, base: Dict[str, Any], update: Dict[str, Any]) -> None:
        """
        Deep merge two dictionaries.

        Args:
            base: Base dictionary to update
            update: Dictionary with updates
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def get_setting(self, key_path: str, default: Any = None) -> Any:
        """
        Get a specific setting using dot notation.

        Args:
            key_path: Path to setting (e.g., 'tts.model_path')
            default: Default value if setting not found

        Returns:
            Setting value or default
        """
        keys = key_path.split(".")
        config = self._merge_configs()

        try:
            for key in keys:
                config = config[key]
            return config
        except (KeyError, TypeError):
            logger.warning(
                "Setting not found: %s, using default: %s", key_path, default
            )
            return default

    def set_setting(self, key_path: str, value: Any) -> bool:
        """
        Set a specific setting using dot notation.

        Args:
            key_path: Path to setting (e.g., 'tts.model_path')
            value: Value to set

        Returns:
            True if successful, False otherwise
        """
        try:
            keys = key_path.split(".")
            config = self.user_config

            # Navigate to the parent dictionary
            for key in keys[:-1]:
                if key not in config:
                    config[key] = {}
                config = config[key]

            # Set the value
            config[keys[-1]] = value

            logger.info("Setting updated: %s = %s", key_path, value)
            return True

        except (KeyError, TypeError, ValueError) as e:
            logger.error("Failed to set setting %s: %s", key_path, e)
            return False

    def get_tts_config(self) -> Dict[str, Any]:
        """Get TTS-specific configuration."""
        return self.get_setting("tts", {})

    def get_voice_config(self) -> Dict[str, Any]:
        """Get voice-specific configuration."""
        return self.get_setting("voice", {})

    def get_audio_config(self) -> Dict[str, Any]:
        """Get audio-specific configuration."""
        return self.get_setting("audio", {})

    def get_paths_config(self) -> Dict[str, Any]:
        """Get paths-specific configuration."""
        return self.get_setting("paths", {})

    def validate_config(self) -> Dict[str, Any]:
        """
        Validate current configuration.

        Returns:
            Dictionary with validation results
        """
        validation = {"valid": True, "warnings": [], "errors": []}

        config = self._merge_configs()

        try:
            # Validate TTS settings
            tts_config = config.get("tts", {})
            if not tts_config.get("model_path"):
                validation["errors"].append("TTS model path not specified")

            # Validate audio settings
            audio_config = config.get("audio", {})
            if audio_config.get("output_format") not in audio_config.get(
                "supported_formats", []
            ):
                validation["warnings"].append(
                    "Output format not in supported formats list"
                )

            # Validate paths
            paths_config = config.get("paths", {})
            for path_key, path_value in paths_config.items():
                if not path_value:
                    validation["warnings"].append(f"Path {path_key} is empty")

            # Validate logging settings
            logging_config = config.get("logging", {})
            if logging_config.get("level") not in [
                "DEBUG",
                "INFO",
                "WARNING",
                "ERROR",
                "CRITICAL",
            ]:
                validation["errors"].append("Invalid logging level")

            if validation["errors"]:
                validation["valid"] = False

        except (KeyError, TypeError, ValueError) as e:
            validation["valid"] = False
            validation["errors"].append(f"Configuration validation failed: {e}")

        return validation

    def create_default_config_file(self, config_file: str = "settings.yaml") -> bool:
        """
        Create a default configuration file.

        Args:
            config_file: Name of the configuration file

        Returns:
            True if successful, False otherwise
        """
        return self.save_config(self.default_config, config_file)
