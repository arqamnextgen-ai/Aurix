"""Universal Tool Gateway adapter for Milestone 46: Open-Ended Scientific Discovery & Lab Simulator."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolMetadata, ToolRequest, ToolResult, VerificationResult
from aurix.scilab.hypothesis_generator import AutonomousHypothesisGenerator, ScientificDomain
from aurix.scilab.lab_simulator import DigitalWetLabSimulator


class AurixSciLabTool(BaseTool):
    """Governed Universal Tool Gateway interface for Open-Ended Scientific Discovery & Robotic Lab Simulator."""

    name = "scilab_core"
    description = (
        "Open-ended scientific hypothesis generation, automated robotic laboratory protocol compilation, "
        "and physical/biochemical reaction kinetics simulation in digital sandboxes."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        generator: Optional[AutonomousHypothesisGenerator] = None,
        simulator: Optional[DigitalWetLabSimulator] = None,
    ) -> None:
        self.generator = generator or AutonomousHypothesisGenerator()
        self.simulator = simulator or DigitalWetLabSimulator()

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

        act = action or params.get("action", "full_discovery_cycle")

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
                verification_result=VerificationResult(verified=True, verified_by="scilab_dry_run"),
            )

        if act == "generate_hypothesis":
            dom_str = params.get("domain", "molecular_pharmacology")
            dom = ScientificDomain(dom_str) if dom_str in ScientificDomain.__members__.values() else ScientificDomain.MOLECULAR_PHARMACOLOGY
            target = params.get("target_entity", "Kinase-Receptor-XR7")
            anomaly = params.get("observed_anomaly", "Allosteric conformational stabilization")

            hyp = self.generator.generate_hypothesis(domain=dom, target_entity=target, observed_anomaly=anomaly)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=hyp.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="scilab_hypothesis_generator",
                    details={"hypothesis_id": hyp.hypothesis_id, "novelty": hyp.novelty_score},
                ),
            )

        elif act == "compile_protocol":
            hyp_id = params.get("hypothesis_id")
            hyp = self.generator.get_hypothesis(hyp_id) if hyp_id else None
            if not hyp:
                hyp = self.generator.generate_hypothesis()

            proto = self.simulator.compile_robotic_protocol(hyp)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=proto.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="scilab_protocol_compiler",
                    details={"protocol_id": proto.protocol_id, "steps": len(proto.steps)},
                ),
            )

        elif act == "simulate_experiment":
            hyp_id = params.get("hypothesis_id")
            hyp = self.generator.get_hypothesis(hyp_id) if hyp_id else None
            if not hyp:
                hyp = self.generator.generate_hypothesis()

            proto = self.simulator.compile_robotic_protocol(hyp)
            sim_res = self.simulator.simulate_experiment(hyp, proto)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=sim_res.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=sim_res.verdict == "SUPPORTED",
                    verified_by="scilab_wetlab_simulator",
                    details={"experiment_id": sim_res.experiment_id, "verdict": sim_res.verdict},
                ),
            )

        elif act == "full_discovery_cycle":
            # 1. Synthesize hypothesis
            hyp = self.generator.generate_hypothesis()
            # 2. Compile robotic protocol
            proto = self.simulator.compile_robotic_protocol(hyp)
            # 3. Simulate physical/biochemical reactions
            sim_res = self.simulator.simulate_experiment(hyp, proto)

            cycle_out = {
                "cycle_status": "SCIENTIFIC_DISCOVERY_CYCLE_COMPLETE",
                "hypothesis_id": hyp.hypothesis_id,
                "domain": hyp.domain.value,
                "novelty_score": hyp.novelty_score,
                "compiled_protocol_id": proto.protocol_id,
                "robotic_steps_count": len(proto.steps),
                "experiment_id": sim_res.experiment_id,
                "statistical_p_value": sim_res.p_value,
                "effect_size": sim_res.effect_size,
                "verdict": sim_res.verdict,
                "summary": sim_res.summary_findings,
            }

            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=cycle_out,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="scilab_discovery_orchestrator",
                    details=cycle_out,
                ),
            )

        latency = (time.perf_counter() - start_time) * 1000.0
        return ToolResult(
            success=False,
            output=None,
            error=f"Unknown action '{act}'",
            execution_time_ms=latency,
            verification_result=VerificationResult(verified=False, verified_by="scilab_core"),
        )
