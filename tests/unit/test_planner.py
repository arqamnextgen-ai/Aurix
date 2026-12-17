"""Unit tests for Aurix Goal and Task DAG Planner."""

from aurix.core.planner import GoalPlanner
from aurix.core.task_dag import TaskStatus


def test_goal_planner_remediation_dag():
    goal = "Find and fix the off-by-one bug in the rate limiter."
    dag = GoalPlanner.decompose(goal=goal)

    assert len(dag.tasks) == 9
    assert "task-1-repo-analysis" in dag.tasks
    assert "task-4-bug-reproduction" in dag.tasks
    assert "task-7-verification" in dag.tasks
    assert "task-9-pr-summary" in dag.tasks

    # Verify task 1 is initially ready (no dependencies)
    ready = dag.get_ready_tasks()
    assert len(ready) == 1
    assert ready[0].task_id == "task-1-repo-analysis"

    # Mark task 1 complete -> task 2 becomes ready
    dag.mark_completed("task-1-repo-analysis", {"done": True})
    ready2 = dag.get_ready_tasks()
    assert len(ready2) == 1
    assert ready2[0].task_id == "task-2-baseline-tests"
