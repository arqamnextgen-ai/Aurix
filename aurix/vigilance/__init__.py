"""Aurix Proactive Problem Discovery & Vigilance Package.

Provides continuous log stream watching, statistical anomaly detection,
diagnostic triage pipelines, and automated remediation ticket synthesis.
"""

from aurix.vigilance.log_watcher import (
    LogLevel,
    LogEntry,
    LogPattern,
    LogWatcher,
)
from aurix.vigilance.anomaly_detector import (
    MetricSample,
    AnomalyType,
    DetectedAnomaly,
    AnomalyDetector,
)
from aurix.vigilance.triage_engine import (
    TriageSeverity,
    DiagnosticFinding,
    TriageReport,
    TriageEngine,
)

__all__ = [
    "LogLevel",
    "LogEntry",
    "LogPattern",
    "LogWatcher",
    "MetricSample",
    "AnomalyType",
    "DetectedAnomaly",
    "AnomalyDetector",
    "TriageSeverity",
    "DiagnosticFinding",
    "TriageReport",
    "TriageEngine",
]
