"""Universal Tool Gateway adapter for AURIX Guardian & High-Impact Consensus Gate.

Provides governed access to real-time behavioral anomaly monitoring,
Byzantine-tolerant high-impact action consensus gates, cryptographic token validation,
and autonomous compound capability discovery.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.guardian.behavioral_monitor import (
    BehavioralMonitor,
    ThreatLevel,
)
from aurix.guardian.consensus_gate import (
    HighImpactConsensusGate,
    GateStatus,
)
from aurix.guardian.capability_discovery import (
    CapabilityDiscoveryEngine,
)
from aurix.consensus.consensus_engine import (
    ConsensusStrategy,
    VoteDecision,
)


class AurixGuardianTool(BaseTool):
    """Tool adapter for real-time behavioral security monitoring and high-impact consensus gates."""

    name = "aurix_guardian"
    description = (
        "Monitors autonomous agent behavior against security baselines, "
        "interlocks high-impact critical actions behind Byzantine multi-agent consensus "
        "issuing cryptographic execution tokens, and discovers compound capabilities."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        behavioral_monitor: Optional[BehavioralMonitor] = None,
        consensus_gate: Optional[HighImpactConsensusGate] = None,
        capability_discovery: Optional[CapabilityDiscoveryEngine] = None,
    ) -> None:
        self.monitor = behavioral_monitor or BehavioralMonitor()
        self.gate = consensus_gate or HighImpactConsensusGate()
        self.discovery = capability_discovery or CapabilityDiscoveryEngine()

    def execute(
        self,
        action: Optional[str] = None,
        # Behavioral Monitor parameters
        agent_id: Optional[str] = None,
        allowed_tools: Optional[List[str]] = None,
        allowed_target_prefixes: Optional[List[str]] = None,
        max_action_rate_per_min: float = 60.0,
        tool_name: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        target_resource: str = "",
        token_count: int = 0,
        auto_quarantine: bool = True,
        # Consensus Gate parameters
        request_id: Optional[str] = None,
        action_type: Optional[str] = None,
        initiator_agent_id: Optional[str] = None,
        impact_summary: str = "",
        required_strategy: str = "SUPERMAJORITY",
        required_quorum: int = 3,
        voter_agent_id: Optional[str] = None,
        agent_role: str = "SecOps",
        decision: str = "APPROVE",
        confidence: float = 1.0,
        critique: str = "",
        token_id: Optional[str] = None,
        # Capability Discovery parameters
        trace_steps: Optional[List[Dict[str, Any]]] = None,
        min_support: int = 2,
        pattern_length: int = 3,
        skill_id: Optional[str] = None,
        admin_id: str = "security_lead",
        **kwargs: Any,
    ) -> ToolResult:
        """Executes Guardian security or consensus gate operations."""
        raw_action = action or kwargs.get("action")
        if not raw_action:
            return ToolResult(
                success=False,
                output=None,
                error="AurixGuardianTool requires 'action'.",
            )
        act = raw_action.upper()

        try:
            # ------------------------------------------------------------------
            # Behavioral Anomaly Monitoring Operations
            # ------------------------------------------------------------------
            if act == "SET_AGENT_BASELINE":
                if not agent_id or allowed_tools is None:
                    return ToolResult(
                        success=False, output=None,
                        error="SET_AGENT_BASELINE requires 'agent_id' and 'allowed_tools'.",
                    )
                prof = self.monitor.set_agent_baseline(
                    agent_id=agent_id,
                    allowed_tools=allowed_tools,
                    allowed_target_prefixes=allowed_target_prefixes,
                    max_action_rate_per_min=max_action_rate_per_min,
                )
                return ToolResult(
                    success=True,
                    output={
                        "agent_id": prof.agent_id,
                        "allowed_tools": list(prof.allowed_tools),
                        "max_rate": prof.max_action_rate_per_min,
                    },
                )

            elif act == "RECORD_AGENT_ACTION":
                if not agent_id or not tool_name:
                    return ToolResult(
                        success=False, output=None,
                        error="RECORD_AGENT_ACTION requires 'agent_id' and 'tool_name'.",
                    )
                rec = self.monitor.record_agent_action(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    parameters=parameters,
                    target_resource=target_resource,
                    token_count=token_count,
                )
                return ToolResult(success=True, output=rec.model_dump())

            elif act == "EVALUATE_BEHAVIOR":
                if not agent_id:
                    return ToolResult(
                        success=False, output=None,
                        error="EVALUATE_BEHAVIOR requires 'agent_id'.",
                    )
                rep = self.monitor.evaluate_agent_behavior(
                    agent_id=agent_id,
                    auto_quarantine=auto_quarantine,
                )
                return ToolResult(success=True, output=rep.to_dict())

            # ------------------------------------------------------------------
            # High-Impact Consensus Gate Operations
            # ------------------------------------------------------------------
            elif act == "SUBMIT_HIGH_IMPACT_ACTION":
                if not action_type or not initiator_agent_id or not target_resource:
                    return ToolResult(
                        success=False, output=None,
                        error="SUBMIT_HIGH_IMPACT_ACTION requires 'action_type', 'initiator_agent_id', and 'target_resource'.",
                    )
                strat = ConsensusStrategy[required_strategy.upper()] if required_strategy else ConsensusStrategy.SUPERMAJORITY
                req = self.gate.submit_high_impact_action(
                    action_type=action_type,
                    initiator_agent_id=initiator_agent_id,
                    target_resource=target_resource,
                    parameters=parameters,
                    impact_summary=impact_summary,
                    required_strategy=strat,
                    required_quorum=required_quorum,
                    request_id=request_id,
                )
                return ToolResult(success=True, output=req.to_dict())

            elif act == "CAST_VOTER_BALLOT":
                if not request_id or not voter_agent_id:
                    return ToolResult(
                        success=False, output=None,
                        error="CAST_VOTER_BALLOT requires 'request_id' and 'voter_agent_id'.",
                    )
                v_dec = VoteDecision[decision.upper()] if decision else VoteDecision.APPROVE
                vote_res = self.gate.cast_voter_ballot(
                    request_id=request_id,
                    voter_agent_id=voter_agent_id,
                    agent_role=agent_role,
                    decision=v_dec,
                    confidence=confidence,
                    critique=critique,
                )
                return ToolResult(success=True, output=vote_res)

            elif act == "EVALUATE_GATE":
                if not request_id:
                    return ToolResult(success=False, output=None, error="EVALUATE_GATE requires 'request_id'.")
                eval_res = self.gate.evaluate_gate(request_id)
                return ToolResult(success=True, output=eval_res)

            elif act == "VALIDATE_TOKEN":
                if not token_id or not request_id or not action_type:
                    return ToolResult(
                        success=False, output=None,
                        error="VALIDATE_TOKEN requires 'token_id', 'request_id', and 'action_type'.",
                    )
                valid = self.gate.validate_execution_token(
                    token_id=token_id,
                    request_id=request_id,
                    action_type=action_type,
                )
                return ToolResult(success=valid, output={"token_id": token_id, "authorized": valid})

            # ------------------------------------------------------------------
            # Capability Discovery Operations
            # ------------------------------------------------------------------
            elif act == "INGEST_TRACE":
                if not trace_steps:
                    return ToolResult(success=False, output=None, error="INGEST_TRACE requires 'trace_steps'.")
                self.discovery.ingest_execution_trace(trace_steps)
                return ToolResult(success=True, output={"status": "INGESTED", "steps_count": len(trace_steps)})

            elif act == "DISCOVER_CAPABILITIES":
                comp_skills = self.discovery.discover_compound_patterns(
                    min_support=min_support,
                    pattern_length=pattern_length,
                )
                return ToolResult(
                    success=True,
                    output={"discovered_count": len(comp_skills), "capabilities": [c.to_dict() for c in comp_skills]},
                )

            elif act == "PROMOTE_CAPABILITY":
                if not skill_id:
                    return ToolResult(success=False, output=None, error="PROMOTE_CAPABILITY requires 'skill_id'.")
                prom = self.discovery.promote_to_verified_capability(skill_id)
                if not prom:
                    return ToolResult(success=False, output=None, error=f"Skill '{skill_id}' not found.")
                return ToolResult(success=True, output=prom.to_dict())

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"Error executing action '{action}': {str(exc)}",
            )
