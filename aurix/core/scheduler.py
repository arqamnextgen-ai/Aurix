"""Background Task Scheduler and Proactive Notification Subsystem for Aurix.

Provides continuous background task management, recurring jobs, prioritization,
and proactive alerts when monitored conditions, completions, or anomalies arise.
"""

import time
import uuid
import logging
from enum import Enum
from typing import Dict, Any, Optional, List, Callable
from pydantic import BaseModel, Field

logger = logging.getLogger("aurix.core.scheduler")


class TaskPriority(str, Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    URGENT = "URGENT"


class NotificationSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class ProactiveNotification(BaseModel):
    """Proactive event emitted by background processes for human or supervisor awareness."""
    notification_id: str = Field(default_factory=lambda: f"notif-{uuid.uuid4().hex[:8]}")
    severity: NotificationSeverity = NotificationSeverity.INFO
    title: str
    message: str
    source_task_id: str
    timestamp: float = Field(default_factory=time.time)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ScheduledTask:
    """Encapsulates a managed task scheduled for deferred or recurring execution."""

    def __init__(
        self,
        task_id: str,
        name: str,
        action: Callable[..., Any],
        interval_seconds: float = 0.0,
        priority: TaskPriority = TaskPriority.NORMAL,
        max_runs: Optional[int] = None,
        arguments: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.task_id = task_id
        self.name = name
        self.action = action
        self.interval_seconds = interval_seconds
        self.priority = priority
        self.max_runs = max_runs
        self.arguments = arguments or {}
        self.run_count = 0
        self.last_run_at: Optional[float] = None
        self.next_run_at = time.time()
        self.is_active = True
        self.last_error: Optional[str] = None


class BackgroundScheduler:
    """Manages background task execution queues and dispatches proactive notifications."""

    def __init__(self) -> None:
        self._tasks: Dict[str, ScheduledTask] = {}
        self._notifications: List[ProactiveNotification] = []

    def schedule(
        self,
        task_id: str,
        name: str,
        action: Callable[..., Any],
        interval_seconds: float = 0.0,
        priority: TaskPriority = TaskPriority.NORMAL,
        max_runs: Optional[int] = None,
        arguments: Optional[Dict[str, Any]] = None,
        delay_seconds: float = 0.0,
    ) -> ScheduledTask:
        """Schedules a new background task."""
        task = ScheduledTask(
            task_id=task_id,
            name=name,
            action=action,
            interval_seconds=interval_seconds,
            priority=priority,
            max_runs=max_runs,
            arguments=arguments,
        )
        task.next_run_at = time.time() + delay_seconds
        self._tasks[task_id] = task
        logger.info("Scheduled task '%s' (ID: %s, Interval: %ss)", name, task_id, interval_seconds)
        return task

    def cancel(self, task_id: str) -> bool:
        """Cancels a scheduled task."""
        if task_id in self._tasks:
            self._tasks[task_id].is_active = False
            del self._tasks[task_id]
            return True
        return False

    def tick(self, now: Optional[float] = None) -> List[Any]:
        """Processes all due tasks at the specified timestamp."""
        current_time = now if now is not None else time.time()
        results = []

        # Sort active tasks by priority (URGENT > HIGH > NORMAL > LOW)
        priority_weights = {
            TaskPriority.URGENT: 4,
            TaskPriority.HIGH: 3,
            TaskPriority.NORMAL: 2,
            TaskPriority.LOW: 1,
        }

        due_tasks = [
            t for t in self._tasks.values()
            if t.is_active and current_time >= t.next_run_at
        ]
        due_tasks.sort(key=lambda t: priority_weights.get(t.priority, 0), reverse=True)

        for task in due_tasks:
            try:
                res = task.action(**task.arguments)
                task.run_count += 1
                task.last_run_at = current_time
                results.append({"task_id": task.task_id, "success": True, "result": res})

                # Proactive notification on completion
                self.notify(
                    title=f"Task Completed: {task.name}",
                    message=f"Task '{task.name}' successfully executed (Run {task.run_count}).",
                    severity=NotificationSeverity.INFO,
                    source_task_id=task.task_id,
                )

                if task.max_runs and task.run_count >= task.max_runs:
                    task.is_active = False
                elif task.interval_seconds > 0:
                    task.next_run_at = current_time + task.interval_seconds
                else:
                    task.is_active = False

            except Exception as exc:
                task.last_error = str(exc)
                logger.error("Error in scheduled task '%s': %s", task.name, str(exc))
                results.append({"task_id": task.task_id, "success": False, "error": str(exc)})
                
                # Proactive warning notification
                self.notify(
                    title=f"Task Error: {task.name}",
                    message=f"Failure during task execution: {str(exc)}",
                    severity=NotificationSeverity.WARNING,
                    source_task_id=task.task_id,
                )
                if task.interval_seconds > 0:
                    task.next_run_at = current_time + task.interval_seconds
                else:
                    task.is_active = False

        # Cleanup completed non-recurring tasks
        inactive_ids = [tid for tid, t in self._tasks.items() if not t.is_active]
        for tid in inactive_ids:
            del self._tasks[tid]

        return results

    def notify(
        self,
        title: str,
        message: str,
        severity: NotificationSeverity = NotificationSeverity.INFO,
        source_task_id: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ProactiveNotification:
        """Dispatches a proactive notification."""
        notif = ProactiveNotification(
            title=title,
            message=message,
            severity=severity,
            source_task_id=source_task_id,
            metadata=metadata or {},
        )
        self._notifications.append(notif)
        return notif

    def get_notifications(self, unread_only: bool = False, count: int = 50) -> List[ProactiveNotification]:
        """Returns recent proactive notifications."""
        return list(self._notifications[-count:])

    def active_task_count(self) -> int:
        """Returns count of active tasks."""
        return sum(1 for t in self._tasks.values() if t.is_active)
