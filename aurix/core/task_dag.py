"""Task DAG - Directed Acyclic Graph Task Planner and State Tracker."""

import uuid
from enum import Enum
from typing import Dict, List, Set, Optional, Any
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    READY = "READY"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


class TaskNode(BaseModel):
    """A discrete unit of work within a Goal DAG."""
    task_id: str = Field(default_factory=lambda: f"task-{uuid.uuid4().hex[:8]}")
    title: str
    description: str
    assigned_role: str = "CodeAgent"
    dependencies: Set[str] = Field(default_factory=set)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None


class TaskDAG:
    """Directed Acyclic Graph of tasks for goal execution."""

    def __init__(self, goal: str) -> None:
        self.goal = goal
        self.tasks: Dict[str, TaskNode] = {}

    def add_task(self, task: TaskNode) -> None:
        """Adds a task node to the graph."""
        self.tasks[task.task_id] = task

    def get_ready_tasks(self) -> List[TaskNode]:
        """Returns all tasks whose dependencies are fully COMPLETED and are currently PENDING."""
        ready = []
        for task in self.tasks.values():
            if task.status == TaskStatus.PENDING:
                all_deps_satisfied = all(
                    self.tasks[dep].status == TaskStatus.COMPLETED
                    for dep in task.dependencies
                    if dep in self.tasks
                )
                if all_deps_satisfied:
                    ready.append(task)
        return ready

    def mark_completed(self, task_id: str, result: Any) -> None:
        """Marks task as completed."""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.COMPLETED
            self.tasks[task_id].result = result

    def mark_failed(self, task_id: str, error: str) -> None:
        """Marks task as failed."""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.FAILED
            self.tasks[task_id].error = error

    def is_finished(self) -> bool:
        """Returns True if all tasks are in a terminal state (COMPLETED, FAILED, or SKIPPED)."""
        terminal = {TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.SKIPPED}
        return all(t.status in terminal for t in self.tasks.values())
