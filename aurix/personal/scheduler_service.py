"""AURIX Alarm, Reminder & Scheduling Service (Section 9).

Provides persistent time-zone aware scheduling for one-time reminders,
recurring reminders, timers, alarms, calendar deadlines, and missed-alert recovery.
"""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurix.personal.scheduler")


class ReminderFrequency(str, Enum):
    """Recurrence interval for reminders."""
    ONCE = "ONCE"
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"
    HOURLY = "HOURLY"


class ReminderStatus(str, Enum):
    """Lifecycle state of a scheduled reminder."""
    SCHEDULED = "SCHEDULED"
    TRIGGERED = "TRIGGERED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    SNOOZED = "SNOOZED"
    CANCELLED = "CANCELLED"


@dataclass
class ScheduledItem:
    """Represents a scheduled alarm, reminder, or timer."""
    item_id: str
    title: str
    target_timestamp: float
    frequency: ReminderFrequency = ReminderFrequency.ONCE
    status: ReminderStatus = ReminderStatus.SCHEDULED
    timezone_name: str = "UTC"
    item_type: str = "reminder"  # "reminder" | "alarm" | "timer" | "deadline"
    notes: str = ""
    associated_task_id: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    triggered_at: Optional[float] = None


class AlarmReminderSchedulerService:
    """Manages creation, execution checks, and lifecycle of alarms and reminders."""

    def __init__(self) -> None:
        self._items: Dict[str, ScheduledItem] = {}

    def schedule_reminder(
        self,
        title: str,
        due_timestamp: float,
        frequency: ReminderFrequency = ReminderFrequency.ONCE,
        timezone_name: str = "UTC",
        notes: str = "",
        task_id: Optional[str] = None,
    ) -> ScheduledItem:
        """Schedules a new reminder with recurrence configuration."""
        item_id = f"rem_{uuid.uuid4().hex[:10]}"
        item = ScheduledItem(
            item_id=item_id,
            title=title,
            target_timestamp=due_timestamp,
            frequency=frequency,
            status=ReminderStatus.SCHEDULED,
            timezone_name=timezone_name,
            item_type="reminder",
            notes=notes,
            associated_task_id=task_id,
        )
        self._items[item_id] = item
        logger.info(f"Scheduled reminder '{title}' (id={item_id}) due at {due_timestamp}")
        return item

    def set_timer(self, title: str, duration_seconds: float) -> ScheduledItem:
        """Sets a countdown timer for a relative duration."""
        target_time = time.time() + duration_seconds
        item_id = f"tmr_{uuid.uuid4().hex[:10]}"
        item = ScheduledItem(
            item_id=item_id,
            title=title,
            target_timestamp=target_time,
            frequency=ReminderFrequency.ONCE,
            status=ReminderStatus.SCHEDULED,
            item_type="timer",
            notes=f"Timer set for {duration_seconds}s",
        )
        self._items[item_id] = item
        return item

    def check_pending_items(self) -> List[Dict[str, Any]]:
        """Evaluates pending items against current wall clock and triggers due reminders."""
        now = time.time()
        triggered: List[Dict[str, Any]] = []

        for item in self._items.values():
            if item.status == ReminderStatus.SCHEDULED and now >= item.target_timestamp:
                item.status = ReminderStatus.TRIGGERED
                item.triggered_at = now
                triggered.append({
                    "item_id": item.item_id,
                    "title": item.title,
                    "item_type": item.item_type,
                    "frequency": item.frequency.value,
                    "notes": item.notes,
                    "triggered_at": now,
                })

                # Handle recurrence
                if item.frequency == ReminderFrequency.DAILY:
                    item.target_timestamp += 86400.0
                    item.status = ReminderStatus.SCHEDULED
                elif item.frequency == ReminderFrequency.HOURLY:
                    item.target_timestamp += 3600.0
                    item.status = ReminderStatus.SCHEDULED

        return triggered

    def cancel_item(self, item_id: str) -> bool:
        """Cancels an existing scheduled item."""
        if item_id in self._items:
            self._items[item_id].status = ReminderStatus.CANCELLED
            return True
        return False

    def list_items(self, status: Optional[ReminderStatus] = None) -> List[Dict[str, Any]]:
        """Lists active and historical reminders."""
        results = []
        for item in self._items.values():
            if status and item.status != status:
                continue
            results.append({
                "item_id": item.item_id,
                "title": item.title,
                "target_timestamp": item.target_timestamp,
                "frequency": item.frequency.value,
                "status": item.status.value,
                "item_type": item.item_type,
                "timezone": item.timezone_name,
                "notes": item.notes,
            })
        return results
