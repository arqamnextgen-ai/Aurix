"""Aurix Milestone 9 Demo: Proactive Problem Discovery & Vigilance.

Demonstrates:
1. Continuous log stream ingestion & pattern-based severity matching
2. Metric stream observation & statistical anomaly detection (Z-score spikes)
3. Diagnostic Triage Engine with automated severity ranking
4. Automated remediation ticket generation
5. UniversalToolGateway execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.vigilance.log_watcher import LogWatcher, LogPattern, LogLevel
from aurix.vigilance.anomaly_detector import AnomalyDetector, MetricSample
from aurix.vigilance.triage_engine import TriageEngine
from aurix.tools.vigilance_tool import VigilanceTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M9: PROACTIVE PROBLEM DISCOVERY & VIGILANCE DEMO")
    print("=" * 80)

    # 1. Setup Log Watcher & Patterns
    print("\n[Step 1] Initializing Log Stream Watcher & Registering Patterns...")
    watcher = LogWatcher()
    patterns = [
        LogPattern(
            pattern_id="pat-auth-fail",
            name="Authentication Failure",
            regex=r"AUTH_FAILED|InvalidCredentials|401 Unauthorized",
            severity=LogLevel.WARNING,
            description="Repeated client authentication rejections",
        ),
        LogPattern(
            pattern_id="pat-db-deadlock",
            name="Database Deadlock",
            regex=r"Deadlock detected|Lock wait timeout exceeded",
            severity=LogLevel.ERROR,
            description="Transaction serialization lock contention",
        ),
        LogPattern(
            pattern_id="pat-kernel-oom",
            name="Out Of Memory Kill",
            regex=r"Out of memory: Kill process|oom-killer invoked",
            severity=LogLevel.CRITICAL,
            description="Host/container memory exhaustion forcing kernel kill",
        ),
    ]
    for pat in patterns:
        watcher.register_pattern(pat)
        print(f" -> Registered Pattern [{pat.severity.value}]: {pat.name} ('{pat.regex}')")

    # 2. Ingest Sample Log Stream
    print("\n[Step 2] Ingesting Live Microservice Log Stream...")
    sample_logs = [
        "2026-10-08T12:00:01Z [gateway] INFO: Health check ping received from LB",
        "2026-10-08T12:00:03Z [gateway] INFO: Route /api/v1/auth resolved",
        "2026-10-08T12:00:05Z [auth-svc] WARNING: AUTH_FAILED for user test_actor@corp.internal",
        "2026-10-08T12:00:07Z [order-svc] INFO: Processing order #98214",
        "2026-10-08T12:00:09Z [order-svc] ERROR: Database Deadlock detected on table orders_ledger",
        "2026-10-08T12:00:11Z [node-worker] CRITICAL: Out of memory: Kill process 4102 (celery worker)",
    ]

    for log in sample_logs:
        entry = watcher.ingest_line(source="k8s-cluster-prod", line=log)
        match_str = f"-> MATCHED {entry.matched_pattern_id}" if entry.matched_pattern_id else ""
        print(f"   [{entry.level.value:<8}] {entry.message[:65]}... {match_str}")

    alerts = watcher.get_alerts()
    print(f"\n   Log Alerts buffered: {len(alerts)} alerts (WARNING+)")

    # 3. Anomaly Detection over Time Series
    print("\n[Step 3] Monitoring Metric Streams for Statistical Anomalies...")
    detector = AnomalyDetector(z_threshold=2.5, window_size=15)

    # Establish normal baseline for payment processing latency (around 45ms)
    normal_latencies = [42.1, 45.0, 44.8, 43.5, 46.2, 45.1, 44.0, 45.8, 43.9, 44.5]
    print(f" -> Feeding {len(normal_latencies)} baseline observations (mean ~44.5ms)...")
    for val in normal_latencies:
        detector.ingest_sample(MetricSample(metric_name="payment_latency_ms", value=val, source="payment-gw"))

    # Ingest sudden massive spike
    print(" -> Ingesting sudden latency spike: 380.0ms...")
    spike = detector.ingest_sample(MetricSample(metric_name="payment_latency_ms", value=380.0, source="payment-gw"))
    if spike:
        print(f"   [ANOMALY DETECTED] Type: {spike.anomaly_type.value}")
        print(f"   Metric: {spike.metric_name} | Value: {spike.current_value} (Baseline: {spike.baseline_mean:.1f} +/- {spike.baseline_stddev:.1f})")
        print(f"   Z-Score: {spike.z_score:.2f} (Threshold: {detector.z_threshold})")

    # 4. Diagnostic Triage Engine Analysis
    print("\n[Step 4] Running Diagnostic Triage Engine & Ticket Synthesis...")
    triage_engine = TriageEngine()
    report = triage_engine.generate_report(
        log_alerts=alerts,
        anomalies=detector.get_anomalies(),
    )

    print(f" -> Triage Report ID: {report.report_id}")
    print(f" -> Overall Severity: {report.overall_severity.value}")
    print(f" -> Total Diagnostic Findings: {len(report.findings)}")
    print(f" -> Summary: {report.summary}")

    print("\n   [Ranked Diagnostic Findings]")
    for i, f in enumerate(report.findings, start=1):
        print(f"   {i}. [{f.severity.value:<8}] ({f.category}) {f.title}")
        print(f"      Action: {f.recommended_action}")

    print(f"\n   [Auto-Generated Remediation Tickets ({len(report.recommended_tickets)})]")
    for i, t in enumerate(report.recommended_tickets, start=1):
        print(f"   Ticket #{i}: [{t['priority']}] {t['title']}")
        print(f"      Labels: {t['labels']}")

    # 5. Universal Tool Gateway Integration
    print("\n[Step 5] Universal Tool Gateway Governed Execution...")
    gateway = UniversalToolGateway()
    vigilance_tool = VigilanceTool(
        log_watcher=watcher,
        anomaly_detector=detector,
        triage_engine=triage_engine,
    )
    gateway.register_tool(vigilance_tool)

    req = ToolRequest(
        tool_name="vigilance",
        arguments={"action": "GENERATE_TRIAGE_REPORT"},
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Verified Report Output Findings Count: {len(tool_res.output['findings'])}")

    print("\n" + "=" * 80)
    print(" AURIX M9 PROACTIVE VIGILANCE DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    main()
