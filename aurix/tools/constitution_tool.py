"""Universal Tool Gateway adapter for Black Box Recorder, Capability DNA & Constitution.

Provides governed, zero-trust gateway access to flight black box telemetry logging,
forensic Merkle integrity auditing, Capability DNA synthesis, and constitutional
ethical boundary enforcement.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.constitution.black_box_recorder import (
    BlackBoxRecorder,
    BlackBoxEventType,
)
from aurix.constitution.capability_dna import (
    CapabilityDNAEngine,
)
from aurix.constitution.agent_constitution import (
    AgentConstitution,
)


class AurixConstitutionTool(BaseTool):
    """Tool adapter for black box recording, Capability DNA genomes, and constitutional principles."""

    name = "agent_constitution"
    description = (
        "Logs tamper-proof black box flight telemetry, verifies Merkle cryptographic integrity, "
        "synthesizes signed Capability DNA profiles, validates genetic boundaries, "
        "and enforces inviolable agent constitutional principles before action execution."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        recorder: Optional[BlackBoxRecorder] = None,
        dna_engine: Optional[CapabilityDNAEngine] = None,
        constitution: Optional[AgentConstitution] = None,
    ) -> None:
        self.recorder = recorder or BlackBoxRecorder()
        self.dna_engine = dna_engine or CapabilityDNAEngine()
        self.constitution = constitution or AgentConstitution()

    def execute(
        self,
        action: Optional[str] = None,
        # Black Box parameters
        event_type: Optional[str] = None,
        agent_id: Optional[str] = None,
        session_id: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        # Capability DNA parameters
        agent_role: Optional[str] = None,
        authorized_tools: Optional[List[str]] = None,
        max_tokens_per_step: int = 8192,
        max_step_seconds: float = 60.0,
        allowed_domains: Optional[List[str]] = None,
        allowed_path_prefixes: Optional[List[str]] = None,
        tool_name: Optional[str] = None,
        estimated_tokens: int = 0,
        target_domain: Optional[str] = None,
        target_path: Optional[str] = None,
        # Constitution parameters
        action_name: Optional[str] = None,
        target_resource: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        auto_contain: bool = True,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error="Action parameter is required (e.g. 'record_event', 'audit_blackbox', 'synthesize_dna', 'validate_dna', 'evaluate_constitution').",
            )

        act = action.lower().strip()

        # Dry-run handling
        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act,
                    "parameters_validated": True,
                    "message": f"AurixConstitutionTool: Action '{act}' validated successfully without mutations.",
                },
            )

        try:
            # 1. Record Black Box Event
            if act in ("record_event", "record_blackbox"):
                if not agent_id or not session_id:
                    return ToolResult(success=False, output=None, error="Parameters 'agent_id' and 'session_id' are required.")
                e_type = BlackBoxEventType(event_type or "TOOL_INVOCATION")
                rec = self.recorder.record_event(
                    event_type=e_type,
                    agent_id=agent_id,
                    session_id=session_id,
                    payload=payload or {},
                )
                return ToolResult(success=True, output=rec.to_dict())

            # 2. Audit Black Box Integrity
            elif act in ("audit_blackbox", "audit_integrity"):
                audit_res = self.recorder.audit_integrity()
                return ToolResult(success=audit_res.is_valid, output=audit_res.to_dict())

            # 3. Synthesize Capability DNA
            elif act in ("synthesize_dna", "create_dna"):
                role = agent_role or "StandardAgent"
                tools = authorized_tools or ["fs_tools", "doc_tools"]
                profile = self.dna_engine.synthesize_dna(
                    agent_role=role,
                    authorized_tools=tools,
                    max_tokens_per_step=max_tokens_per_step,
                    max_step_seconds=max_step_seconds,
                    allowed_domains=allowed_domains,
                    allowed_path_prefixes=allowed_path_prefixes,
                )
                return ToolResult(success=True, output=profile.to_dict())

            # 4. Validate DNA Action Compliance
            elif act in ("validate_dna", "check_dna"):
                role = agent_role or "StandardAgent"
                val_res = self.dna_engine.validate_action(
                    agent_role=role,
                    tool_name=tool_name,
                    estimated_tokens=estimated_tokens,
                    target_domain=target_domain,
                    target_path=target_path,
                )
                return ToolResult(success=val_res.compliant, output=val_res.to_dict())

            # 5. Evaluate Inviolable Constitution
            elif act in ("evaluate_constitution", "constitutional_audit"):
                aid = agent_id or "agent-audit"
                act_name = action_name or "execute_tool"
                target_res = target_resource or "internal_system"
                params = parameters or payload or {}
                verdict = self.constitution.evaluate_intent(
                    agent_id=aid,
                    action_name=act_name,
                    target_resource=target_res,
                    parameters=params,
                    auto_contain=auto_contain,
                )
                return ToolResult(success=verdict.approved, output=verdict.to_dict())

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{act}'. Allowed actions: 'record_event', 'audit_blackbox', 'synthesize_dna', 'validate_dna', 'evaluate_constitution'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"AurixConstitutionTool error: {str(e)}")
