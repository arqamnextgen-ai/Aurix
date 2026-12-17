"""Universal Tool Gateway adapter for Milestone 52: Trans-Dimensional & Universal Reality Synthesis."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolRequest, ToolResult, VerificationResult
from aurix.transdimensional import (
    CalabiYauTraversalEngine,
    CompactificationManifoldType,
    PhysicalLawPreset,
    RealitySynthesisEngine,
    TransDimensionalOperatingMesh,
)


class AurixTransDimensionalTool(BaseTool):
    """Governed Universal Tool Gateway interface for Trans-Dimensional & Universal Reality Synthesis."""

    name = "transdimensional_ops_core"
    description = (
        "Governed trans-dimensional operating intelligence, higher-dimensional Calabi-Yau topological traversal, "
        "programmable reality pocket synthesis, and universal vacuum stability auditing."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        mesh: Optional[TransDimensionalOperatingMesh] = None,
    ) -> None:
        self.mesh = mesh or TransDimensionalOperatingMesh()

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

        act = action or params.get("action", "full_transdimensional_cycle")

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
                verification_result=VerificationResult(verified=True, verifier_name="transdimensional_dry_run"),
            )

        if act == "get_transdimensional_telemetry":
            telem = self.mesh.get_transdimensional_telemetry()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=telem.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verifier_name="transdimensional_telemetry_verifier",
                    details={"explored_dimensions": telem.transversal_dimensions_explored},
                ),
            )

        elif act == "compute_calabi_yau_geodesic":
            man_str = params.get("manifold_type", "quintic_threefold")
            try:
                man_type = CompactificationManifoldType(man_str)
            except ValueError:
                man_type = CompactificationManifoldType.QUINTIC_THREEFOLD
            dims = int(params.get("target_dimensions", 10))
            throat = float(params.get("throat_radius_planck", 1.0e18))

            route = self.mesh.traversal_engine.compute_dimensional_geodesic(
                manifold_type=man_type,
                target_dimensions=dims,
                throat_radius_planck=throat,
            )
            verified, reason = self.mesh.traversal_engine.verify_route_stability(route.route_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=verified,
                output={
                    "route": route.to_dict(),
                    "verification": reason,
                },
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=verified,
                    verifier_name="calabi_yau_geodesic_verifier",
                    details={"route_id": route.route_id},
                ),
            )

        elif act == "synthesize_reality_pocket":
            name = params.get("name", "pocket-sanctuary-alpha")
            pre_str = params.get("preset", "isotropic_standard_relativistic")
            try:
                preset = PhysicalLawPreset(pre_str)
            except ValueError:
                preset = PhysicalLawPreset.ISOTROPIC_STANDARD_RELATIVISTIC
            c = float(params.get("speed_of_light", 299792458.0))
            g = float(params.get("gravitational_G", 6.67430e-11))
            dims = int(params.get("spatial_dimensions", 3))

            bubble = self.mesh.synthesis_engine.synthesize_reality_pocket(
                name=name,
                preset=preset,
                speed_of_light=c,
                gravitational_G=g,
                spatial_dimensions=dims,
            )
            v_ok, v_msg = self.mesh.synthesis_engine.audit_vacuum_stability(bubble.bubble_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=v_ok,
                output={
                    "bubble": bubble.to_dict(),
                    "vacuum_stability_audit": v_msg,
                },
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=v_ok,
                    verifier_name="reality_pocket_synthesis_verifier",
                    details={"bubble_id": bubble.bubble_id},
                ),
            )

        elif act == "audit_vacuum_stability":
            bubble_id = params.get("bubble_id", "")
            ok_v, msg_v = self.mesh.synthesis_engine.audit_vacuum_stability(bubble_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=ok_v,
                output={"bubble_id": bubble_id, "verified": ok_v, "message": msg_v},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=ok_v,
                    verifier_name="vacuum_stability_verifier",
                ),
            )

        # Fallback: full trans-dimensional ops cycle
        route = self.mesh.traversal_engine.compute_dimensional_geodesic()
        bubble = self.mesh.synthesis_engine.synthesize_reality_pocket(name="macro-reality-prime")
        telem = self.mesh.get_transdimensional_telemetry()
        latency = (time.perf_counter() - start_time) * 1000.0

        return ToolResult(
            success=True,
            output={
                "cycle": "FULL_TRANSDIMENSIONAL_OPS_CYCLE",
                "telemetry": telem.to_dict(),
                "sample_geodesic_route": route.to_dict(),
                "sample_reality_pocket": bubble.to_dict(),
            },
            execution_time_ms=latency,
            verification_result=VerificationResult(
                verified=True,
                verifier_name="transdimensional_full_cycle_verifier",
            ),
        )
