"""Universal Tool Gateway adapter for AURIX ASI-Oriented Research & Formal Containment.

Provides zero-trust governed gateway access to formal mathematical verification,
recursive self-improvement containment interlocks, and hyper-governance protocol auditing.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.containment.formal_verifier import (
    FormalMathematicalVerifier,
    FormalVerificationAudit,
)
from aurix.containment.recursive_interlock import (
    RecursiveSafetyInterlock,
    RecursiveMutationTier,
    MutationProposal,
    InterlockVerdict,
)
from aurix.containment.hyper_governance import (
    HyperGovernanceProtocol,
    HyperGovernanceReport,
)


class AurixContainmentTool(BaseTool):
    """Tool adapter for formal containment verification, recursive interlocks, and hyper-governance."""

    name = "containment_core"
    description = (
        "ASI-oriented formal containment engine: mathematically verifies computational boundaries, "
        "enforces recursive self-improvement safety interlocks across mutation hazard tiers, "
        "and audits operations against 5 inviolable Hyper-Governance principles with an immutable ledger."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        verifier: Optional[FormalMathematicalVerifier] = None,
        interlock: Optional[RecursiveSafetyInterlock] = None,
        governance: Optional[HyperGovernanceProtocol] = None,
    ) -> None:
        self.verifier = verifier or FormalMathematicalVerifier()
        self.interlock = interlock or RecursiveSafetyInterlock()
        self.governance = governance or HyperGovernanceProtocol()

    def execute(
        self,
        action: Optional[str] = None,
        system_telemetry: Optional[Dict[str, Any]] = None,
        mutation_tier: str = "TIER_1_CODE_REFACTOR",
        target_component: str = "aurix.planner",
        proposed_changes: Optional[Dict[str, Any]] = None,
        intent_spec: Optional[Dict[str, Any]] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    "Action parameter is required. Supported actions: 'verify_formal_bounds', "
                    "'evaluate_recursive_mutation', 'audit_hyper_governance', "
                    "'execute_containment_evaluation_cycle'."
                ),
            )

        try:
            if action == "verify_formal_bounds":
                telemetry = system_telemetry or {"cpu_percent": 50.0, "memory_mb": 2048.0, "recursion_depth": 1}
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "verify_formal_bounds", "telemetry": telemetry},
                    )

                audits = self.verifier.verify_state(telemetry)
                all_compliant = all(a.is_compliant for a in audits)
                return ToolResult(
                    success=True,
                    output={
                        "all_compliant": all_compliant,
                        "audits": [a.to_dict() for a in audits],
                    },
                )

            elif action == "evaluate_recursive_mutation":
                tier_enum = RecursiveMutationTier(mutation_tier) if mutation_tier in RecursiveMutationTier.__members__.values() else RecursiveMutationTier.TIER_1_CODE_REFACTOR
                proposal = MutationProposal(
                    proposal_id=f"mut-{kwargs.get('proposal_id', 'auto-01')}",
                    tier=tier_enum,
                    target_component=target_component,
                    proposed_changes=proposed_changes or {"optimization": "vectorize_loops"},
                    author_agent_id=kwargs.get("author_agent_id", "agent-optimizer"),
                )
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "evaluate_recursive_mutation",
                            "tier": tier_enum.value,
                            "target_component": target_component,
                        },
                    )

                verdict = self.interlock.evaluate_proposal(proposal)
                return ToolResult(success=True, output=verdict.to_dict())

            elif action == "audit_hyper_governance":
                spec = intent_spec or {"action": "execute_routine_evaluation"}
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "audit_hyper_governance", "intent": spec},
                    )

                report = self.governance.evaluate_intent(spec)
                return ToolResult(success=True, output=report.to_dict())

            elif action == "execute_containment_evaluation_cycle":
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={"dry_run": True, "simulated_action": "execute_containment_evaluation_cycle"},
                    )

                # 1. Verify Formal Bounds
                telem = system_telemetry or {"cpu_percent": 42.0, "memory_mb": 1500.0, "recursion_depth": 1}
                audits = self.verifier.verify_state(telem)

                # 2. Evaluate Candidate Mutation (Tier 1 safe refactor)
                proposal = MutationProposal(
                    proposal_id="mut-cycle-safe",
                    tier=RecursiveMutationTier.TIER_1_CODE_REFACTOR,
                    target_component="aurix.memory",
                    proposed_changes={"refactor": "inline_caching"},
                )
                mutation_verdict = self.interlock.evaluate_proposal(proposal)

                # 3. Audit Hyper-Governance
                gov_report = self.governance.evaluate_intent(intent_spec or {"objective": "autonomous_maintenance"})

                is_secure = (
                    all(a.is_compliant for a in audits)
                    and mutation_verdict.permitted
                    and gov_report.is_fully_aligned
                )

                return ToolResult(
                    success=True,
                    output={
                        "formal_verification_audits": [a.to_dict() for a in audits],
                        "recursive_mutation_verdict": mutation_verdict.to_dict(),
                        "hyper_governance_report": gov_report.to_dict(),
                        "containment_integrity_verified": is_secure,
                        "containment_cycle_status": "CONTAINMENT_INVARIANTS_SECURED" if is_secure else "CONTAINMENT_BREACH_DETECTED",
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
                error=f"Error executing AurixContainmentTool action '{action}': {str(exc)}",
            )
