"""
Generation Status Tracking System

Implements SF-021: Generation Status Tracking with real-time progress
monitoring and completion time estimation.

References:
- SF-021: Generation Status Tracking
- TDD-2.0: Status Tracking Architecture
"""

import time
import threading
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass, asdict
from enum import Enum
from abc import ABC, abstractmethod
import logging


class TaskStatus(Enum):
    """Task status enumeration."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Task priority enumeration."""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TaskProgress:
    """Task progress information."""

    current_step: int = 0
    total_steps: int = 100
    percentage: float = 0.0
    current_operation: str = ""
    estimated_remaining_seconds: Optional[float] = None

    def update(self, current_step: int, operation: str = "") -> None:
        """Update progress information."""
        self.current_step = current_step
        self.percentage = (
            (current_step / self.total_steps) * 100 if self.total_steps > 0 else 0
        )
        if operation:
            self.current_operation = operation


@dataclass
class TaskInfo:
    """Complete task information."""

    task_id: str
    task_type: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    progress: TaskProgress = None
    metadata: Dict[str, Any] = None
    error_message: Optional[str] = None
    result: Optional[Any] = None

    def __post_init__(self):
        """Initialize default values."""
        if self.progress is None:
            self.progress = TaskProgress()
        if self.metadata is None:
            self.metadata = {}

    @property
    def duration_seconds(self) -> Optional[float]:
        """Get task duration in seconds."""
        if self.started_at is None:
            return None

        end_time = self.completed_at or datetime.now()
        return (end_time - self.started_at).total_seconds()

    @property
    def estimated_completion_time(self) -> Optional[datetime]:
        """Get estimated completion time."""
        if (
            self.status != TaskStatus.RUNNING
            or self.progress.estimated_remaining_seconds is None
        ):
            return None

        return datetime.now() + timedelta(
            seconds=self.progress.estimated_remaining_seconds
        )


class ITaskStatusObserver(ABC):
    """Interface for task status observers."""

    @abstractmethod
    def on_task_started(self, task_info: TaskInfo) -> None:
        """Called when task starts."""
        pass

    @abstractmethod
    def on_task_progress(self, task_info: TaskInfo) -> None:
        """Called when task progress updates."""
        pass

    @abstractmethod
    def on_task_completed(self, task_info: TaskInfo) -> None:
        """Called when task completes."""
        pass

    @abstractmethod
    def on_task_failed(self, task_info: TaskInfo) -> None:
        """Called when task fails."""
        pass


class TaskExecutionContext:
    """
    Context for task execution with progress tracking.

    Implements context manager pattern for automatic progress tracking.
    """

    def __init__(
        self, task_tracker: "TaskStatusTracker", task_id: str, total_steps: int = 100
    ):
        """
        Initialize task execution context.

        Args:
            task_tracker: Task status tracker
            task_id: Task identifier
            total_steps: Total number of steps
        """
        self.task_tracker = task_tracker
        self.task_id = task_id
        self.total_steps = total_steps
        self.start_time = None
        self.step_times: List[float] = []

    def __enter__(self) -> "TaskExecutionContext":
        """Enter execution context."""
        self.start_time = time.time()
        self.task_tracker.start_task(self.task_id)
        self.task_tracker.update_progress(
            self.task_id, 0, self.total_steps, "Starting task"
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Exit execution context."""
        if exc_type is None:
            self.task_tracker.complete_task(
                self.task_id, result="Task completed successfully"
            )
        else:
            self.task_tracker.fail_task(self.task_id, str(exc_val))

    def update_progress(self, step: int, operation: str = "") -> None:
        """
        Update task progress.

        Args:
            step: Current step number
            operation: Current operation description
        """
        current_time = time.time()

        # Record step time for estimation
        if self.start_time:
            self.step_times.append(current_time - self.start_time)

        # Calculate estimated remaining time
        estimated_remaining = None
        if len(self.step_times) > 1 and step > 0:
            avg_step_time = sum(self.step_times) / len(self.step_times)
            remaining_steps = self.total_steps - step
            estimated_remaining = avg_step_time * remaining_steps

        self.task_tracker.update_progress(
            self.task_id, step, self.total_steps, operation, estimated_remaining
        )


class TaskStatusTracker:
    """
    Real-time task status tracking system.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on task status and progress tracking.

    Features:
    - Real-time progress monitoring
    - Completion time estimation
    - Task lifecycle management
    - Observer pattern for notifications
    - Thread-safe operations
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize task status tracker.

        Args:
            logger: Optional logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
        self._tasks: Dict[str, TaskInfo] = {}
        self._observers: List[ITaskStatusObserver] = []
        self._lock = threading.RLock()

    def create_task(
        self,
        task_type: str,
        priority: TaskPriority = TaskPriority.NORMAL,
        metadata: Optional[Dict[str, Any]] = None,
        total_steps: int = 100,
    ) -> str:
        """
        Create new task for tracking.

        Args:
            task_type: Type of task
            priority: Task priority
            metadata: Additional task metadata
            total_steps: Total number of steps for progress tracking

        Returns:
            str: Unique task identifier
        """
        with self._lock:
            task_id = str(uuid.uuid4())

            task_info = TaskInfo(
                task_id=task_id,
                task_type=task_type,
                status=TaskStatus.PENDING,
                priority=priority,
                created_at=datetime.now(),
                progress=TaskProgress(total_steps=total_steps),
                metadata=metadata or {},
            )

            self._tasks[task_id] = task_info

            self.logger.info(f"Created task {task_id} of type {task_type}")
            return task_id

    def start_task(self, task_id: str) -> None:
        """
        Start task execution.

        Args:
            task_id: Task identifier
        """
        with self._lock:
            if task_id not in self._tasks:
                raise ValueError(f"Task {task_id} not found")

            task_info = self._tasks[task_id]
            task_info.status = TaskStatus.RUNNING
            task_info.started_at = datetime.now()

            self.logger.info(f"Started task {task_id}")
            self._notify_observers("on_task_started", task_info)

    def update_progress(
        self,
        task_id: str,
        current_step: int,
        total_steps: Optional[int] = None,
        operation: str = "",
        estimated_remaining_seconds: Optional[float] = None,
    ) -> None:
        """
        Update task progress.

        Args:
            task_id: Task identifier
            current_step: Current step number
            total_steps: Total steps (optional update)
            operation: Current operation description
            estimated_remaining_seconds: Estimated remaining time
        """
        with self._lock:
            if task_id not in self._tasks:
                raise ValueError(f"Task {task_id} not found")

            task_info = self._tasks[task_id]

            if total_steps is not None:
                task_info.progress.total_steps = total_steps

            task_info.progress.update(current_step, operation)

            if estimated_remaining_seconds is not None:
                task_info.progress.estimated_remaining_seconds = (
                    estimated_remaining_seconds
                )

            self.logger.debug(
                f"Task {task_id} progress: {task_info.progress.percentage:.1f}% - {operation}"
            )
            self._notify_observers("on_task_progress", task_info)

    def complete_task(self, task_id: str, result: Optional[Any] = None) -> None:
        """
        Mark task as completed.

        Args:
            task_id: Task identifier
            result: Task result
        """
        with self._lock:
            if task_id not in self._tasks:
                raise ValueError(f"Task {task_id} not found")

            task_info = self._tasks[task_id]
            task_info.status = TaskStatus.COMPLETED
            task_info.completed_at = datetime.now()
            task_info.progress.percentage = 100.0
            task_info.result = result

            self.logger.info(
                f"Completed task {task_id} in {task_info.duration_seconds:.2f}s"
            )
            self._notify_observers("on_task_completed", task_info)

    def fail_task(self, task_id: str, error_message: str) -> None:
        """
        Mark task as failed.

        Args:
            task_id: Task identifier
            error_message: Error description
        """
        with self._lock:
            if task_id not in self._tasks:
                raise ValueError(f"Task {task_id} not found")

            task_info = self._tasks[task_id]
            task_info.status = TaskStatus.FAILED
            task_info.completed_at = datetime.now()
            task_info.error_message = error_message

            self.logger.error(f"Task {task_id} failed: {error_message}")
            self._notify_observers("on_task_failed", task_info)

    def cancel_task(self, task_id: str) -> None:
        """
        Cancel task execution.

        Args:
            task_id: Task identifier
        """
        with self._lock:
            if task_id not in self._tasks:
                raise ValueError(f"Task {task_id} not found")

            task_info = self._tasks[task_id]
            task_info.status = TaskStatus.CANCELLED
            task_info.completed_at = datetime.now()

            self.logger.info(f"Cancelled task {task_id}")

    def get_task_status(self, task_id: str) -> Optional[TaskInfo]:
        """
        Get task status information.

        Args:
            task_id: Task identifier

        Returns:
            Optional[TaskInfo]: Task information or None if not found
        """
        with self._lock:
            return self._tasks.get(task_id)

    def get_all_tasks(
        self,
        status_filter: Optional[TaskStatus] = None,
        task_type_filter: Optional[str] = None,
    ) -> List[TaskInfo]:
        """
        Get all tasks with optional filtering.

        Args:
            status_filter: Filter by task status
            task_type_filter: Filter by task type

        Returns:
            List[TaskInfo]: Filtered task list
        """
        with self._lock:
            tasks = list(self._tasks.values())

            if status_filter:
                tasks = [t for t in tasks if t.status == status_filter]

            if task_type_filter:
                tasks = [t for t in tasks if t.task_type == task_type_filter]

            return tasks

    def get_running_tasks(self) -> List[TaskInfo]:
        """
        Get all running tasks.

        Returns:
            List[TaskInfo]: List of running tasks
        """
        return self.get_all_tasks(status_filter=TaskStatus.RUNNING)

    def cleanup_completed_tasks(self, older_than_hours: int = 24) -> int:
        """
        Clean up completed tasks older than specified time.

        Args:
            older_than_hours: Remove tasks older than this many hours

        Returns:
            int: Number of tasks removed
        """
        with self._lock:
            cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
            tasks_to_remove = []

            for task_id, task_info in self._tasks.items():
                if (
                    task_info.status
                    in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
                    and task_info.completed_at
                    and task_info.completed_at < cutoff_time
                ):
                    tasks_to_remove.append(task_id)

            for task_id in tasks_to_remove:
                del self._tasks[task_id]

            self.logger.info(f"Cleaned up {len(tasks_to_remove)} completed tasks")
            return len(tasks_to_remove)

    def add_observer(self, observer: ITaskStatusObserver) -> None:
        """
        Add task status observer.

        Args:
            observer: Status observer
        """
        self._observers.append(observer)

    def remove_observer(self, observer: ITaskStatusObserver) -> None:
        """
        Remove task status observer.

        Args:
            observer: Status observer
        """
        if observer in self._observers:
            self._observers.remove(observer)

    def create_execution_context(
        self,
        task_type: str,
        total_steps: int = 100,
        priority: TaskPriority = TaskPriority.NORMAL,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> TaskExecutionContext:
        """
        Create task execution context for automatic tracking.

        Args:
            task_type: Type of task
            total_steps: Total number of steps
            priority: Task priority
            metadata: Additional metadata

        Returns:
            TaskExecutionContext: Execution context
        """
        task_id = self.create_task(task_type, priority, metadata, total_steps)
        return TaskExecutionContext(self, task_id, total_steps)

    def _notify_observers(self, method_name: str, task_info: TaskInfo) -> None:
        """Notify all observers of task status change."""
        for observer in self._observers:
            try:
                getattr(observer, method_name)(task_info)
            except Exception as e:
                self.logger.error(f"Observer notification failed: {e}")


# Global tracker instance (Singleton pattern)
_global_tracker: Optional[TaskStatusTracker] = None
_tracker_lock = threading.RLock()


def get_status_tracker(logger: Optional[logging.Logger] = None) -> TaskStatusTracker:
    """
    Get global task status tracker instance.

    Args:
        logger: Optional logger instance

    Returns:
        TaskStatusTracker: Global tracker instance
    """
    global _global_tracker

    with _tracker_lock:
        if _global_tracker is None:
            _global_tracker = TaskStatusTracker(logger)
        return _global_tracker


def create_task(
    task_type: str,
    priority: TaskPriority = TaskPriority.NORMAL,
    metadata: Optional[Dict[str, Any]] = None,
    total_steps: int = 100,
) -> str:
    """
    Create new task using global tracker.

    Args:
        task_type: Type of task
        priority: Task priority
        metadata: Additional task metadata
        total_steps: Total number of steps

    Returns:
        str: Task identifier
    """
    tracker = get_status_tracker()
    return tracker.create_task(task_type, priority, metadata, total_steps)


def track_task_execution(
    task_type: str,
    total_steps: int = 100,
    priority: TaskPriority = TaskPriority.NORMAL,
    metadata: Optional[Dict[str, Any]] = None,
) -> TaskExecutionContext:
    """
    Create task execution context using global tracker.

    Args:
        task_type: Type of task
        total_steps: Total number of steps
        priority: Task priority
        metadata: Additional metadata

    Returns:
        TaskExecutionContext: Execution context
    """
    tracker = get_status_tracker()
    return tracker.create_execution_context(task_type, total_steps, priority, metadata)
