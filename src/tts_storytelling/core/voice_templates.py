"""
Voice Template System

Implements SF-028: Voice Template System with reusable voice templates
and comprehensive library management. Provides template creation, storage,
retrieval, and management following Repository and Command patterns.

References:
- SF-028: Voice Template System
- FDD-3.2: Voice Customization Features
- TDD-3.1: Design Patterns for Voice Processing
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path

try:
    from src.tts_storytelling.core.voice_mapping import (
        TTSEngine,
        CrossEngineVoiceMappingService,
    )
    from src.tts_storytelling.utils.logger import setup_logger
except ImportError:
    # Fallback for testing environment
    TTSEngine = None
    CrossEngineVoiceMappingService = None
    setup_logger = None


class TemplateCategory(Enum):
    """Categories for organizing voice templates."""

    NARRATOR = "narrator"
    CHARACTER = "character"
    PROFESSIONAL = "professional"
    CONVERSATIONAL = "conversational"
    STORYTELLER = "storyteller"
    EDUCATIONAL = "educational"
    COMMERCIAL = "commercial"
    CUSTOM = "custom"


class TemplateStatus(Enum):
    """Status of voice templates."""

    ACTIVE = "active"
    DEPRECATED = "deprecated"
    EXPERIMENTAL = "experimental"
    VALIDATED = "validated"


@dataclass
class VoiceTemplate:  # pylint: disable=too-many-instance-attributes
    """
    Voice template data structure.

    Implements Value Object pattern for immutable voice configurations
    with comprehensive metadata and validation support.
    """

    id: str
    name: str
    description: str
    category: TemplateCategory
    status: TemplateStatus
    voice_characteristics: Dict[str, Any]
    engine_parameters: Dict[str, Dict[str, Any]]
    tags: Set[str]
    created_by: str
    created_at: datetime
    updated_at: datetime
    usage_count: int = 0
    version: str = "1.0"
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        """Initialize metadata if not provided."""
        if self.metadata is None:
            self.metadata = {}

        # Ensure tags is a set for internal processing
        if isinstance(self.tags, list):
            self.tags = set(self.tags)
        elif self.tags is None:
            self.tags = set()

    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary format for serialization."""
        template_dict = asdict(self)

        # Convert datetime objects to ISO format
        template_dict["created_at"] = self.created_at.isoformat()
        template_dict["updated_at"] = self.updated_at.isoformat()

        # Convert enums to values
        template_dict["category"] = self.category.value
        template_dict["status"] = self.status.value

        # Convert set to list for JSON serialization
        template_dict["tags"] = (
            list(self.tags) if isinstance(self.tags, set) else self.tags
        )

        return template_dict

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VoiceTemplate":
        """Create template from dictionary data."""
        # Convert datetime strings back to datetime objects
        data["created_at"] = datetime.fromisoformat(data["created_at"])
        data["updated_at"] = datetime.fromisoformat(data["updated_at"])

        # Convert enum values back to enums
        data["category"] = TemplateCategory(data["category"])
        data["status"] = TemplateStatus(data["status"])

        # Convert tags list to set
        if isinstance(data.get("tags"), list):
            data["tags"] = set(data["tags"])
        elif data.get("tags") is None:
            data["tags"] = set()

        return cls(**data)

    def increment_usage(self) -> None:
        """Increment usage counter."""
        self.usage_count += 1
        self.updated_at = datetime.now()

    def update_metadata(self, new_metadata: Dict[str, Any]) -> None:
        """Update template metadata."""
        if self.metadata is None:
            self.metadata = {}
        self.metadata.update(new_metadata)
        self.updated_at = datetime.now()

    def add_tags(self, new_tags: Set[str]) -> None:
        """Add new tags to template."""
        if isinstance(self.tags, list):
            self.tags = set(self.tags)
        self.tags.update(new_tags)
        self.updated_at = datetime.now()

    def is_compatible_with_engine(self, engine: TTSEngine) -> bool:
        """Check if template is compatible with specified engine."""
        if not TTSEngine:
            return True  # Fallback for testing
        return engine.value in self.engine_parameters


class TemplateRepository(ABC):
    """
    Abstract repository for voice template storage.

    Implements Repository Pattern for template persistence with
    pluggable storage backends (file, database, cloud).
    """

    @abstractmethod
    def save_template(self, template: VoiceTemplate) -> None:
        """Save voice template to storage."""
        raise NotImplementedError

    @abstractmethod
    def load_template(self, template_id: str) -> Optional[VoiceTemplate]:
        """Load voice template by ID."""
        raise NotImplementedError

    @abstractmethod
    def delete_template(self, template_id: str) -> bool:
        """Delete voice template by ID."""
        raise NotImplementedError

    @abstractmethod
    def list_templates(
        self,
        category: Optional[TemplateCategory] = None,
        status: Optional[TemplateStatus] = None,
        tags: Optional[Set[str]] = None,
    ) -> List[VoiceTemplate]:
        """List templates with optional filtering."""
        raise NotImplementedError

    @abstractmethod
    def search_templates(self, query: str) -> List[VoiceTemplate]:
        """Search templates by name, description, or tags."""
        raise NotImplementedError

    @abstractmethod
    def template_exists(self, template_id: str) -> bool:
        """Check if template exists."""
        raise NotImplementedError


class FileBasedTemplateRepository(TemplateRepository):
    """
    File-based template repository implementation.

    Stores templates as JSON files in a designated directory
    with organized folder structure and indexing.
    """

    def __init__(self, storage_path: str, logger: Optional[logging.Logger] = None):
        """Initialize file-based repository."""
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # Create category subdirectories
        for category in TemplateCategory:
            category_path = self.storage_path / category.value
            category_path.mkdir(exist_ok=True)

        self.logger = logger or logging.getLogger(__name__)
        self.index_file = self.storage_path / "template_index.json"
        self._load_index()

    def _load_index(self) -> None:
        """Load template index for fast lookups."""
        try:
            if self.index_file.exists():
                with open(self.index_file, "r", encoding="utf-8") as f:
                    self.index = json.load(f)
            else:
                self.index = {"templates": {}, "tags": {}, "categories": {}}
                self._save_index()
        except (json.JSONDecodeError, IOError) as e:
            self.logger.error("Failed to load template index: %s", e)
            self.index = {"templates": {}, "tags": {}, "categories": {}}

    def _save_index(self) -> None:
        """Save template index to file."""
        try:
            with open(self.index_file, "w", encoding="utf-8") as f:
                json.dump(self.index, f, indent=2)
        except IOError as e:
            self.logger.error("Failed to save template index: %s", e)

    def _get_template_path(self, template: VoiceTemplate) -> Path:
        """Get file path for template."""
        return self.storage_path / template.category.value / f"{template.id}.json"

    def _update_index(self, template: VoiceTemplate) -> None:
        """Update index with template information."""
        template_info = {
            "name": template.name,
            "category": template.category.value,
            "status": template.status.value,
            "tags": (
                list(template.tags) if isinstance(template.tags, set) else template.tags
            ),
            "created_at": template.created_at.isoformat(),
            "updated_at": template.updated_at.isoformat(),
            "usage_count": template.usage_count,
        }

        # Update templates index
        self.index["templates"][template.id] = template_info

        # Update tags index
        for tag in template.tags:
            if tag not in self.index["tags"]:
                self.index["tags"][tag] = []
            if template.id not in self.index["tags"][tag]:
                self.index["tags"][tag].append(template.id)

        # Update categories index
        category_key = template.category.value
        if category_key not in self.index["categories"]:
            self.index["categories"][category_key] = []
        if template.id not in self.index["categories"][category_key]:
            self.index["categories"][category_key].append(template.id)

        self._save_index()

    def _remove_from_index(self, template_id: str) -> None:
        """Remove template from index."""
        if template_id in self.index["templates"]:
            template_info = self.index["templates"][template_id]

            # Remove from tags index
            for tag in template_info.get("tags", []):
                if tag in self.index["tags"]:
                    if template_id in self.index["tags"][tag]:
                        self.index["tags"][tag].remove(template_id)
                    if not self.index["tags"][tag]:
                        del self.index["tags"][tag]

            # Remove from categories index
            category = template_info.get("category")
            if category and category in self.index["categories"]:
                if template_id in self.index["categories"][category]:
                    self.index["categories"][category].remove(template_id)

            # Remove from templates index
            del self.index["templates"][template_id]
            self._save_index()

    def save_template(self, template: VoiceTemplate) -> None:
        """Save voice template to file system."""
        try:
            template_path = self._get_template_path(template)
            template_path.parent.mkdir(parents=True, exist_ok=True)

            with open(template_path, "w", encoding="utf-8") as f:
                json.dump(template.to_dict(), f, indent=2)

            self._update_index(template)
            self.logger.info("Saved template %s to %s", template.id, template_path)

        except IOError as e:
            self.logger.error("Failed to save template %s: %s", template.id, e)
            raise

    def load_template(self, template_id: str) -> Optional[VoiceTemplate]:
        """Load voice template from file system."""
        try:
            # Check index first
            if template_id not in self.index["templates"]:
                return None

            template_info = self.index["templates"][template_id]
            category = TemplateCategory(template_info["category"])
            template_path = self.storage_path / category.value / f"{template_id}.json"

            if not template_path.exists():
                self.logger.warning("Template file not found: %s", template_path)
                self._remove_from_index(template_id)
                return None

            with open(template_path, "r", encoding="utf-8") as f:
                template_data = json.load(f)

            return VoiceTemplate.from_dict(template_data)

        except (json.JSONDecodeError, IOError, ValueError) as e:
            self.logger.error("Failed to load template %s: %s", template_id, e)
            return None

    def delete_template(self, template_id: str) -> bool:
        """Delete voice template from file system."""
        try:
            if template_id not in self.index["templates"]:
                return False

            template_info = self.index["templates"][template_id]
            category = TemplateCategory(template_info["category"])
            template_path = self.storage_path / category.value / f"{template_id}.json"

            if template_path.exists():
                template_path.unlink()

            self._remove_from_index(template_id)
            self.logger.info("Deleted template %s", template_id)
            return True

        except (IOError, ValueError) as e:
            self.logger.error("Failed to delete template %s: %s", template_id, e)
            return False

    def list_templates(
        self,
        category: Optional[TemplateCategory] = None,
        status: Optional[TemplateStatus] = None,
        tags: Optional[Set[str]] = None,
    ) -> List[VoiceTemplate]:
        """List templates with optional filtering."""
        template_ids = set(self.index["templates"].keys())

        # Filter by category
        if category:
            category_templates = set(self.index["categories"].get(category.value, []))
            template_ids &= category_templates

        # Filter by tags
        if tags:
            tag_templates = set()
            for tag in tags:
                if tag in self.index["tags"]:
                    tag_templates.update(self.index["tags"][tag])
            template_ids &= tag_templates

        # Load templates and filter by status
        templates = []
        for template_id in template_ids:
            template = self.load_template(template_id)
            if template:
                if status is None or template.status == status:
                    templates.append(template)

        # Sort by usage count (descending) then by name
        templates.sort(key=lambda t: (-t.usage_count, t.name))
        return templates

    def search_templates(self, query: str) -> List[VoiceTemplate]:
        """Search templates by name, description, or tags."""
        query_lower = query.lower()
        matching_templates = []

        for template_id, template_info in self.index["templates"].items():
            # Search in name
            if query_lower in template_info["name"].lower():
                template = self.load_template(template_id)
                if template:
                    matching_templates.append(template)
                continue

            # Search in tags
            template_tags = template_info.get("tags", [])
            if any(query_lower in tag.lower() for tag in template_tags):
                template = self.load_template(template_id)
                if template:
                    matching_templates.append(template)
                continue

            # Search in description (requires loading template)
            template = self.load_template(template_id)
            if template and query_lower in template.description.lower():
                matching_templates.append(template)

        # Remove duplicates and sort
        seen = set()
        unique_templates = []
        for template in matching_templates:
            if template.id not in seen:
                seen.add(template.id)
                unique_templates.append(template)

        unique_templates.sort(key=lambda t: (-t.usage_count, t.name))
        return unique_templates

    def template_exists(self, template_id: str) -> bool:
        """Check if template exists."""
        return template_id in self.index["templates"]


class VoiceTemplateManager:
    """
    Voice template management service.

    Implements Facade Pattern providing unified interface for template
    operations with automatic voice characteristic mapping and validation.
    """

    def __init__(
        self,
        repository: TemplateRepository,
        voice_mapping_service: Optional[CrossEngineVoiceMappingService] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize template manager."""
        self.repository = repository
        self.voice_mapping_service = voice_mapping_service

        try:
            if setup_logger and logger is None:
                self.logger = setup_logger(__name__, component="voice_customizer")
            else:
                self.logger = logger or logging.getLogger(__name__)
        except (ImportError, AttributeError):
            self.logger = logger or logging.getLogger(__name__)

        self.logger.info("Voice Template Manager initialized")

    def create_template_from_description(  # pylint: disable=too-many-arguments,too-many-positional-arguments,too-many-locals
        self,
        template_id: str,
        name: str,
        description: str,
        voice_description: str,
        category: TemplateCategory,
        tags: Optional[Set[str]] = None,
        created_by: str = "system",
        target_engines: Optional[List[TTSEngine]] = None,
    ) -> VoiceTemplate:
        """
        Create voice template from natural language description.

        Integrates with SF-026 (voice parser) and SF-027 (voice mapping)
        to automatically generate template parameters.

        Args:
            template_id: Unique template identifier
            name: Template display name
            description: Template description
            voice_description: Natural language voice description
            category: Template category
            tags: Optional tags for organization
            created_by: Template creator identifier
            target_engines: Target TTS engines (default: all supported)

        Returns:
            VoiceTemplate: Created template with mapped parameters

        Raises:
            ValueError: If template creation fails
        """
        try:
            # Generate voice characteristics and engine parameters
            if self.voice_mapping_service:
                # Get voice characteristics from description
                if (
                    hasattr(self.voice_mapping_service, "voice_parser")
                    and self.voice_mapping_service.voice_parser
                ):
                    characteristics = (
                        self.voice_mapping_service.voice_parser.parse_voice_description(
                            voice_description
                        )
                    )
                    voice_characteristics = (
                        characteristics.to_dict()
                        if hasattr(characteristics, "to_dict")
                        else {}
                    )
                else:
                    # Fallback: create basic characteristics
                    voice_characteristics = {"description": voice_description}

                # Map to engine parameters
                if target_engines is None:
                    target_engines = [TTSEngine.XTTS, TTSEngine.COQUI]

                engine_parameters = {}
                for engine in target_engines:
                    try:
                        if (
                            hasattr(self.voice_mapping_service, "voice_parser")
                            and self.voice_mapping_service.voice_parser
                        ):
                            characteristics = self.voice_mapping_service.voice_parser.parse_voice_description(
                                voice_description
                            )
                            param_set = self.voice_mapping_service.map_to_engine(
                                characteristics, engine
                            )
                            engine_parameters[engine.value] = param_set.to_dict()
                        else:
                            # Basic fallback parameters
                            engine_parameters[engine.value] = {
                                "parameters": {"description": voice_description},
                                "confidence": 0.5,
                                "metadata": {"source": "fallback"},
                            }
                    except Exception as e:  # pylint: disable=broad-exception-caught
                        # Broad exception needed for various mapping service issues
                        self.logger.warning("Failed to map to %s: %s", engine, e)
            else:
                # Fallback without mapping service
                voice_characteristics = {"description": voice_description}
                engine_parameters = {
                    "xtts": {
                        "parameters": {"description": voice_description},
                        "confidence": 0.5,
                        "metadata": {"source": "fallback"},
                    }
                }

            # Create template
            now = datetime.now()
            template = VoiceTemplate(
                id=template_id,
                name=name,
                description=description,
                category=category,
                status=TemplateStatus.ACTIVE,
                voice_characteristics=voice_characteristics,
                engine_parameters=engine_parameters,
                tags=tags or set(),
                created_by=created_by,
                created_at=now,
                updated_at=now,
                metadata={
                    "source_description": voice_description,
                    "creation_method": "automatic_mapping",
                },
            )

            self.logger.info("Created template %s from description", template_id)
            return template

        except (ValueError, KeyError, AttributeError) as e:
            self.logger.error("Failed to create template from description: %s", e)
            raise ValueError(f"Template creation failed: {e}") from e

    def save_template(self, template: VoiceTemplate) -> None:
        """Save voice template to repository."""
        try:
            # Validate template before saving
            self._validate_template(template)

            # Check for duplicate ID
            if self.repository.template_exists(template.id):
                raise ValueError(f"Template with ID '{template.id}' already exists")

            self.repository.save_template(template)
            self.logger.info("Saved template %s", template.id)

        except Exception as e:
            self.logger.error("Failed to save template %s: %s", template.id, e)
            raise

    def load_template(self, template_id: str) -> Optional[VoiceTemplate]:
        """Load voice template and increment usage counter."""
        template = self.repository.load_template(template_id)
        if template:
            template.increment_usage()
            self.repository.save_template(template)  # Update usage count
            self.logger.info(
                "Loaded template %s (usage: %d)", template_id, template.usage_count
            )
        return template

    def update_template(self, template: VoiceTemplate) -> None:
        """Update existing voice template."""
        try:
            if not self.repository.template_exists(template.id):
                raise ValueError(f"Template '{template.id}' does not exist")

            self._validate_template(template)
            template.updated_at = datetime.now()
            self.repository.save_template(template)
            self.logger.info("Updated template %s", template.id)

        except Exception as e:
            self.logger.error("Failed to update template %s: %s", template.id, e)
            raise

    def delete_template(self, template_id: str) -> bool:
        """Delete voice template."""
        success = self.repository.delete_template(template_id)
        if success:
            self.logger.info("Deleted template %s", template_id)
        else:
            self.logger.warning("Failed to delete template %s", template_id)
        return success

    def list_templates(
        self,
        category: Optional[TemplateCategory] = None,
        status: Optional[TemplateStatus] = None,
        tags: Optional[Set[str]] = None,
    ) -> List[VoiceTemplate]:
        """List templates with optional filtering."""
        return self.repository.list_templates(category, status, tags)

    def search_templates(self, query: str) -> List[VoiceTemplate]:
        """Search templates by name, description, or tags."""
        return self.repository.search_templates(query)

    def get_template_by_name(self, name: str) -> Optional[VoiceTemplate]:
        """Get template by name (returns first match)."""
        templates = self.search_templates(name)
        for template in templates:
            if template.name.lower() == name.lower():
                return template
        return None

    def get_templates_by_category(
        self, category: TemplateCategory
    ) -> List[VoiceTemplate]:
        """Get all templates in a specific category."""
        return self.list_templates(category=category)

    def get_popular_templates(self, limit: int = 10) -> List[VoiceTemplate]:
        """Get most popular templates by usage count."""
        all_templates = self.list_templates()
        all_templates.sort(key=lambda t: t.usage_count, reverse=True)
        return all_templates[:limit]

    def duplicate_template(
        self,
        source_template_id: str,
        new_template_id: str,
        new_name: Optional[str] = None,
    ) -> VoiceTemplate:
        """Create a copy of existing template with new ID."""
        source_template = self.repository.load_template(source_template_id)
        if not source_template:
            raise ValueError(f"Source template '{source_template_id}' not found")

        if self.repository.template_exists(new_template_id):
            raise ValueError(f"Template with ID '{new_template_id}' already exists")

        now = datetime.now()
        new_template = VoiceTemplate(
            id=new_template_id,
            name=new_name or f"{source_template.name} (Copy)",
            description=source_template.description,
            category=source_template.category,
            status=TemplateStatus.ACTIVE,
            voice_characteristics=source_template.voice_characteristics.copy(),
            engine_parameters={
                k: v.copy() for k, v in source_template.engine_parameters.items()
            },
            tags=(
                source_template.tags.copy()
                if isinstance(source_template.tags, set)
                else set(source_template.tags)
            ),
            created_by=source_template.created_by,
            created_at=now,
            updated_at=now,
            usage_count=0,
            version="1.0",
            metadata={
                "duplicated_from": source_template_id,
                "original_created_at": source_template.created_at.isoformat(),
            },
        )

        self.repository.save_template(new_template)
        self.logger.info(
            "Duplicated template %s to %s", source_template_id, new_template_id
        )
        return new_template

    def export_template(self, template_id: str) -> Dict[str, Any]:
        """Export template to dictionary format for sharing."""
        template = self.repository.load_template(template_id)
        if not template:
            raise ValueError(f"Template '{template_id}' not found")

        export_data = template.to_dict()
        export_data["export_timestamp"] = datetime.now().isoformat()
        export_data["export_version"] = "1.0"

        self.logger.info("Exported template %s", template_id)
        return export_data

    def import_template(
        self, template_data: Dict[str, Any], new_id: Optional[str] = None
    ) -> VoiceTemplate:
        """Import template from dictionary data."""
        try:
            # Remove export metadata
            template_data.pop("export_timestamp", None)
            template_data.pop("export_version", None)

            # Use new ID if provided
            if new_id:
                template_data["id"] = new_id

            # Check for duplicate ID
            if self.repository.template_exists(template_data["id"]):
                raise ValueError(
                    f"Template with ID '{template_data['id']}' already exists"
                )

            template = VoiceTemplate.from_dict(template_data)
            self.repository.save_template(template)

            self.logger.info("Imported template %s", template.id)
            return template

        except Exception as e:  # pylint: disable=broad-exception-caught
            # Broad exception needed to handle various import issues (JSON, validation, etc.)
            self.logger.error("Failed to import template: %s", e)
            raise ValueError(f"Template import failed: {e}") from e

    def _validate_template(self, template: VoiceTemplate) -> None:
        """Validate template data."""
        if not template.id or not template.id.strip():
            raise ValueError("Template ID cannot be empty")

        if not template.name or not template.name.strip():
            raise ValueError("Template name cannot be empty")

        if not template.description or not template.description.strip():
            raise ValueError("Template description cannot be empty")

        if not isinstance(template.voice_characteristics, dict):
            raise ValueError("Template must have voice characteristics as dictionary")

        if not template.engine_parameters:
            raise ValueError("Template must have engine parameters")

        # Validate engine compatibility
        if TTSEngine:
            for engine_name in template.engine_parameters.keys():
                try:
                    TTSEngine(engine_name)
                except ValueError:
                    self.logger.warning("Unknown engine in template: %s", engine_name)


def create_default_templates() -> List[VoiceTemplate]:
    """
    Create default voice templates for common use cases.

    Returns:
        List[VoiceTemplate]: Default templates ready for use
    """
    now = datetime.now()
    default_templates = []

    # Professional Male Narrator
    professional_male = VoiceTemplate(
        id="professional_male_narrator",
        name="Professional Male Narrator",
        description="Clear, authoritative male voice suitable for documentaries and presentations",
        category=TemplateCategory.NARRATOR,
        status=TemplateStatus.VALIDATED,
        voice_characteristics={
            "gender": "male",
            "age_group": "adult",
            "emotional_tone": "confident",
            "voice_style": "narrator",
        },
        engine_parameters={
            "xtts": {
                "parameters": {
                    "speaker_id": "male_adult_narrator",
                    "pitch": 0.85,
                    "speed": 0.9,
                    "volume": 0.8,
                    "temperature": 0.7,
                    "language": "en",
                },
                "confidence": 0.95,
                "metadata": {"quality": "high", "tested": True},
            },
            "coqui": {
                "parameters": {"pitch": 0.9, "speed": 0.9, "volume": 0.8},
                "confidence": 0.85,
                "metadata": {"quality": "medium"},
            },
        },
        tags={"male", "professional", "narrator", "documentary", "presentation"},
        created_by="system",
        created_at=now,
        updated_at=now,
        metadata={"preset": True, "quality_tested": True},
    )
    default_templates.append(professional_male)

    # Warm Female Storyteller
    warm_female = VoiceTemplate(
        id="warm_female_storyteller",
        name="Warm Female Storyteller",
        description="Gentle, engaging female voice perfect for children's stories and audiobooks",
        category=TemplateCategory.STORYTELLER,
        status=TemplateStatus.VALIDATED,
        voice_characteristics={
            "gender": "female",
            "age_group": "adult",
            "emotional_tone": "gentle",
            "voice_style": "storyteller",
        },
        engine_parameters={
            "xtts": {
                "parameters": {
                    "speaker_id": "female_adult_storyteller",
                    "pitch": 1.15,
                    "speed": 0.85,
                    "volume": 0.75,
                    "temperature": 0.6,
                    "language": "en",
                },
                "confidence": 0.93,
                "metadata": {"quality": "high", "child_friendly": True},
            },
            "coqui": {
                "parameters": {"pitch": 1.1, "speed": 0.85, "volume": 0.75},
                "confidence": 0.82,
                "metadata": {"quality": "medium"},
            },
        },
        tags={"female", "storyteller", "gentle", "children", "audiobook"},
        created_by="system",
        created_at=now,
        updated_at=now,
        metadata={"preset": True, "child_friendly": True},
    )
    default_templates.append(warm_female)

    # Conversational Assistant
    conversational = VoiceTemplate(
        id="conversational_assistant",
        name="Conversational Assistant",
        description="Natural, friendly voice for conversational AI and virtual assistants",
        category=TemplateCategory.CONVERSATIONAL,
        status=TemplateStatus.VALIDATED,
        voice_characteristics={
            "gender": "neutral",
            "age_group": "adult",
            "emotional_tone": "friendly",
            "voice_style": "conversational",
        },
        engine_parameters={
            "xtts": {
                "parameters": {
                    "speaker_id": "neutral_adult_casual",
                    "pitch": 1.0,
                    "speed": 1.0,
                    "volume": 0.8,
                    "temperature": 0.7,
                    "language": "en",
                },
                "confidence": 0.90,
                "metadata": {"quality": "high", "natural": True},
            },
            "coqui": {
                "parameters": {"pitch": 1.0, "speed": 1.0, "volume": 0.8},
                "confidence": 0.80,
                "metadata": {"quality": "medium"},
            },
        },
        tags={"neutral", "conversational", "assistant", "friendly", "natural"},
        created_by="system",
        created_at=now,
        updated_at=now,
        metadata={"preset": True, "assistant_optimized": True},
    )
    default_templates.append(conversational)

    return default_templates
