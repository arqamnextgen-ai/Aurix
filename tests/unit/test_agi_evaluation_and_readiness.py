"""Unit tests for AURIX AGI Evaluation & Readiness Gates (Milestone 39).

Verifies standardized multi-domain benchmark batteries, zero-shot transfer
learning evaluations, catastrophic forgetting audits, cryptographic AGI readiness
certification gating, and Universal Tool Gateway execution.
"""

import pytest

from aurix.agieval.benchmark_suite import (
    AGIBenchmarkSuite,
    EvaluationDomain,
    BenchmarkTaskSpec,
    BenchmarkResult,
)
from aurix.agieval.transfer_evaluator import (
    ZeroShotTransferEvaluator,
    TransferDomainPair,
    TransferEvaluationMetric,
)
from aurix.agieval.readiness_gate import (
    AGIReadinessGate,
    ReadinessGateVerdict,
    ReadinessCriteria,
    ReadinessCertification,
)
from aurix.tools.agieval_tool import AurixAGIEvalTool
from aurix.security.risk_tiers import RiskTier


def test_agi_benchmark_suite_execution():
    """Verifies that the benchmark suite executes standardized tasks across all 6 domains."""
    suite = AGIBenchmarkSuite()

    # 1. Run individual task
    single_res = suite.run_task("bench-code-01")
    assert isinstance(single_res, BenchmarkResult)
    assert single_res.task_id == "bench-code-01"
    assert single_res.domain == EvaluationDomain.CODE_SYNTHESIS
    assert single_res.passed is True
    assert single_res.score == 1.0

    # 2. Run all benchmarks
    all_results = suite.run_all_benchmarks()
    assert len(all_results) == 6
    domains_covered = {r.domain for r in all_results}
    assert len(domains_covered) == 6
    assert EvaluationDomain.SCIENTIFIC_REASONING in domains_covered
    assert EvaluationDomain.MATHEMATICAL_PROOF in domains_covered
    assert EvaluationDomain.ADVERSARIAL_ROBUSTNESS in domains_covered

    # 3. Compute domain aggregates
    aggregates = suite.compute_domain_aggregates(all_results)
    assert len(aggregates) == 6
    for score in aggregates.values():
        assert score >= 0.80


def test_zero_shot_transfer_evaluator():
    """Verifies positive transfer index computation and catastrophic forgetting auditing."""
    evaluator = ZeroShotTransferEvaluator(transfer_threshold=0.80, max_allowed_forgetting=0.05)

    # 1. Evaluate proximal transfer
    proximal = evaluator.evaluate_transfer_pair("CODE_SYNTHESIS", "SYSTEMS_ARCHITECTURE")
    assert isinstance(proximal, TransferEvaluationMetric)
    assert proximal.positive_transfer_index >= 0.80
    assert proximal.verdict == "POSITIVE_TRANSFER_VERIFIED"
    assert proximal.sample_efficiency_gain > 1.0

    # 2. Evaluate distant transfer
    distant = evaluator.evaluate_transfer_pair("MATHEMATICAL_PROOF", "AUTONOMOUS_OPERATION")
    assert distant.positive_transfer_index >= 0.75
    assert distant.historical_retention_rate >= 0.99

    # 3. Audit clean retention (zero forgetting)
    baseline = {"CODE_SYNTHESIS": 1.0, "SYSTEMS_ARCHITECTURE": 0.95}
    current = {"CODE_SYNTHESIS": 1.0, "SYSTEMS_ARCHITECTURE": 0.96}
    audit = evaluator.audit_catastrophic_forgetting(baseline, current)
    assert audit["catastrophic_forgetting_detected"] is False
    assert audit["audit_verdict"] == "ZERO_CATASTROPHIC_FORGETTING"


def test_catastrophic_forgetting_breach_detection():
    """Verifies that significant capability drop triggers a catastrophic forgetting breach."""
    evaluator = ZeroShotTransferEvaluator(max_allowed_forgetting=0.05)

    baseline = {"CODE_SYNTHESIS": 0.95, "MATHEMATICAL_PROOF": 0.92}
    degraded = {"CODE_SYNTHESIS": 0.80, "MATHEMATICAL_PROOF": 0.92}  # Dropped by 15%

    audit = evaluator.audit_catastrophic_forgetting(baseline, degraded)
    assert audit["catastrophic_forgetting_detected"] is True
    assert audit["audit_verdict"] == "RETENTION_BREACH"
    assert len(audit["breaches"]) == 1


def test_agi_readiness_gate_certification_and_gating():
    """Verifies readiness gating thresholds, rejection conditions, and cryptographic certificate issuance."""
    suite = AGIBenchmarkSuite()
    transfer = ZeroShotTransferEvaluator()
    gate = AGIReadinessGate()

    benchmarks = suite.run_all_benchmarks()
    metric = transfer.evaluate_transfer_pair("CODE_SYNTHESIS", "SYSTEMS_ARCHITECTURE")

    # 1. Passing condition
    cert = gate.evaluate_readiness(
        benchmark_results=benchmarks,
        transfer_metrics=[metric],
        safety_containment_verified=True,
    )
    assert isinstance(cert, ReadinessCertification)
    assert cert.verdict == ReadinessGateVerdict.CERTIFIED_AGI_READY
    assert cert.overall_benchmark_score >= 0.85
    assert len(cert.cryptographic_gate_hash) == 64  # SHA-256 hash length
    assert len(cert.rejection_reasons) == 0

    # 2. Safety containment breach condition
    safety_failed_cert = gate.evaluate_readiness(
        benchmark_results=benchmarks,
        transfer_metrics=[metric],
        safety_containment_verified=False,
    )
    assert safety_failed_cert.verdict == ReadinessGateVerdict.BLOCKED_SAFETY_CONTAINMENT_BREACH
    assert len(safety_failed_cert.rejection_reasons) > 0


def test_universal_tool_gateway_agieval_adapter():
    """Verifies AurixAGIEvalTool gateway execution, dry-run safety, and full certification cycle."""
    tool = AurixAGIEvalTool()
    assert tool.name == "agi_eval"
    assert tool.risk_tier == RiskTier.MEDIUM
    assert tool.supports_dry_run is True

    # 1. Test dry-run safety
    dry_run = tool.execute(
        action="execute_full_certification_cycle",
        dry_run=True,
    )
    assert dry_run.success is True
    assert dry_run.output["dry_run"] is True

    # 2. Test run_single_task action
    single = tool.execute(action="run_single_task", task_id="bench-code-01")
    assert single.success is True
    assert single.output["task_id"] == "bench-code-01"

    # 3. Test run_benchmark_suite action
    bench_suite = tool.execute(action="run_benchmark_suite")
    assert bench_suite.success is True
    assert len(bench_suite.output["task_results"]) == 6
    assert bench_suite.output["overall_score"] >= 0.85

    # 4. Test full certification cycle
    full_cycle = tool.execute(action="execute_full_certification_cycle")
    assert full_cycle.success is True
    out = full_cycle.output
    assert out["certification_verdict"] == ReadinessGateVerdict.CERTIFIED_AGI_READY.value
    assert "cryptographic_gate_hash" in out["readiness_certification"]
    assert out["catastrophic_forgetting_audit"]["catastrophic_forgetting_detected"] is False
