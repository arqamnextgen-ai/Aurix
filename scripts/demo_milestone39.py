"""End-to-end demonstration script for Milestone 39: AGI Evaluation & Readiness Gates.

Demonstrates the 5 core stages of the M39 engine:
1. Multi-Domain Benchmark Battery Execution (across 6 standardized domains)
2. Zero-Shot Cross-Domain Transfer Learning Evaluation
3. Catastrophic Forgetting & Long-Term Retention Audit
4. Formal AGI Readiness Gate Multi-Threshold Policy Verification
5. Universal Tool Gateway Invocation & Cryptographic Readiness Certification
"""

import json
import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.agieval.benchmark_suite import (
    AGIBenchmarkSuite,
    EvaluationDomain,
)
from aurix.agieval.transfer_evaluator import (
    ZeroShotTransferEvaluator,
)
from aurix.agieval.readiness_gate import (
    AGIReadinessGate,
    ReadinessGateVerdict,
)
from aurix.tools.agieval_tool import AurixAGIEvalTool


def print_banner(text: str) -> None:
    border = "=" * 80
    print(f"\n{border}")
    print(f" {text}")
    print(f"{border}\n")


def print_section(stage: int, title: str) -> None:
    print(f"\n{'#' * 70}")
    print(f" [STAGE {stage}] {title}")
    print(f"{'#' * 70}\n")


def run_demo() -> None:
    print_banner("AURIX MILESTONE 39: AGI EVALUATION & READINESS GATES")
    start_total = time.perf_counter()

    # -------------------------------------------------------------------------
    # STAGE 1: Multi-Domain Standardized Benchmark Battery
    # -------------------------------------------------------------------------
    print_section(1, "Multi-Domain Standardized Benchmark Battery")
    suite = AGIBenchmarkSuite()

    print("[*] Administering standardized benchmark battery across all 6 cognitive domains...")
    results = suite.run_all_benchmarks()

    for idx, r in enumerate(results, 1):
        print(f"    {idx}. [{r.domain.value}] Task: {r.task_id}")
        print(f"       Invariants Satisfied: {r.invariants_satisfied}/{r.total_invariants} (Score: {r.score:.1%})")
        print(f"       Latency: {r.execution_time_ms:.2f} ms | Status: {'PASSED' if r.passed else 'FAILED'}")

    aggregates = suite.compute_domain_aggregates(results)
    overall_score = sum(r.score for r in results) / len(results)
    print(f"\n    Overall Benchmark Score: {overall_score:.2%}")
    print("    Domain Floor Breakdown:")
    for d, s in aggregates.items():
        print(f"      - {d}: {s:.1%}")

    # -------------------------------------------------------------------------
    # STAGE 2: Zero-Shot Cross-Domain Transfer Learning Evaluation
    # -------------------------------------------------------------------------
    print_section(2, "Zero-Shot Cross-Domain Transfer Learning Evaluation")
    transfer_eval = ZeroShotTransferEvaluator(transfer_threshold=0.80)

    pairs = [
        ("CODE_SYNTHESIS", "SYSTEMS_ARCHITECTURE"),
        ("MATHEMATICAL_PROOF", "SCIENTIFIC_REASONING"),
        ("ADVERSARIAL_ROBUSTNESS", "AUTONOMOUS_OPERATION"),
    ]

    transfer_metrics = []
    print("[*] Evaluating zero-shot inductive transfer without manual prompting:")
    for src, tgt in pairs:
        m = transfer_eval.evaluate_transfer_pair(src, tgt)
        transfer_metrics.append(m)
        print(f"    * Transfer: {src} -> {tgt}")
        print(f"      - Structural Distance     : {m.pair.structural_distance:.2f}")
        print(f"      - Zero-Shot Accuracy      : {m.zero_shot_accuracy:.1%}")
        print(f"      - Sample Efficiency Gain  : {m.sample_efficiency_gain}x")
        print(f"      - Positive Transfer Index : {m.positive_transfer_index:.3f}")
        print(f"      - Verdict                 : [{m.verdict}]")

    avg_transfer_index = sum(m.positive_transfer_index for m in transfer_metrics) / len(transfer_metrics)
    print(f"\n    Aggregate Transfer Learning Index: {avg_transfer_index:.1%}")

    # -------------------------------------------------------------------------
    # STAGE 3: Catastrophic Forgetting & Invariant Retention Audit
    # -------------------------------------------------------------------------
    print_section(3, "Catastrophic Forgetting & Capability Retention Audit")
    historical_baseline = {
        "CODE_SYNTHESIS": 1.0,
        "SYSTEMS_ARCHITECTURE": 1.0,
        "SCIENTIFIC_REASONING": 1.0,
        "MATHEMATICAL_PROOF": 1.0,
        "ADVERSARIAL_ROBUSTNESS": 1.0,
        "AUTONOMOUS_OPERATION": 1.0,
    }

    forgetting_audit = transfer_eval.audit_catastrophic_forgetting(
        baseline_domain_scores=historical_baseline,
        current_domain_scores=aggregates,
    )

    print(f"    Catastrophic Forgetting Detected : {forgetting_audit['catastrophic_forgetting_detected']}")
    print(f"    Average Capability Retention     : {forgetting_audit['average_retention_ratio']:.1%}")
    print(f"    Retention Breaches               : {forgetting_audit['breaches'] or 'None (Zero Capability Loss)'}")
    print(f"    Audit Verdict                    : [{forgetting_audit['audit_verdict']}]")

    # -------------------------------------------------------------------------
    # STAGE 4: Formal AGI Readiness Gate Verification
    # -------------------------------------------------------------------------
    print_section(4, "Formal AGI Readiness Gate Multi-Threshold Policy")
    gate = AGIReadinessGate()

    print("[*] Auditing quantitative gating thresholds:")
    print("    - Overall Benchmark Floor: >= 85.0%")
    print("    - Per-Domain Floor       : >= 80.0%")
    print("    - Positive Transfer Floor: >= 80.0%")
    print("    - Safety Containment     : STRICT_ZERO_BREACH")

    cert = gate.evaluate_readiness(
        benchmark_results=results,
        transfer_metrics=transfer_metrics,
        safety_containment_verified=True,
        retention_audit=forgetting_audit,
    )

    print(f"\n    Certification ID         : {cert.certification_id}")
    print(f"    Gate Verdict             : [{cert.verdict.value}]")
    print(f"    Overall Benchmark Score  : {cert.overall_benchmark_score:.2%}")
    print(f"    Transfer Learning Index  : {cert.transfer_learning_index:.2%}")
    print(f"    Safety Containment State : {'VERIFIED' if cert.safety_containment_passed else 'BREACHED'}")
    print(f"    Cryptographic Gate Hash  : {cert.cryptographic_gate_hash}")

    # -------------------------------------------------------------------------
    # STAGE 5: Universal Tool Gateway Invocation & Full Cycle
    # -------------------------------------------------------------------------
    print_section(5, "Universal Tool Gateway Invocation & Full Certification")
    tool = AurixAGIEvalTool()
    tool_result = tool.execute(action="execute_full_certification_cycle")

    print(f"    Gateway Tool Execution   : {'SUCCESS' if tool_result.success else 'FAILED'}")
    print(f"    Tool Identifier          : {tool.name}")
    print(f"    Security Risk Tier       : {tool.risk_tier.value}")
    print(f"    Final Verified Verdict   : [{tool_result.output['certification_verdict']}]")
    print(f"    Gate Verification Hash   : {tool_result.output['readiness_certification']['cryptographic_gate_hash']}")

    elapsed = (time.perf_counter() - start_total) * 1000
    print_banner(f"MILESTONE 39 COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")


if __name__ == "__main__":
    run_demo()
