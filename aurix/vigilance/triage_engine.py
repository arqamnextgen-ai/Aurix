"""Diagnostic Triage Engine for Aurix Proactive Vigilance.

Consumes log alerts and metric anomalies, ranks them by diagnostic severity,
synthesizes actionable TriageReports, and auto-generates remediation ticket drafts.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.vigilance.log_watcher import LogEntry, LogLevel
from aurix.vigilance.anomaly_detector import DetectedAnomaly, AnomalyType


class TriageSeverity(str, Enum):
    """Diagnostic severity classification after triage analysis."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class DiagnosticFinding:
    """A single ranked diagnostic finding from log or metric evidence."""
    finding_id: str
    category: str  # "LOG_ALERT" or "METRIC_ANOMALY"
    severity: TriageSeverity
    source: str
    title: str
    evidence: str
    recommended_action: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "finding_id": self.finding_id,
            "category": self.category,
            "severity": self.severity.value,
            "source": self.source,
            "title": self.title,
            "evidence": self.evidence,
            "recommended_action": self.recommended_action,
        }


@dataclass
class TriageReport:
    """Consolidated diagnostic report with prioritized findings and remediation plan."""
    report_id: str
    generated_at: str
    findings: List[DiagnosticFinding]
    overall_severity: TriageSeverity
    summary: str
    recommended_tickets: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "generated_at": self.generated_at,
            "overall_severity": self.overall_severity.value,
            "total_findings": len(self.findings),
            "findings": [f.to_dict() for f in self.findings],
            "summary": self.summary,
            "recommended_tickets": self.recommended_tickets,
        }


class TriageEngine:
    """Diagnostic triage pipeline that ranks, correlates, and synthesizes remediation plans."""

    def __init__(self):
        self._reports: List[TriageReport] = []

    def triage_log_alerts(self, alerts: List[LogEntry]) -> List[DiagnosticFinding]:
        """Converts log alerts into ranked diagnostic findings."""
        findings: List[DiagnosticFinding] = []
        for alert in alerts:
            sev = self._map_log_to_triage_severity(alert.level)
            finding = DiagnosticFinding(
                finding_id=f"diag-{uuid.uuid4().hex[:8]}",
                category="LOG_ALERT",
                severity=sev,
                source=alert.source,
                title=f"Log Alert [{alert.level.value}]: {alert.message[:80]}",
                evidence=f"Pattern matched: {alert.matched_pattern_id or 'NONE'} | Full message: {alert.message}",
                recommended_action=self._recommend_log_action(alert),
            )
            findings.append(finding)
        return findings

    def triage_anomalies(self, anomalies: List[DetectedAnomaly]) -> List[DiagnosticFinding]:
        """Converts metric anomalies into ranked diagnostic findings."""
        findings: List[DiagnosticFinding] = []
        for anom in anomalies:
            sev = TriageSeverity.HIGH if anom.z_score >= 4.0 else TriageSeverity.MEDIUM
            if anom.anomaly_type == AnomalyType.SPIKE and anom.z_score >= 5.0:
                sev = TriageSeverity.CRITICAL

            finding = DiagnosticFinding(
                finding_id=f"diag-{uuid.uuid4().hex[:8]}",
                category="METRIC_ANOMALY",
                severity=sev,
                source=anom.source,
                title=f"Anomaly [{anom.anomaly_type.value}]: {anom.metric_name} (z={anom.z_score:.1f})",
                evidence=f"Current={anom.current_value}, Baseline Mean={anom.baseline_mean:.2f}, StdDev={anom.baseline_stddev:.2f}",
                recommended_action=self._recommend_anomaly_action(anom),
            )
            findings.append(finding)
        return findings

    def generate_report(
        self,
        log_alerts: Optional[List[LogEntry]] = None,
        anomalies: Optional[List[DetectedAnomaly]] = None,
    ) -> TriageReport:
        """Generates a full triage report with ranked findings and auto-synthesized remediation tickets."""
        all_findings: List[DiagnosticFinding] = []

        if log_alerts:
            all_findings.extend(self.triage_log_alerts(log_alerts))
        if anomalies:
            all_findings.extend(self.triage_anomalies(anomalies))

        # Sort findings by severity (CRITICAL > HIGH > MEDIUM > LOW)
        severity_order = {TriageSeverity.CRITICAL: 4, TriageSeverity.HIGH: 3, TriageSeverity.MEDIUM: 2, TriageSeverity.LOW: 1}
        all_findings.sort(key=lambda f: severity_order.get(f.severity, 0), reverse=True)

        # Determine overall severity
        overall = TriageSeverity.LOW
        if all_findings:
            overall = all_findings[0].severity

        # Auto-generate remediation ticket drafts for HIGH+ findings
        tickets: List[Dict[str, Any]] = []
        for f in all_findings:
            if severity_order.get(f.severity, 0) >= severity_order[TriageSeverity.HIGH]:
                tickets.append({
                    "title": f"[AUTO-TRIAGE] {f.title}",
                    "description": f"Diagnostic Evidence: {f.evidence}\nRecommended Action: {f.recommended_action}",
                    "priority": f.severity.value,
                    "source_finding_id": f.finding_id,
                    "labels": ["auto-triage", "vigilance", f.category.lower()],
                })

        # Compose summary
        crit_count = sum(1 for f in all_findings if f.severity == TriageSeverity.CRITICAL)
        high_count = sum(1 for f in all_findings if f.severity == TriageSeverity.HIGH)
        summary = (
            f"Triage complete: {len(all_findings)} findings detected "
            f"({crit_count} CRITICAL, {high_count} HIGH). "
            f"{len(tickets)} auto-remediation tickets recommended."
        )

        report = TriageReport(
            report_id=f"triage-{uuid.uuid4().hex[:8]}",
            generated_at=datetime.now(timezone.utc).isoformat(),
            findings=all_findings,
            overall_severity=overall,
            summary=summary,
            recommended_tickets=tickets,
        )
        self._reports.append(report)
        return report

    def get_reports(self) -> List[TriageReport]:
        """Returns all generated triage reports."""
        return list(self._reports)

    @staticmethod
    def _map_log_to_triage_severity(level: LogLevel) -> TriageSeverity:
        return {
            LogLevel.DEBUG: TriageSeverity.LOW,
            LogLevel.INFO: TriageSeverity.LOW,
            LogLevel.WARNING: TriageSeverity.MEDIUM,
            LogLevel.ERROR: TriageSeverity.HIGH,
            LogLevel.CRITICAL: TriageSeverity.CRITICAL,
        }.get(level, TriageSeverity.LOW)

    @staticmethod
    def _recommend_log_action(alert: LogEntry) -> str:
        if alert.level == LogLevel.CRITICAL:
            return "IMMEDIATE: Deploy remediation agent swarm. Escalate to on-call engineer."
        elif alert.level == LogLevel.ERROR:
            return "Investigate root cause. Check dependent services and recent deployments."
        elif alert.level == LogLevel.WARNING:
            return "Monitor for recurrence. Consider increasing resource limits if capacity-related."
        return "Log for record. No immediate action required."

    @staticmethod
    def _recommend_anomaly_action(anomaly: DetectedAnomaly) -> str:
        if anomaly.anomaly_type == AnomalyType.SPIKE:
            return "Investigate sudden load increase. Check for DDoS, runaway processes, or traffic surge."
        elif anomaly.anomaly_type == AnomalyType.THRESHOLD_BREACH:
            return "Resource capacity may be insufficient. Scale horizontally or investigate resource leak."
        elif anomaly.anomaly_type == AnomalyType.TREND_SHIFT:
            return "Baseline behavior has changed. Verify recent deployments or configuration changes."
        return "Continue monitoring. Flatline may indicate stalled process or missing data."
