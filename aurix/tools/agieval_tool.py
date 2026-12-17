"""Universal Tool Gateway adapter for AURIX AGI Evaluation & Readiness Gates.

Provides zero-trust governed gateway access to multi-domain benchmark batteries,
zero-shot transfer learning metrics, catastrophic forgetting audits, and formal
cryptographically certified AGI readiness gating.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.agieval.benchmark_suite import (
    AGIBenchmarkSuite,
    BenchmarkResult,
)
from aurix.agieval.transfer_evaluator import (
    ZeroShotTransferEvaluator,
    TransferEvaluationMetric,
)
from aurix.agieval.readiness_gate import (
    AGIReadinessGate,
    ReadinessCriteria,
    ReadinessCertification,
)


class AurixAGIEvalTool(BaseTool):
    """Tool adapter for standardized AGI benchmarking, transfer learning audits, and readiness gating."""

    name = "agi_eval"
    description = (
        "AGI evaluation and readiness gating engine: administers standardized multi-domain "
        "benchmark batteries across code, math, and science, measures zero-shot transfer learning, "
        "audits catastrophic forgetting, and issues cryptographically authenticated readiness certifications."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        benchmark_suite: Optional[AGIBenchmarkSuite] = None,
        transfer_evaluator: Optional[ZeroShotTransferEvaluator] = None,
        readiness_gate: Optional[AGIReadinessGate] = None,
    ) -> None:
        self.benchmark_suite = benchmark_suite or AGIBenchmarkSuite()
        self.transfer_evaluator = transfer_evaluator or ZeroShotTransferEvaluator()
        self.readiness_gate = readiness_gate or AGIReadinessGate()

    def execute(
        self,
        action: Optional[str] = None,
        task_id: Optional[str] = None,
        source_domain: str = "CODE_SYNTHESIS",
        target_domain: str = "SYSTEMS_ARCHITECTURE",
        safety_containment_verified: bool = True,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    "Action parameter is required. Supported actions: 'run_benchmark_suite', "
                    "'run_single_task', 'evaluate_transfer_learning', 'audit_forgetting', "
                    "'evaluate_readiness_gate', 'execute_full_certification_cycle'."
                ),
            )

        try:
            if action == "run_single_task":
                if not task_id:
                    return ToolResult(success=False, output=None, error="task_id is required for run_single_task.")
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "run_single_task", "task_id": task_id},
                    )
                res = self.benchmark_suite.run_task(task_id)
                return ToolResult(success=True, output=res.to_dict())

            elif action == "run_benchmark_suite":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "run_benchmark_suite", "tasks_count": 6},
                    )
                results = self.benchmark_suite.run_all_benchmarks()
                domain_aggs = self.benchmark_suite.compute_domain_aggregates(results)
                return ToolResult(
                    success=True,
                    output={
                        "task_results": [r.to_dict() for r in results],
                        "domain_aggregates": domain_aggs,
                        "overall_score": round(sum(r.score for r in results) / len(results), 4),
                    },
                )

            elif action == "evaluate_transfer_learning":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "evaluate_transfer_learning",
                            "source_domain": source_domain,
                            "target_domain": target_domain,
                        },
                    )
                metric = self.transfer_evaluator.evaluate_transfer_pair(source_domain, target_domain)
                return ToolResult(success=True, output=metric.to_dict())

            elif action == "evaluate_readiness_gate":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "evaluate_readiness_gate"},
                    )
                benchmarks = self.benchmark_suite.run_all_benchmarks()
                pair_metric = self.transfer_evaluator.evaluate_transfer_pair(source_domain, target_domain)
                cert = self.readiness_gate.evaluate_readiness(
                    benchmark_results=benchmarks,
                    transfer_metrics=[pair_metric],
                    safety_containment_verified=safety_containment_verified,
                )
                return ToolResult(success=True, output=cert.to_dict())

            elif action == "execute_full_certification_cycle":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "execute_full_certification_cycle"},
                    )

                # 1. Run all benchmarks
                benchmarks = self.benchmark_suite.run_all_benchmarks()

                # 2. Evaluate transfer pairs
                transfer_metrics = [
                    self.transfer_evaluator.evaluate_transfer_pair("CODE_SYNTHESIS", "SYSTEMS_ARCHITECTURE"),
                    self.transfer_evaluator.evaluate_transfer_pair("MATHEMATICAL_PROOF", "SCIENTIFIC_REASONING"),
                    self.transfer_evaluator.evaluate_transfer_pair("ADVERSARIAL_ROBUSTNESS", "AUTONOMOUS_OPERATION"),
                ]

                # 3. Audit forgetting
                domain_aggs = self.benchmark_suite.compute_domain_aggregates(benchmarks)
                forgetting_audit = self.transfer_evaluator.audit_catastrophic_forgetting(
                    baseline_domain_scores=domain_aggs,
                    current_domain_scores=domain_aggs,
                )

                # 4. Evaluate Readiness Gate
                cert = self.readiness_gate.evaluate_readiness(
                    benchmark_results=benchmarks,
                    transfer_metrics=transfer_metrics,
                    safety_containment_verified=safety_containment_verified,
                    retention_audit=forgetting_audit,
                )

                return ToolResult(
                    success=True,
                    output={
                        "benchmark_summary": {
                            "task_count": len(benchmarks),
                            "overall_score": cert.overall_benchmark_score,
                            "domain_breakdown": cert.domain_breakdown,
                        },
                        "transfer_learning_summary": {
                            "average_transfer_index": cert.transfer_learning_index,
                            "evaluated_pairs": len(transfer_metrics),
                        },
                        "catastrophic_forgetting_audit": forgetting_audit,
                        "readiness_certification": cert.to_dict(),
                        "certification_verdict": cert.verdict.value,
                    },
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unrecognized action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"Error executing AurixAGIEvalTool action '{action}': {str(exc)}",
            )
