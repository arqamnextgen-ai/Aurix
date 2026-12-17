"""Unit tests for Aurix Proactive Problem Discovery & Vigilance (Milestone 9).

Validates LogWatcher, AnomalyDetector, TriageEngine, and VigilanceTool.
"""

import pytest
from aurix.vigilance.log_watcher import LogWatcher, LogPattern, LogLevel, LogEntry
from aurix.vigilance.anomaly_detector import AnomalyDetector, MetricSample, AnomalyType, DetectedAnomaly
from aurix.vigilance.triage_engine import TriageEngine, TriageSeverity, DiagnosticFinding, TriageReport
from aurix.tools.vigilance_tool import VigilanceTool
from aurix.tools.base import ToolRequest


class TestLogWatcher:
    """Tests for continuous log stream monitoring and pattern matching."""

    def test_pattern_registration_and_matching(self):
        watcher = LogWatcher()
        watcher.register_pattern(
            LogPattern(
                pattern_id="pat-oom",
                name="Out of Memory",
                regex=r"OutOfMemoryError|oom-killer",
                severity=LogLevel.CRITICAL,
            )
        )
        watcher.register_pattern(
            LogPattern(
                pattern_id="pat-conn-refused",
                name="Connection Refused",
                regex=r"Connection refused|ECONNREFUSED",
                severity=LogLevel.ERROR,
            )
        )

        entry1 = watcher.ingest_line("svc-auth", "Error: Connection refused on port 5432")
        assert entry1.level == LogLevel.ERROR
        assert entry1.matched_pattern_id == "pat-conn-refused"

        entry2 = watcher.ingest_line("svc-worker", "System critical: OutOfMemoryError in worker thread")
        assert entry2.level == LogLevel.CRITICAL
        assert entry2.matched_pattern_id == "pat-oom"

        # Non-matching line falls back to INFO
        entry3 = watcher.ingest_line("svc-auth", "User logged in successfully")
        assert entry3.level == LogLevel.INFO
        assert entry3.matched_pattern_id is None

    def test_batch_ingest_and_alerts_buffering(self):
        watcher = LogWatcher()
        watcher.register_pattern(
            LogPattern(
                pattern_id="pat-warn",
                name="Timeout Warning",
                regex=r"timeout|slow response",
                severity=LogLevel.WARNING,
            )
        )
        watcher.register_pattern(
            LogPattern(
                pattern_id="pat-err",
                name="Fatal Error",
                regex=r"FATAL|exception",
                severity=LogLevel.ERROR,
            )
        )

        lines = [
            "Normal request completed in 20ms",
            "Slow response detected: timeout after 5000ms",
            "FATAL exception in database connector",
            "Another standard info event",
        ]
        entries = watcher.ingest_batch("svc-api", lines)
        assert len(entries) == 4

        # Alert buffer should only contain WARNING and ERROR entries
        alerts = watcher.get_alerts()
        assert len(alerts) == 2
        assert {a.level for a in alerts} == {LogLevel.WARNING, LogLevel.ERROR}

        summary = watcher.get_summary()
        assert summary["total_entries"] == 4
        assert summary["total_alerts"] == 2


class TestAnomalyDetector:
    """Tests for statistical metric anomaly and spike detection."""

    def test_spike_detection(self):
        detector = AnomalyDetector(z_threshold=2.0, window_size=10)

        # Baseline observations with low variance: around 10.0
        for _ in range(8):
            anom = detector.ingest_sample(MetricSample(metric_name="cpu_load", value=10.0, source="host-01"))
            assert anom is None

        # Slight variation still in normal band
        detector.ingest_sample(MetricSample(metric_name="cpu_load", value=11.0, source="host-01"))
        detector.ingest_sample(MetricSample(metric_name="cpu_load", value=9.5, source="host-01"))

        # Sudden spike to 95.0
        spike_anomaly = detector.ingest_sample(MetricSample(metric_name="cpu_load", value=95.0, source="host-01"))
        assert spike_anomaly is not None
        assert spike_anomaly.anomaly_type == AnomalyType.SPIKE
        assert spike_anomaly.z_score > 2.0
        assert spike_anomaly.metric_name == "cpu_load"

    def test_trend_shift_from_flatline(self):
        detector = AnomalyDetector(z_threshold=2.5, window_size=15)

        # 12 identical samples establish a flatline baseline
        for _ in range(12):
            detector.ingest_sample(MetricSample(metric_name="memory_mb", value=500.0, source="pod-worker"))

        # Sudden deviation from flatline
        trend_shift = detector.ingest_sample(MetricSample(metric_name="memory_mb", value=850.0, source="pod-worker"))
        assert trend_shift is not None
        assert trend_shift.anomaly_type == AnomalyType.TREND_SHIFT


class TestTriageEngine:
    """Tests for diagnostic triage analysis and auto-remediation ticket synthesis."""

    def test_triage_generation_and_ticket_synthesis(self):
        engine = TriageEngine()

        log_alerts = [
            LogEntry(
                entry_id="log-1",
                source="auth-svc",
                level=LogLevel.CRITICAL,
                message="Fatal: Kerberos token negotiation failed. OutOfMemory in TLS buffer.",
            ),
            LogEntry(
                entry_id="log-2",
                source="db-pool",
                level=LogLevel.WARNING,
                message="Connection acquisition took 4200ms",
            ),
        ]

        metric_anomalies = [
            DetectedAnomaly(
                anomaly_id="anom-1",
                anomaly_type=AnomalyType.SPIKE,
                metric_name="http_5xx_rate",
                source="api-gateway",
                current_value=45.2,
                baseline_mean=0.5,
                baseline_stddev=0.1,
                z_score=5.5,
                description="Massive spike in HTTP 5xx rate",
            )
        ]

        report = engine.generate_report(log_alerts=log_alerts, anomalies=metric_anomalies)

        assert report.overall_severity == TriageSeverity.CRITICAL
        assert len(report.findings) == 3

        # Highest severity items should have generated auto-remediation tickets
        assert len(report.recommended_tickets) >= 2
        priorities = {t["priority"] for t in report.recommended_tickets}
        assert "CRITICAL" in priorities


class TestVigilanceTool:
    """Tests for VigilanceTool execution boundary."""

    def test_vigilance_tool_workflow(self):
        tool = VigilanceTool()

        # 1. Register pattern
        reg_res = tool.execute(
            action="REGISTER_PATTERN",
            pattern_id="pat-500",
            pattern_name="HTTP 500 Internal Server Error",
            pattern_regex=r"HTTP 500|InternalServerError",
            pattern_severity="ERROR",
        )
        assert reg_res.success is True

        # 2. Ingest logs
        log_res = tool.execute(
            action="INGEST_LOGS",
            source="edge-proxy",
            lines=[
                "GET /status HTTP/1.1 200 OK",
                "POST /checkout HTTP/1.1 500 InternalServerError - Database locked",
            ],
        )
        assert log_res.success is True
        assert log_res.output["ingested_count"] == 2

        # 3. Query alerts
        alert_res = tool.execute(action="GET_ALERTS")
        assert alert_res.success is True
        assert alert_res.output["alert_count"] == 1

        # 4. Ingest metrics to trigger anomaly
        for _ in range(8):
            tool.execute(
                action="INGEST_METRIC",
                metric_name="latency_p99",
                metric_value=25.0,
                source="edge-proxy",
            )
        # Spike
        spike_res = tool.execute(
            action="INGEST_METRIC",
            metric_name="latency_p99",
            metric_value=999.0,
            source="edge-proxy",
        )
        assert spike_res.success is True
        assert spike_res.output["anomaly_detected"] is True

        # 5. Generate triage report
        report_res = tool.execute(action="GENERATE_TRIAGE_REPORT")
        assert report_res.success is True
        assert report_res.output["overall_severity"] in ["CRITICAL", "HIGH"]
        assert len(report_res.output["recommended_tickets"]) > 0

    def test_vigilance_dry_run(self):
        tool = VigilanceTool()
        dry_res = tool.dry_run(action="GENERATE_TRIAGE_REPORT")
        assert dry_res.success is True
        assert dry_res.dry_run is True
