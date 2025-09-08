"""
Data models for asynchronous tasks and workflows.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, Optional

@dataclass
class TaskResult:
    """Result of async task execution."""

    task_id: str
    success: bool = False
    result: Any = None
    error_message: str = ""
    execution_time: float = 0.0
    retry_count: int = 0
    priority: "ProcessingPriority" = field(default="NORMAL")
    metadata: Dict[str, Any] = field(default_factory=dict)

    # TTS-specific fields
    audio_data: Optional[bytes] = None
    generation_time: float = 0.0
    quality_score: float = 0.0

class ProcessingPriority(Enum):
    """Task processing priority levels."""

    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4

class WorkflowStage(Enum):
    """Workflow processing stages."""

    TEXT_PARSING = "text_parsing"
    VOICE_ANALYSIS = "voice_analysis"
    AUDIO_GENERATION = "audio_generation"
    AUDIO_ENHANCEMENT = "audio_enhancement"
    QUALITY_VALIDATION = "quality_validation"
    OUTPUT_FORMATTING = "output_formatting"

@dataclass
class WorkflowResult:
    """Result of workflow execution."""

    workflow_id: str
    success: bool = False
    data: Dict[str, Any] = field(default_factory=dict)
    execution_time: float = 0.0
    stage_times: Dict[WorkflowStage, float] = field(default_factory=dict)
    error_message: str = ""

