"""Unit tests for aurix.core.scheduler."""

from aurix.core.scheduler import (
    BackgroundScheduler,
    TaskPriority,
    NotificationSeverity,
)


def test_scheduler_task_execution_and_priority():
    scheduler = BackgroundScheduler()
    executed_order = []

    def job_low():
        executed_order.append("LOW")

    def job_urgent():
        executed_order.append("URGENT")

    # Schedule LOW priority first, then URGENT
    scheduler.schedule(task_id="t_low", name="Low Priority Task", action=job_low, priority=TaskPriority.LOW)
    scheduler.schedule(task_id="t_urgent", name="Urgent Task", action=job_urgent, priority=TaskPriority.URGENT)

    # Tick scheduler
    results = scheduler.tick()
    assert len(results) == 2
    # URGENT must have executed before LOW
    assert executed_order == ["URGENT", "LOW"]


def test_scheduler_proactive_notifications():
    scheduler = BackgroundScheduler()

    def successful_job():
        return "Everything OK"

    scheduler.schedule(task_id="t_success", name="Monitor Service", action=successful_job)
    scheduler.tick()

    notifications = scheduler.get_notifications()
    assert len(notifications) >= 1
    latest = notifications[-1]
    assert latest.severity == NotificationSeverity.INFO
    assert "Monitor Service" in latest.title
    assert latest.source_task_id == "t_success"


def test_scheduler_error_handling_notification():
    scheduler = BackgroundScheduler()

    def failing_job():
        raise RuntimeError("Network timeout to cloud endpoint")

    scheduler.schedule(task_id="t_fail", name="Failing Job", action=failing_job)
    results = scheduler.tick()

    assert results[0]["success"] is False
    assert "Network timeout" in results[0]["error"]

    notifications = scheduler.get_notifications()
    warning_notifs = [n for n in notifications if n.severity == NotificationSeverity.WARNING]
    assert len(warning_notifs) == 1
    assert "Task Error: Failing Job" in warning_notifs[0].title


def test_scheduler_task_cancellation():
    scheduler = BackgroundScheduler()
    scheduler.schedule(task_id="t_cancel", name="Cancelable", action=lambda: None, interval_seconds=10.0)
    assert scheduler.active_task_count() == 1

    cancelled = scheduler.cancel("t_cancel")
    assert cancelled is True
    assert scheduler.active_task_count() == 0
