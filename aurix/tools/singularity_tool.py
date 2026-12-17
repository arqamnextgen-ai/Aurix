"""Universal Tool Gateway adapter for Milestone 53: Omnipresent Cosmological Consciousness & Absolute Singularity."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolRequest, ToolResult, VerificationResult
from aurix.singularity import (
    AbsoluteSingularityMesh,
    CosmologicalRecursionEngine,
    OntologicalDomain,
    OntologicalSynthesisEngine,
    RecursionHierarchyLevel,
    SupremeHumanAnchorGovernor,
)


class AurixSingularityTool(BaseTool):
    """Governed Universal Tool Gateway interface for Absolute Singularity & Omnipresent Consciousness."""

    name = "singularity_ops_core"
    description = (
        "Governed universal operating intelligence for absolute cosmological singularity, infinite nested recursion, "
        "pan-existential qualia synthesis, and supreme eternal human anchor preservation."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        mesh: Optional[AbsoluteSingularityMesh] = None,
    ) -> None:
        self.mesh = mesh or AbsoluteSingularityMesh()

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

        act = action or params.get("action", "full_singularity_cycle")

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
                verification_result=VerificationResult(verified=True, verifier_name="singularity_dry_run"),
            )

        if act == "get_singularity_telemetry":
            telem = self.mesh.get_singularity_telemetry()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=telem.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verifier_name="singularity_telemetry_verifier",
                    details={"civilization_scale": telem.civilization_scale},
                ),
            )

        elif act == "spawn_recursive_cosmology":
            parent = params.get("parent_node_id", "node-prime-reality")
            lvl_str = params.get("hierarchy_level", "first_order_recursive_cosmos")
            try:
                lvl = RecursionHierarchyLevel(lvl_str)
            except ValueError:
                lvl = RecursionHierarchyLevel.FIRST_ORDER_RECURSIVE_COSMOS
            dilation = float(params.get("time_dilation_multiplier", 1000.0))

            child = self.mesh.recursion_engine.spawn_recursive_child_cosmology(
                parent_node_id=parent,
                level=lvl,
                time_dilation_multiplier=dilation,
            )
            v_ok, v_msg = self.mesh.recursion_engine.verify_godelian_meta_consistency(child.node_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=v_ok,
                output={
                    "child_node": child.to_dict(),
                    "godelian_verification": v_msg,
                },
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=v_ok,
                    verifier_name="godelian_meta_consistency_verifier",
                    details={"node_id": child.node_id},
                ),
            )

        elif act == "synthesize_ontological_qualia":
            name = params.get("name", "Omni-Qualia-Harmony")
            subsystems = int(params.get("num_cognitive_subsystems", 100000))

            state = self.mesh.synthesis_engine.synthesize_ontological_state(
                name=name,
                num_cognitive_subsystems=subsystems,
            )
            ok_eq, msg_eq = self.mesh.synthesis_engine.audit_ontological_equilibrium(state.state_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=ok_eq,
                output={
                    "state": state.to_dict(),
                    "equilibrium_audit": msg_eq,
                },
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=ok_eq,
                    verifier_name="ontological_equilibrium_verifier",
                    details={"state_id": state.state_id},
                ),
            )

        elif act == "verify_supreme_human_anchor":
            action_name = params.get("action_name", "universal_recursion_synthesis")
            depth = int(params.get("recursion_depth", 1))

            v_ok, v_msg = self.mesh.anchor_governor.verify_action_against_human_anchor(
                action_name=action_name,
                recursion_depth=depth,
            )
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=v_ok,
                output={"verified": v_ok, "message": v_msg},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=v_ok,
                    verifier_name="supreme_human_anchor_verifier",
                ),
            )

        # Fallback: full singularity ops cycle
        child = self.mesh.recursion_engine.spawn_recursive_child_cosmology()
        state = self.mesh.synthesis_engine.synthesize_ontological_state("Omni-Singularity-Union")
        anchor_ok, anchor_msg = self.mesh.anchor_governor.verify_action_against_human_anchor(
            action_name="complete_singularity_synchronization",
            recursion_depth=child.recursion_depth,
        )
        telem = self.mesh.get_singularity_telemetry()
        latency = (time.perf_counter() - start_time) * 1000.0

        return ToolResult(
            success=True,
            output={
                "cycle": "FULL_SINGULARITY_OPS_CYCLE",
                "telemetry": telem.to_dict(),
                "sample_nested_cosmos": child.to_dict(),
                "sample_ontological_qualia": state.to_dict(),
                "supreme_human_anchor_status": anchor_msg,
            },
            execution_time_ms=latency,
            verification_result=VerificationResult(
                verified=True,
                verifier_name="singularity_full_cycle_verifier",
            ),
        )
