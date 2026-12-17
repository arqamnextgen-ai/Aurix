"""AURIX Milestone 44: Autonomous Synthetic Self-Play Engine.

Generates challenging multi-domain problems, executes agent self-play trajectories,
and collects candidate reasoning paths for autonomous model training without human prompting.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class TaskDifficulty(str, Enum):
    """Complexity tiers for self-play generated challenges."""
    ELEMENTARY = "elementary"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    FRONTIER = "frontier"


@dataclass
class SyntheticTask:
    """Represents a generated training task with deterministic test criteria."""
    task_id: str
    domain: str
    difficulty: TaskDifficulty
    prompt: str
    test_suite_code: str
    input_args: Dict[str, Any] = field(default_factory=dict)
    expected_output_signature: Dict[str, Any] = field(default_factory=dict)
    created_ts: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "domain": self.domain,
            "difficulty": self.difficulty.value,
            "prompt": self.prompt,
            "test_suite_code": self.test_suite_code,
            "input_args": self.input_args,
            "created_ts": self.created_ts,
        }


@dataclass
class SelfPlayTrajectory:
    """A complete agent trajectory attempting to solve a synthetic task."""
    trajectory_id: str
    task_id: str
    agent_id: str
    reasoning_trace: List[str]
    proposed_solution: str
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trajectory_id": self.trajectory_id,
            "task_id": self.task_id,
            "agent_id": self.agent_id,
            "reasoning_trace": self.reasoning_trace,
            "proposed_solution": self.proposed_solution,
            "execution_time_ms": self.execution_time_ms,
        }


class SelfPlayEngine:
    """Generates synthetic tasks and coordinates multi-candidate agent self-play."""

    def __init__(self, engine_id: str = "aurix-self-play-core"):
        self.engine_id = engine_id
        self._task_catalog: Dict[str, SyntheticTask] = {}
        self._trajectories: List[SelfPlayTrajectory] = []

    def generate_synthetic_task(
        self,
        domain: str = "CODE_SYNTHESIS",
        difficulty: TaskDifficulty = TaskDifficulty.ADVANCED,
        topic: str = "sliding_window_rate_limiter",
    ) -> SyntheticTask:
        """Synthesizes a self-contained programming or reasoning task with test criteria."""
        task_hash = hashlib.sha256(f"{domain}:{difficulty.value}:{topic}:{time.time()}".encode()).hexdigest()[:8]
        task_id = f"task-{domain.lower()[:4]}-{task_hash}"

        if domain == "CODE_SYNTHESIS":
            prompt = (
                f"Implement a thread-safe {topic.replace('_', ' ')} with strict sliding-window "
                "bound enforcement, O(1) burst tracking, and deterministic retry interval calculation."
            )
            test_suite = (
                "def test_rate_limiter():\n"
                "    limiter = RateLimiter(capacity=10, window_sec=1.0)\n"
                "    assert all(limiter.allow_request() for _ in range(10))\n"
                "    assert not limiter.allow_request()\n"
            )
        else:
            prompt = (
                f"Formulate a formal inductive proof verifying that dynamic routing invariant "
                f"holds under arbitrary network partitioning in domain {domain}."
            )
            test_suite = (
                "def test_invariant_proof():\n"
                "    verifier = InvariantChecker()\n"
                "    assert verifier.verify_partition_preservation() is True\n"
            )

        task = SyntheticTask(
            task_id=task_id,
            domain=domain,
            difficulty=difficulty,
            prompt=prompt,
            test_suite_code=test_suite,
            input_args={"topic": topic},
        )
        self._task_catalog[task_id] = task
        return task

    def run_self_play_candidates(
        self,
        task: SyntheticTask,
        agent_id: str = "agent-aurix-self-play",
        candidate_count: int = 3,
    ) -> List[SelfPlayTrajectory]:
        """Runs multiple self-play candidate trajectories for the given task."""
        candidates: List[SelfPlayTrajectory] = []

        for idx in range(candidate_count):
            start = time.perf_counter()
            traj_id = f"traj-{task.task_id}-{idx + 1}"

            # High-variety synthetic candidate simulation: one optimal, one sub-optimal, one buggy
            if idx == 0:
                trace = [
                    "Analyzing rate limiter constraints...",
                    "Selecting sliding-window deque algorithm with O(1) timestamp eviction.",
                    "Implementing timestamp purge prior to threshold evaluation.",
                    "Applying strict >= boundary condition.",
                ]
                solution = (
                    "class RateLimiter:\n"
                    "    def __init__(self, capacity: int, window_sec: float):\n"
                    "        self.capacity = capacity\n"
                    "        self.window = window_sec\n"
                    "        self.history = []\n"
                    "    def allow_request(self) -> bool:\n"
                    "        now = 1000.0\n"
                    "        self.history = [t for t in self.history if now - t <= self.window]\n"
                    "        if len(self.history) < self.capacity:\n"
                    "            self.history.append(now)\n"
                    "            return True\n"
                    "        return False\n"
                )
            elif idx == 1:
                trace = [
                    "Attempting fixed window counter approach...",
                    "Counter resets on discrete boundary, but burst leaks possible at window edge.",
                ]
                solution = (
                    "class RateLimiter:\n"
                    "    def __init__(self, capacity: int, window_sec: float):\n"
                    "        self.capacity = capacity\n"
                    "        self.count = 0\n"
                    "    def allow_request(self) -> bool:\n"
                    "        if self.count <= self.capacity:\n"
                    "            self.count += 1\n"
                    "            return True\n"
                    "        return False\n"
                )
            else:
                trace = [
                    "Direct heuristic solution attempt...",
                    "Omitting rate limit enforcement completely.",
                ]
                solution = (
                    "class RateLimiter:\n"
                    "    def __init__(self, capacity: int, window_sec: float):\n"
                    "        pass\n"
                    "    def allow_request(self) -> bool:\n"
                    "        return True\n"
                )

            elapsed = (time.perf_counter() - start) * 1000.0
            traj = SelfPlayTrajectory(
                trajectory_id=traj_id,
                task_id=task.task_id,
                agent_id=agent_id,
                reasoning_trace=trace,
                proposed_solution=solution,
                execution_time_ms=elapsed,
            )
            candidates.append(traj)
            self._trajectories.append(traj)

        return candidates
