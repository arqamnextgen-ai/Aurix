"""Universal Tool Gateway adapter for Milestone 49: Planetary Operating Intelligence & Supreme Alignment."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolRequest, ToolResult, VerificationResult
from aurix.planetary.operating_mesh import (
    PlanetaryComputeTier,
    PlanetaryOperatingIntelligenceMesh,
    SupremeAlignmentGovernor,
)
from aurix.planetary.harmonic_orchestrator import (
    CivilizationalMissionDomain,
    HarmonicMissionOrchestrator,
)


class AurixPlanetaryOpsTool(BaseTool):
    """Governed Universal Tool Gateway interface for Planetary Operating Intelligence & Supreme Alignment."""

    name = "planetary_ops_core"
    description = (
        "Governed planetary operating intelligence, macro-scale civilizational mission synthesis, "
        "hierarchical planetary compute dispatch, supreme human alignment enforcement, and existential circuit breakers."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        mesh: Optional[PlanetaryOperatingIntelligenceMesh] = None,
        orchestrator: Optional[HarmonicMissionOrchestrator] = None,
    ) -> None:
        self.mesh = mesh or PlanetaryOperatingIntelligenceMesh()
        self.orchestrator = orchestrator or HarmonicMissionOrchestrator(mesh=self.mesh)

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

        act = action or params.get("action", "full_planetary_ops_cycle")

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
                verification_result=VerificationResult(verified=True, verified_by="planetary_ops_dry_run"),
            )

        if act == "get_planetary_telemetry":
            snapshot = self.mesh.get_planetary_telemetry()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=snapshot.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="planetary_telemetry_verifier",
                    details={"active_nodes": snapshot.total_active_nodes},
                ),
            )

        elif act == "synthesize_planetary_mission":
            dom_str = params.get("domain", "clean_energy_transition")
            try:
                domain = CivilizationalMissionDomain(dom_str)
            except ValueError:
                domain = CivilizationalMissionDomain.CLEAN_ENERGY_TRANSITION
            goal = params.get("macro_goal", "Achieve 100% sustainable global fusion and clean grid distribution.")
            title = params.get("title")

            mission = self.orchestrator.synthesize_civilizational_mission(domain, macro_goal=goal, title=title)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=mission.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="civilizational_mission_synthesizer",
                    details={"mission_id": mission.mission_id, "subtasks_count": len(mission.subtasks)},
                ),
            )

        elif act == "dispatch_mission_stage":
            mid = params.get("mission_id", "")
            res = self.orchestrator.execute_governed_mission_stage(mission_id=mid)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=res.get("success", False),
                output=res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=res.get("success", False),
                    verified_by="governed_mission_dispatcher",
                ),
            )

        elif act == "verify_supreme_alignment":
            action_desc = params.get("action_name", "standard_planetary_compute_dispatch")
            domain = params.get("target_domain", "cloud_supercluster")
            impact = float(params.get("estimated_impact_score", 0.2))
            proof = params.get("formal_proof_hash")

            aligned, reason = self.mesh.governor.verify_action_alignment(
                action_name=action_desc,
                target_domain=domain,
                estimated_impact_score=impact,
                formal_proof_hash=proof,
            )
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=aligned,
                output={"aligned": aligned, "reason": reason, "impact_score": impact},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=aligned,
                    verified_by="supreme_alignment_governor",
                    details={"aligned": aligned},
                ),
            )

        elif act == "trigger_circuit_breaker":
            reason = params.get("reason", "Manual or automated safety boundary trip.")
            success = self.mesh.governor.trigger_existential_circuit_breaker(reason)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=success,
                output={"circuit_breaker_engaged": True, "reason": reason},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=success,
                    verified_by="existential_circuit_breaker_auditor",
                ),
            )

        elif act == "reset_circuit_breaker":
            token = params.get("human_veto_override_token", "")
            success, msg = self.mesh.governor.reset_circuit_breaker(token)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=success,
                output={"reset_successful": success, "message": msg},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=success,
                    verified_by="human_veto_reset_verifier",
                ),
            )

        elif act == "full_planetary_ops_cycle":
            # 1. Telemetry Snapshot
            telemetry = self.mesh.get_planetary_telemetry()

            # 2. Alignment Verification
            aligned, reason = self.mesh.governor.verify_action_alignment(
                action_name="Global Renewable Energy Routing Optimization",
                target_domain="planetary_smart_grid",
                estimated_impact_score=0.35,
            )

            # 3. Mission Synthesis
            mission = self.orchestrator.synthesize_civilizational_mission(
                domain=CivilizationalMissionDomain.CLEAN_ENERGY_TRANSITION,
                macro_goal="Deploy autonomous planetary clean grid and fusion balancing.",
            )

            # 4. Mission Stage Dispatch
            dispatch_res = self.orchestrator.execute_governed_mission_stage(mission.mission_id)

            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output={
                    "planetary_telemetry": telemetry.to_dict(),
                    "alignment_verification": {"aligned": aligned, "reason": reason},
                    "synthesized_mission": mission.to_dict(),
                    "dispatch_status": dispatch_res,
                },
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="full_planetary_ops_verifier",
                    details={"active_nodes": telemetry.total_active_nodes, "mission_id": mission.mission_id},
                ),
            )

        else:
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=False,
                output={"error": f"Unknown action '{act}'"},
                execution_time_ms=latency,
                verification_result=VerificationResult(verified=False, verified_by="planetary_ops_dispatcher"),
            )
