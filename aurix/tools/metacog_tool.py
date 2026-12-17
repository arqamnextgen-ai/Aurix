"""Universal Tool Gateway adapter for Milestone 45: Meta-Cognitive Introspection & Quantum Bridge."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolMetadata, ToolRequest, ToolResult, VerificationResult
from aurix.metacog.uncertainty_calibrator import MetaCognitiveUncertaintyCalibrator
from aurix.metacog.quantum_neuromorphic import HeterogeneousComputeRouter, SpikingNeuralNetworkBridge, QuantumOptimizationBridge


class AurixMetaCogTool(BaseTool):
    """Governed Universal Tool Gateway interface for Meta-Cognitive Introspection & Quantum/Neuromorphic Bridge."""

    name = "metacog_core"
    description = (
        "Meta-cognitive epistemic uncertainty calibration, activation entropy auditing, "
        "and heterogeneous hardware acceleration bridges (Neuromorphic SNN and Quantum Annealing)."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        calibrator: Optional[MetaCognitiveUncertaintyCalibrator] = None,
        router: Optional[HeterogeneousComputeRouter] = None,
    ) -> None:
        self.calibrator = calibrator or MetaCognitiveUncertaintyCalibrator()
        self.router = router or HeterogeneousComputeRouter()

    def execute(
        self,
        action: Optional[str] = None,
        request: Optional[ToolRequest] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        start_time = time.perf_counter()

        if isinstance(action, ToolRequest):
            request = action
            action = None

        params = dict(kwargs)
        if request:
            req_params = getattr(request, "arguments", None) or getattr(request, "parameters", {})
            params.update(req_params)
            dry_run = dry_run or getattr(request, "dry_run", False)

        act = action or params.get("action", "calibrate_uncertainty")

        if dry_run:
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output={
                    "status": "DRY_RUN_PERMITTED",
                    "action": act,
                    "target_parameters": params,
                    "risk_tier": self.risk_tier.value,
                },
                dry_run=True,
                execution_time_ms=latency,
                verification_result=VerificationResult(verified=True, verified_by="metacog_dry_run"),
            )

        if act == "calibrate_uncertainty":
            query = params.get("query_topic", "autonomous_decision_validation")
            probs = params.get("sampled_probabilities", [0.85, 0.10, 0.05])
            report = self.calibrator.calibrate_prediction(query, probs)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=report.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="metacog_uncertainty_calibrator",
                    details={"audit_id": report.audit_id, "confidence": report.calibrated_confidence},
                ),
            )

        elif act == "run_neuromorphic_spikes":
            currents = params.get("input_currents", [0.4, 0.8, 1.1, 0.2, 1.4, 0.1, 0.5])
            snn_res = self.router.snn_bridge.simulate_temporal_spikes(currents)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=snn_res.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="neuromorphic_snn_bridge",
                    details={"simulation_id": snn_res.simulation_id},
                ),
            )

        elif act == "solve_quantum_qubo":
            cost_matrix = params.get("cost_matrix", [[-3.0, 1.2], [1.2, -4.0]])
            qubits = int(params.get("num_qubits", len(cost_matrix)))
            q_res = self.router.quantum_bridge.solve_qubo_combinatorial(cost_matrix, num_qubits=qubits)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=q_res.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="quantum_optimization_bridge",
                    details={"job_id": q_res.job_id, "speedup": q_res.classical_speedup_factor},
                ),
            )

        elif act == "dispatch_heterogeneous_job":
            workload = params.get("workload_type", "COMBINATORIAL_OPTIMIZATION")
            payload = params.get("payload", {})
            disp_res = self.router.route_and_execute(workload, payload)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=disp_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="heterogeneous_compute_router",
                    details={"dispatched_backend": disp_res["dispatched_backend"]},
                ),
            )

        elif act == "audit_metacog_summary":
            summary = self.calibrator.get_calibration_summary()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=summary,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="metacog_summary_auditor",
                    details={"total_audits": summary["total_audits"]},
                ),
            )

        latency = (time.perf_counter() - start_time) * 1000.0
        return ToolResult(
            success=False,
            output=None,
            error=f"Unknown action '{act}'",
            execution_time_ms=latency,
            verification_result=VerificationResult(verified=False, verified_by="metacog_core"),
        )
