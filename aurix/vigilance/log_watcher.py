"""Continuous Log Stream Watcher for Aurix Proactive Vigilance.

Parses structured and unstructured log streams, matches against configurable
pattern rules (regex + severity), and emits classified LogEntry alerts for
downstream anomaly detection and triage pipelines.
"""

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class LogLevel(str, Enum):
    """Standard log severity levels."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class LogEntry:
    """A single parsed log event from an ingested stream."""
    entry_id: str
    source: str
    level: LogLevel
    message: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    matched_pattern_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entry_id": self.entry_id,
            "source": self.source,
            "level": self.level.value,
            "message": self.message,
            "timestamp": self.timestamp,
            "matched_pattern_id": self.matched_pattern_id,
            "metadata": self.metadata,
        }


@dataclass
class LogPattern:
    """Configurable regex-based pattern rule for log stream classification."""
    pattern_id: str
    name: str
    regex: str
    severity: LogLevel
    description: str = ""
    auto_escalate: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_id": self.pattern_id,
            "name": self.name,
            "regex": self.regex,
            "severity": self.severity.value,
            "description": self.description,
            "auto_escalate": self.auto_escalate,
        }


class LogWatcher:
    """Watches log streams, classifies entries via pattern matching, and buffers alerts."""

    def __init__(self):
        self._patterns: Dict[str, LogPattern] = {}
        self._entries: List[LogEntry] = []
        self._alert_buffer: List[LogEntry] = []

    def register_pattern(self, pattern: LogPattern) -> None:
        """Registers a log classification pattern rule."""
        self._patterns[pattern.pattern_id] = pattern

    def get_patterns(self) -> List[LogPattern]:
        """Returns all registered patterns."""
        return list(self._patterns.values())

    def ingest_line(self, source: str, line: str) -> Optional[LogEntry]:
        """Parses a single log line against all registered patterns.

        Returns a LogEntry if the line matches any pattern, or a generic
        INFO entry if no patterns match.
        """
        matched_pattern: Optional[LogPattern] = None
        matched_severity = LogLevel.INFO

        for pat in self._patterns.values():
            if re.search(pat.regex, line, re.IGNORECASE):
                # Use the highest severity match
                if matched_pattern is None or self._severity_rank(pat.severity) > self._severity_rank(matched_severity):
                    matched_pattern = pat
                    matched_severity = pat.severity

        entry = LogEntry(
            entry_id=f"log-{uuid.uuid4().hex[:8]}",
            source=source,
            level=matched_severity,
            message=line.strip(),
            matched_pattern_id=matched_pattern.pattern_id if matched_pattern else None,
        )
        self._entries.append(entry)

        # Buffer alerts for WARNING+ severity
        if self._severity_rank(entry.level) >= self._severity_rank(LogLevel.WARNING):
            self._alert_buffer.append(entry)

        return entry

    def ingest_batch(self, source: str, lines: List[str]) -> List[LogEntry]:
        """Ingests multiple log lines and returns all parsed entries."""
        return [self.ingest_line(source, line) for line in lines if line.strip()]

    def get_alerts(self, min_level: LogLevel = LogLevel.WARNING) -> List[LogEntry]:
        """Returns buffered alert entries at or above the given severity."""
        min_rank = self._severity_rank(min_level)
        return [e for e in self._alert_buffer if self._severity_rank(e.level) >= min_rank]

    def get_entries(self, source: Optional[str] = None, level: Optional[LogLevel] = None) -> List[LogEntry]:
        """Filters stored log entries by source and/or level."""
        results = self._entries
        if source:
            results = [e for e in results if e.source == source]
        if level:
            results = [e for e in results if e.level == level]
        return results

    def get_summary(self) -> Dict[str, Any]:
        """Returns statistics on ingested entries and alert counts."""
        level_counts = {lv.value: 0 for lv in LogLevel}
        for e in self._entries:
            level_counts[e.level.value] += 1

        return {
            "total_entries": len(self._entries),
            "total_alerts": len(self._alert_buffer),
            "level_distribution": level_counts,
            "registered_patterns": len(self._patterns),
        }

    @staticmethod
    def _severity_rank(level: LogLevel) -> int:
        """Returns numeric severity ranking for comparison."""
        return {
            LogLevel.DEBUG: 0,
            LogLevel.INFO: 1,
            LogLevel.WARNING: 2,
            LogLevel.ERROR: 3,
            LogLevel.CRITICAL: 4,
        }.get(level, 0)
