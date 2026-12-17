"""Task Planner - Dynamically decomposes human goals into Directed Acyclic Graphs."""

import re
from typing import Optional, List
from aurix.core.task_dag import TaskDAG, TaskNode, TaskStatus


class GoalPlanner:
    """Decomposes goals into structured, dependency-linked Task DAGs."""

    @staticmethod
    def plan_remediation_goal(goal: str, target_dir: str = ".") -> TaskDAG:
        """Constructs a dependency-linked Task DAG for autonomous bug remediation."""
        dag = TaskDAG(goal=goal)

        # Task 1: Repository Analysis
        t1 = TaskNode(
            task_id="task-1-repo-analysis",
            title="Analyze Repository Architecture",
            description=f"Inspect codebase in '{target_dir}', identify language, frameworks, and tests.",
            assigned_role="ResearchAgent",
            dependencies=set(),
        )
        dag.add_task(t1)

        # Task 2: Baseline Test Execution
        t2 = TaskNode(
            task_id="task-2-baseline-tests",
            title="Execute Baseline Test Suite",
            description="Run existing test suite to establish passing baseline and discover current failures.",
            assigned_role="CodeAgent",
            dependencies={"task-1-repo-analysis"},
        )
        dag.add_task(t2)

        # Task 3: Defect Detection & Investigation
        t3 = TaskNode(
            task_id="task-3-defect-detection",
            title="Detect Defects and Edge Cases",
            description="Analyze source code, suspicious logic, and edge cases to formulate bug hypothesis.",
            assigned_role="BugHunterAgent",
            dependencies={"task-2-baseline-tests"},
        )
        dag.add_task(t3)

        # Task 4: Empirical Bug Reproduction
        t4 = TaskNode(
            task_id="task-4-bug-reproduction",
            title="Empirically Reproduce Bug",
            description="Execute reproduction test in sandbox. Confirm bug status (CONFIRMED_BUG vs UNCONFIRMED).",
            assigned_role="BugHunterAgent",
            dependencies={"task-3-defect-detection"},
        )
        dag.add_task(t4)

        # Task 5: Synthesize Regression Test
        t5 = TaskNode(
            task_id="task-5-regression-test-gen",
            title="Synthesize Minimal Regression Test",
            description="Create a standalone regression test that fails before the fix and passes after.",
            assigned_role="CodeAgent",
            dependencies={"task-4-bug-reproduction"},
        )
        dag.add_task(t5)

        # Task 6: Synthesize Surgical Fix
        t6 = TaskNode(
            task_id="task-6-fix-generation",
            title="Generate Surgical Fix",
            description="Implement the minimal necessary code modification to resolve the root cause.",
            assigned_role="CodeAgent",
            dependencies={"task-5-regression-test-gen"},
        )
        dag.add_task(t6)

        # Task 7: Verification & Regression Test Run
        t7 = TaskNode(
            task_id="task-7-verification",
            title="Empirical Verification",
            description="Execute regression test and full test suite to verify fix efficacy and no regressions.",
            assigned_role="CodeAgent",
            dependencies={"task-6-fix-generation"},
        )
        dag.add_task(t7)

        # Task 8: Git Branch & Commit Preparation
        t8 = TaskNode(
            task_id="task-8-git-branch",
            title="Prepare Git Branch & Diff",
            description="Create dedicated Aurix branch, review unified diff, and prepare commit-ready changes.",
            assigned_role="CodeAgent",
            dependencies={"task-7-verification"},
        )
        dag.add_task(t8)

        # Task 9: PR-Ready Summary & Human Review
        t9 = TaskNode(
            task_id="task-9-pr-summary",
            title="Generate PR-Ready Report for Human Review",
            description="Compile root cause analysis, diff, test proof, and risk assessment for human approval.",
            assigned_role="ResearchAgent",
            dependencies={"task-8-git-branch"},
        )
        dag.add_task(t9)

        return dag

    @classmethod
    def decompose(cls, goal: str, target_dir: str = ".") -> TaskDAG:
        """Dispatches goal to the appropriate specialized DAG generator."""
        goal_lower = goal.lower()
        if any(w in goal_lower for w in ("bug", "fix", "defect", "error", "remediate", "diagnose")):
            return cls.plan_remediation_goal(goal, target_dir=target_dir)

        # Generic single-agent fallback DAG
        dag = TaskDAG(goal=goal)
        dag.add_task(
            TaskNode(
                task_id="task-1-generic-goal",
                title="Execute Goal",
                description=goal,
                assigned_role="CodeAgent",
            )
        )
        return dag
