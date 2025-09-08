#!/usr/bin/env python3
"""
🎙️ Task Utilities - Common Task Execution Logic
"""

import asyncio
import time
from typing import Dict, Any, Callable

from src.tts_storytelling.performance.task_models import TaskResult


async def execute_task(
    task_id: str,
    coro_func: Callable,
    request_data: Dict[str, Any],
    timeout: float,
    retry_attempts: int,
    backoff_factor: float,
    logger: Any,
) -> TaskResult:
    """
    Execute a task with retry logic and timeout.

    Args:
        task_id: The ID of the task.
        coro_func: The coroutine function to execute.
        request_data: The data for the request.
        timeout: The timeout for the task.
        retry_attempts: The number of retry attempts.
        backoff_factor: The backoff factor for retries.
        logger: The logger to use.

    Returns:
        The result of the task execution.
    """
    start_time = time.time()

    for attempt in range(retry_attempts + 1):
        try:
            # Apply timeout to TTS generation
            result = await asyncio.wait_for(
                coro_func(request_data),
                timeout=timeout,
            )

            # Success
            execution_time = time.time() - start_time

            return TaskResult(
                task_id=task_id,
                success=True,
                result=result,
                execution_time=execution_time,
                retry_count=attempt,
                audio_data=result.get("audio_data"),
                generation_time=result.get("generation_time", 0.0),
                quality_score=result.get("quality_score", 0.0),
            )

        except asyncio.TimeoutError:
            error_msg = f"Task {task_id} timed out after {timeout}s"
            logger.warning(f"{error_msg} (attempt {attempt + 1})")

            if attempt == retry_attempts:
                return TaskResult(
                    task_id=task_id,
                    success=False,
                    error_message=error_msg,
                    execution_time=time.time() - start_time,
                    retry_count=attempt,
                )

            # Wait before retry with exponential backoff
            await asyncio.sleep(backoff_factor**attempt)

        except (RuntimeError, ValueError, OSError, TypeError) as e:
            error_msg = f"Task {task_id} failed: {str(e)}"
            logger.error(f"{error_msg} (attempt {attempt + 1})")

            if attempt == retry_attempts:
                return TaskResult(
                    task_id=task_id,
                    success=False,
                    error_message=error_msg,
                    execution_time=time.time() - start_time,
                    retry_count=attempt,
                )

            # Wait before retry
            await asyncio.sleep(backoff_factor**attempt)

    # Should not reach here
    return TaskResult(
        task_id=task_id,
        success=False,
        error_message="Unexpected error in retry loop",
        execution_time=time.time() - start_time,
    )

