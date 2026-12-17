"""Universal Tool Gateway adapter for Proactive Problem Discovery & Vigilance.

Provides governed access to log stream watching, metric anomaly detection,
and diagnostic triage report generation via the UniversalToolGateway.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.vigilance.log_watcher import LogWatcher, LogPattern, LogLevel
from aurix.vigilance.anomaly_detector import AnomalyDetector, MetricSample
from aurix.vigilance.triage_engine import TriageEngine


class VigilanceTool(BaseTool):
    """Tool adapter for proactive log monitoring, anomaly detection, and diagnostic triage."""

    name = "vigilance"
    description = "Monitors log streams, detects metric anomalies, and generates diagnostic triage reports with auto-remediation tickets."
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        log_watcher: Optional[LogWatcher] = None,
        anomaly_detector: Optional[AnomalyDetector] = None,
        triage_engine: Optional[TriageEngine] = None,
    ):
        self.log_watcher = log_watcher or LogWatcher()
        self.anomaly_detector = anomaly_detector or AnomalyDetector()
        self.triage_engine = triage_engine or TriageEngine()

    def execute(
        self,
        action: str,
        source: Optional[str] = None,
        lines: Optional[List[str]] = None,
        pattern_id: Optional[str] = None,
        pattern_name: Optional[str] = None,
        pattern_regex: Optional[str] = None,
        pattern_severity: Optional[str] = None,
        metric_name: Optional[str] = None,
        metric_value: Optional[float] = None,
        min_level: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes vigilance operations."""
        act = action.upper()

        try:
            if act == "REGISTER_PATTERN":
                if not pattern_id or not pattern_name or not pattern_regex or not pattern_severity:
                    return ToolResult(
                        success=False, output=None,
                        error="REGISTER_PATTERN requires 'pattern_id', 'pattern_name', 'pattern_regex', 'pattern_severity'.",
                    )
                pat = LogPattern(
                    pattern_id=pattern_id,
                    name=pattern_name,
                    regex=pattern_regex,
                    severity=LogLevel[pattern_severity.upper()],
                    auto_escalate=kwargs.get("auto_escalate", False),
                )
                self.log_watcher.register_pattern(pat)
                return ToolResult(success=True, output=pat.to_dict())

            elif act == "INGEST_LOGS":
                if not source or not lines:
                    return ToolResult(
                        success=False, output=None,
                        error="INGEST_LOGS requires 'source' and 'lines'.",
                    )
                entries = self.log_watcher.ingest_batch(source, lines)
                return ToolResult(
                    success=True,
                    output={
                        "ingested_count": len(entries),
                        "entries": [e.to_dict() for e in entries],
                    },
                )

            elif act == "GET_ALERTS":
                lvl = LogLevel[min_level.upper()] if min_level else LogLevel.WARNING
                alerts = self.log_watcher.get_alerts(min_level=lvl)
                return ToolResult(
                    success=True,
                    output={
                        "alert_count": len(alerts),
                        "alerts": [a.to_dict() for a in alerts],
                    },
                )

            elif act == "LOG_SUMMARY":
                summary = self.log_watcher.get_summary()
                return ToolResult(success=True, output=summary)

            elif act == "INGEST_METRIC":
                if not metric_name or metric_value is None or not source:
                    return ToolResult(
                        success=False, output=None,
                        error="INGEST_METRIC requires 'metric_name', 'metric_value', and 'source'.",
                    )
                sample = MetricSample(metric_name=metric_name, value=metric_value, source=source)
                anomaly = self.anomaly_detector.ingest_sample(sample)
                if anomaly:
                    return ToolResult(
                        success=True,
                        output={"anomaly_detected": True, "anomaly": anomaly.to_dict()},
                    )
                return ToolResult(
                    success=True,
                    output={"anomaly_detected": False, "metric_name": metric_name, "value": metric_value},
                )

            elif act == "GET_ANOMALIES":
                anomalies = self.anomaly_detector.get_anomalies()
                return ToolResult(
                    success=True,
                    output={
                        "anomaly_count": len(anomalies),
                        "anomalies": [a.to_dict() for a in anomalies],
                    },
                )

            elif act == "GENERATE_TRIAGE_REPORT":
                alerts = self.log_watcher.get_alerts(min_level=LogLevel.WARNING)
                anomalies = self.anomaly_detector.get_anomalies()
                report = self.triage_engine.generate_report(
                    log_alerts=alerts,
                    anomalies=anomalies,
                )
                return ToolResult(success=True, output=report.to_dict())

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported vigilance action '{action}'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"Vigilance execution failed: {str(e)}")
