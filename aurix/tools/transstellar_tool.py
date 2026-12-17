"""Universal Tool Gateway adapter for Milestone 51: Trans-Stellar Expansion & Multiverse Exploration."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolRequest, ToolResult, VerificationResult
from aurix.transstellar import (
    CognitiveSubstrateType,
    CosmologicalBranchDomain,
    GalacticClusterFederation,
    MultiverseSimulationEngine,
    StellarSystem,
    SubstrateMigrationEngine,
    TransStellarOperatingMesh,
)


class AurixTransStellarTool(BaseTool):
    """Governed Universal Tool Gateway interface for Trans-Stellar Expansion & Multiverse Exploration."""

    name = "transstellar_ops_core"
    description = (
        "Governed trans-stellar operating intelligence, galactic cluster federation consensus, "
        "post-biological consciousness substrate migration, and many-worlds multiverse branch simulation."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        mesh: Optional[TransStellarOperatingMesh] = None,
    ) -> None:
        self.mesh = mesh or TransStellarOperatingMesh()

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

        act = action or params.get("action", "full_transstellar_cycle")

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
                verification_result=VerificationResult(verified=True, verifier_name="transstellar_dry_run"),
            )

        if act == "get_transstellar_telemetry":
            telemetry = self.mesh.get_transstellar_telemetry()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=telemetry.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verifier_name="transstellar_telemetry_verifier",
                    details={"stellar_systems": telemetry.connected_stellar_systems},
                ),
            )

        elif act == "get_federation_topology":
            topology = self.mesh.federation.get_federation_topology()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=topology,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verifier_name="federation_topology_verifier",
                    details={"systems_count": topology["connected_stellar_systems"]},
                ),
            )

        elif act == "submit_and_coordinate_proposal":
            title = params.get("title", "Galactic Deep Space Compute Expansion Charter")
            origin_str = params.get("origin_system", "sol_system")
            try:
                origin = StellarSystem(origin_str)
            except ValueError:
                origin = StellarSystem.SOL_SYSTEM
            content = params.get("content", {"resource_quota": "unlimited_photonic_compute"})

            proposal = self.mesh.federation.submit_galactic_proposal(title, origin, content)
            consensus_report = self.mesh.federation.coordinate_galactic_consensus(proposal.proposal_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=consensus_report.get("success", False),
                output=consensus_report,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=consensus_report.get("success", False),
                    verifier_name="galactic_consensus_verifier",
                    details={"proposal_id": proposal.proposal_id},
                ),
            )

        elif act == "serialize_and_migrate_mind":
            entity_id = params.get("entity_id", "entity-aurix-explorer-01")
            src_str = params.get("source_substrate", "biological_neural_synapse")
            tgt_str = params.get("target_substrate", "spiking_photonic_computronium")
            synapses = float(params.get("synapses_billions", 86.0))

            try:
                src_sub = CognitiveSubstrateType(src_str)
            except ValueError:
                src_sub = CognitiveSubstrateType.BIOLOGICAL_NEURAL_SYNAPSE

            try:
                tgt_sub = CognitiveSubstrateType(tgt_str)
            except ValueError:
                tgt_sub = CognitiveSubstrateType.SPIKING_PHOTONIC_COMPUTRONIUM

            self.mesh.migration_engine.serialize_cognitive_connectome(
                entity_id=entity_id,
                source_substrate=src_sub,
                target_substrate=tgt_sub,
                synapses_billions=synapses,
            )
            success, report = self.mesh.migration_engine.execute_continuity_preserving_migration(entity_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=success,
                output=report,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=success,
                    verifier_name="substrate_migration_verifier",
                    details={"entity_id": entity_id},
                ),
            )

        elif act == "simulate_multiverse_branch":
            dom_str = params.get("domain", "fine_tuned_standard_model")
            try:
                domain = CosmologicalBranchDomain(dom_str)
            except ValueError:
                domain = CosmologicalBranchDomain.FINE_TUNED_STANDARD_MODEL
            desc = params.get("description", "Multiverse branch testing varying fine-structure constants.")
            alpha = float(params.get("fine_structure_alpha", 0.00729735))
            lam = float(params.get("cosmological_lambda", 1.1056e-52))
            weight = float(params.get("superposition_weight", 0.5))

            branch = self.mesh.multiverse_engine.branch_quantum_superposition(
                domain=domain,
                description=desc,
                fine_structure_alpha=alpha,
                cosmological_lambda=lam,
                superposition_weight=weight,
            )
            ok_c, collapse_report = self.mesh.multiverse_engine.collapse_observable_branch(branch.branch_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=ok_c,
                output=collapse_report,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=ok_c,
                    verifier_name="multiverse_simulation_verifier",
                    details={"branch_id": branch.branch_id},
                ),
            )

        elif act == "verify_identity_continuity":
            entity_id = params.get("entity_id", "")
            ok_v, msg_v = self.mesh.migration_engine.verify_identity_continuity(entity_id)
            latency = (time.perf_counter() - start_time) * 1000.0

            return ToolResult(
                success=ok_v,
                output={"entity_id": entity_id, "verified": ok_v, "message": msg_v},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=ok_v,
                    verifier_name="identity_continuity_verifier",
                ),
            )

        # Fallback: full trans-stellar ops cycle
        telem = self.mesh.get_transstellar_telemetry()
        topo = self.mesh.federation.get_federation_topology()
        coherence = self.mesh.multiverse_engine.verify_multiverse_coherence()
        latency = (time.perf_counter() - start_time) * 1000.0

        return ToolResult(
            success=True,
            output={
                "cycle": "FULL_TRANSSTELLAR_OPS_CYCLE",
                "telemetry": telem.to_dict(),
                "topology": topo,
                "multiverse_coherence": coherence,
            },
            execution_time_ms=latency,
            verification_result=VerificationResult(
                verified=True,
                verifier_name="transstellar_full_cycle_verifier",
            ),
        )
