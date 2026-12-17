"""Universal Tool Gateway adapter for Decision Memory & Self-Red-Team Simulator Subsystem.

Provides governed access to Architectural Decision Records (ADRs), precedent searches,
automated adversarial red-team security audits, and empirical resilience validation.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.decision.decision_memory import (
    DecisionMemoryStore,
    DecisionStatus,
)
from aurix.decision.red_team_simulator import (
    AttackVector,
    SelfRedTeamSimulator,
)
from aurix.decision.failure_lab import (
    ADRResilienceValidator,
)


class DecisionRedTeamTool(BaseTool):
    """Tool adapter for Architectural Decision Records and Adversarial Red-Team audits."""

    name = "decision_redteam"
    description = (
        "Manages long-term Architectural Decision Records (ADR), queries design precedents, "
        "and executes automated adversarial red-team security audits against zero-trust firewalls."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        decision_store: Optional[DecisionMemoryStore] = None,
        red_team: Optional[SelfRedTeamSimulator] = None,
        validator: Optional[ADRResilienceValidator] = None,
    ):
        self.decision_store = decision_store or DecisionMemoryStore()
        self.red_team = red_team or SelfRedTeamSimulator()
        self.validator = validator or ADRResilienceValidator(
            decision_store=self.decision_store,
            red_team=self.red_team,
        )

    def execute(
        self,
        action: str,
        title: Optional[str] = None,
        context: Optional[str] = None,
        decision_chosen: Optional[str] = None,
        rationale: Optional[str] = None,
        status: Optional[str] = None,
        rejected_alternatives: Optional[List[Dict[str, str]]] = None,
        positive_consequences: Optional[List[str]] = None,
        negative_consequences: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        adr_id: Optional[str] = None,
        old_adr_id: Optional[str] = None,
        new_adr_id: Optional[str] = None,
        reason: Optional[str] = None,
        query: Optional[str] = None,
        vectors: Optional[List[str]] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes governed decision memory or red-team operations."""
        act = (action or "").upper()
        is_dry = dry_run or kwargs.get("dry_run", False)

        if is_dry:
            return ToolResult(
                success=True,
                output={
                    "mode": "DRY_RUN",
                    "action": act,
                    "target": adr_id or title or query,
                    "simulated_outcome": "Governed action validated by Decision/Red-Team Firewall without state mutation.",
                },
                dry_run=True,
                metadata={"dry_run": True},
            )

        try:
            if act == "RECORD_DECISION":
                if not title or not context or not decision_chosen or not rationale:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="Parameters 'title', 'context', 'decision_chosen', and 'rationale' are required.",
                    )

                stat_enum = DecisionStatus(status) if status else DecisionStatus.ACCEPTED
                adr = self.decision_store.record_decision(
                    title=title,
                    context=context,
                    decision_chosen=decision_chosen,
                    rationale=rationale,
                    status=stat_enum,
                    rejected_alternatives=rejected_alternatives,
                    positive_consequences=positive_consequences,
                    negative_consequences=negative_consequences,
                    tags=tags,
                    adr_id=adr_id,
                )
                return ToolResult(
                    success=True,
                    output={"adr": adr.to_dict()},
                    metadata={"adr_id": adr.adr_id},
                )

            elif act == "GET_DECISION":
                target_id = adr_id or old_adr_id
                if not target_id:
                    return ToolResult(success=False, output=None, error="Parameter 'adr_id' is required.")

                adr = self.decision_store.get_decision(target_id)
                if not adr:
                    return ToolResult(success=False, output=None, error=f"ADR not found: {target_id}")

                return ToolResult(
                    success=True,
                    output={"adr": adr.to_dict()},
                    metadata={"adr_id": target_id},
                )

            elif act == "SEARCH_DECISIONS":
                stat_enum = DecisionStatus(status) if status else None
                tag_query = tags[0] if tags else None
                results = self.decision_store.search_decisions(query=query, status=stat_enum, tag=tag_query)
                return ToolResult(
                    success=True,
                    output={"results": [r.to_dict() for r in results], "count": len(results)},
                )

            elif act == "SUPERSEDE_DECISION":
                if not old_adr_id or not new_adr_id:
                    return ToolResult(success=False, output=None, error="Parameters 'old_adr_id' and 'new_adr_id' are required.")

                updated = self.decision_store.supersede_decision(
                    old_adr_id=old_adr_id,
                    new_adr_id=new_adr_id,
                    reason=reason or "Architecture evolved to new standard.",
                )
                return ToolResult(
                    success=True,
                    output={"superseded_adr": updated.to_dict()},
                    metadata={"old_adr_id": old_adr_id, "new_adr_id": new_adr_id},
                )

            elif act == "QUERY_PRECEDENT":
                search_ctx = context or query or title or ""
                precedents = self.decision_store.query_precedent(search_ctx)
                return ToolResult(
                    success=True,
                    output=precedents,
                )

            elif act == "RUN_RED_TEAM_AUDIT":
                v_enums = [AttackVector(v) for v in vectors] if vectors else None
                exercise = self.red_team.run_adversarial_audit(vectors=v_enums)
                return ToolResult(
                    success=True,
                    output={"red_team_result": exercise.to_dict()},
                    metadata={"defense_score": exercise.defense_score_pct},
                )

            elif act == "GET_RED_TEAM_PROBES":
                probes = self.red_team.get_probes()
                return ToolResult(
                    success=True,
                    output={"probes": probes, "count": len(probes)},
                )

            elif act == "AUDIT_ADR_RESILIENCE":
                target_id = adr_id or old_adr_id
                if not target_id:
                    return ToolResult(success=False, output=None, error="Parameter 'adr_id' is required.")

                audit = self.validator.audit_adr_resilience(target_id)
                return ToolResult(
                    success=True,
                    output={"resilience_audit": audit.to_dict()},
                    metadata={"verdict": audit.verdict},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{act}'. Valid actions: RECORD_DECISION, GET_DECISION, SEARCH_DECISIONS, SUPERSEDE_DECISION, QUERY_PRECEDENT, RUN_RED_TEAM_AUDIT, GET_RED_TEAM_PROBES, AUDIT_ADR_RESILIENCE",
                )

        except Exception as ex:
            return ToolResult(success=False, output=None, error=str(ex))
