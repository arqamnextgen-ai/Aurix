"""Universal Tool Gateway adapter for Milestone 50: Cosmic-Scale Intelligence & Infinite Horizons."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolRequest, ToolResult, VerificationResult
from aurix.cosmic import (
    CelestialNodeLocation,
    CosmicMissionObjective,
    CosmicOperatingIntelligenceMesh,
    DelayTolerantInterstellarBridge,
    ExobiologyPreservationGovernor,
    InfiniteHorizonMissionOrchestrator,
    PostScarcityEngine,
)


class AurixCosmicOpsTool(BaseTool):
    """Governed Universal Tool Gateway interface for Cosmic-Scale Intelligence & Infinite Horizons."""

    name = "cosmic_ops_core"
    description = (
        "Governed cosmic-scale operating intelligence, delay-tolerant interstellar communication bridges, "
        "Dyson swarm post-scarcity resource synthesis, and infinite-horizon deep space mission orchestration."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        mesh: Optional[CosmicOperatingIntelligenceMesh] = None,
        orchestrator: Optional[InfiniteHorizonMissionOrchestrator] = None,
    ) -> None:
        self.mesh = mesh or CosmicOperatingIntelligenceMesh()
        self.orchestrator = orchestrator or InfiniteHorizonMissionOrchestrator(mesh=self.mesh)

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

        act = action or params.get("action", "full_cosmic_ops_cycle")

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
                verification_result=VerificationResult(verified=True, verified_by="cosmic_ops_dry_run"),
            )

        if act == "get_cosmic_telemetry":
            snapshot = self.mesh.get_cosmic_telemetry()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=snapshot.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="cosmic_telemetry_verifier",
                    details={"celestial_nodes": snapshot.total_celestial_nodes},
                ),
            )

        elif act == "dispatch_deep_space_bundle":
            src_str = params.get("source", "earth_orbital_ring")
            dest_str = params.get("destination", "mars_colony_relay")
            payload = params.get("payload", {"directive": "routine_ephemeris_sync"})
            v_ratio = float(params.get("velocity_ratio", 0.0))

            try:
                src = CelestialNodeLocation(src_str)
            except ValueError:
                src = CelestialNodeLocation.EARTH_ORBITAL_RING

            try:
                dest = CelestialNodeLocation(dest_str)
            except ValueError:
                dest = CelestialNodeLocation.MARS_COLONY_RELAY

            bundle = self.mesh.bridge.create_and_dispatch_bundle(
                source=src,
                destination=dest,
                payload=payload,
                velocity_ratio=v_ratio,
            )
            delivered, delivery_report = self.mesh.bridge.route_and_deliver_bundle(bundle.bundle_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=delivered,
                output=delivery_report,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=delivered,
                    verified_by="interstellar_dtn_verifier",
                    details={"bundle_id": bundle.bundle_id, "lorentz_gamma": bundle.lorentz_gamma},
                ),
            )

        elif act == "synthesize_cosmic_mission":
            obj_str = params.get("objective", "interstellar_relay_bridge")
            try:
                objective = CosmicMissionObjective(obj_str)
            except ValueError:
                objective = CosmicMissionObjective.INTERSTELLAR_RELAY_BRIDGE
            vision = params.get("macro_vision", "Deploy relativistic laser-driven interstellar communications bridge.")
            title = params.get("title")

            mission = self.orchestrator.synthesize_cosmic_mission(objective, macro_vision=vision, title=title)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=mission.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="cosmic_mission_synthesis_verifier",
                    details={"subtasks_count": len(mission.subtasks)},
                ),
            )

        elif act == "execute_cosmic_mission_stage":
            m_id = params.get("mission_id", "")
            biosig = params.get("biosignature_detected", False)
            proof = params.get("proof_hash")

            res = self.orchestrator.execute_governed_mission_stage(
                mission_id=m_id,
                biosignature_detected=biosig,
                proof_hash=proof,
            )
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=res.get("success", False),
                output=res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=res.get("success", False),
                    verified_by="governed_mission_execution_verifier",
                ),
            )

        elif act == "solve_post_scarcity_allocation":
            asteroid_tons = float(params.get("asteroid_feedstock_tons", 5.0e8))
            plan = self.mesh.post_scarcity.solve_resource_equilibrium(
                asteroid_raw_feedstock_tons=asteroid_tons
            )
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=plan.equilibrium_achieved,
                output=plan.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=plan.equilibrium_achieved,
                    verified_by="post_scarcity_equilibrium_verifier",
                    details={"kardashev_score": plan.kardashev_scale_score},
                ),
            )

        elif act == "verify_exobiology_preservation":
            action_name = params.get("action_name", "atmospheric_spectroscopy")
            loc_str = params.get("target_location", "alpha_centauri_expedition")
            try:
                target_loc = CelestialNodeLocation(loc_str)
            except ValueError:
                target_loc = CelestialNodeLocation.ALPHA_CENTAURI_EXPEDITION
            impact = float(params.get("estimated_environmental_impact", 0.1))
            biosig = params.get("biosignature_detected", False)
            proof = params.get("formal_proof_hash")

            ok, reason = self.mesh.governor.verify_celestial_action(
                action_name=action_name,
                target_location=target_loc,
                estimated_environmental_impact=impact,
                biosignature_detected=biosig,
                formal_proof_hash=proof,
            )
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=ok,
                output={"aligned": ok, "reason": reason},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=ok,
                    verified_by="exobiology_preservation_verifier",
                ),
            )

        # Fallback: full cosmic ops cycle
        telemetry = self.mesh.get_cosmic_telemetry()
        alloc = self.mesh.post_scarcity.solve_resource_equilibrium()
        links = self.mesh.bridge.get_link_telemetry()
        latency = (time.perf_counter() - start_time) * 1000.0

        return ToolResult(
            success=True,
            output={
                "cycle": "FULL_COSMIC_OPS_CYCLE",
                "telemetry": telemetry.to_dict(),
                "post_scarcity_equilibrium": alloc.to_dict(),
                "interstellar_links": links,
            },
            execution_time_ms=latency,
            verification_result=VerificationResult(
                verified=True,
                verified_by="cosmic_full_cycle_verifier",
            ),
        )
