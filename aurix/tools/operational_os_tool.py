"""Universal Tool Gateway adapter for AURIX Operational Agent OS (Milestone 54).

Provides zero-trust governed gateway access to conversational intent compilation,
deliverable generation pipeline, multi-session persistent memory, and trans-singular telemetry.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.operational.conversational_agent_os import (
    ConversationalAgentOS,
    IntentCompiler,
)
from aurix.operational.persistent_memory_fabric import PersistentMemoryFabric
from aurix.operational.trans_singular_bridge import TransSingularBridge


class AurixOperationalOSTool(BaseTool):
    """Tool adapter for the Conversational Agent OS and Deliverable Pipeline."""

    name = "operational_os_core"
    description = (
        "Universal Conversational Agent OS: compiles natural language intents into execution DAGs, "
        "orchestrates multi-format deliverable synthesis (PDF, DOCX, XLSX), manages persistent memory sessions, "
        "and audits trans-singular governance integrity."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        agent_os: Optional[ConversationalAgentOS] = None,
        memory_fabric: Optional[PersistentMemoryFabric] = None,
        bridge: Optional[TransSingularBridge] = None,
    ) -> None:
        self.agent_os = agent_os or ConversationalAgentOS()
        self.memory_fabric = memory_fabric or PersistentMemoryFabric()
        self.bridge = bridge or TransSingularBridge(
            agent_os=self.agent_os,
            memory_fabric=self.memory_fabric,
        )

    def execute(
        self,
        action: str = "PROCESS_TURN",
        prompt: Optional[str] = None,
        session_id: Optional[str] = None,
        query: Optional[str] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes operational OS primitives under zero-trust governance."""
        act_upper = action.upper()

        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act_upper,
                    "target_prompt": prompt,
                    "status": "VALIDATED_UNDER_ZERO_TRUST",
                },
            )

        try:
            if act_upper == "PROCESS_TURN":
                if not prompt:
                    return ToolResult(success=False, output=None, error="Prompt is required for PROCESS_TURN.")
                res = self.agent_os.process_turn(prompt=prompt)
                return ToolResult(success=True, output=res)

            elif act_upper == "COMPILE_INTENT":
                if not prompt:
                    return ToolResult(success=False, output=None, error="Prompt is required for COMPILE_INTENT.")
                intent = IntentCompiler.compile_intent(prompt)
                return ToolResult(
                    success=True,
                    output={
                        "intent_type": intent.intent_type.value,
                        "confidence": intent.confidence,
                        "target_format": intent.target_format,
                        "extracted_title": intent.extracted_title,
                        "risk_level": intent.risk_level,
                    },
                )

            elif act_upper == "SEARCH_MEMORY":
                if not query:
                    return ToolResult(success=False, output=None, error="Query is required for SEARCH_MEMORY.")
                matches = self.memory_fabric.search_memory(query=query)
                return ToolResult(success=True, output={"count": len(matches), "results": matches})

            elif act_upper == "COLLECT_TELEMETRY":
                telemetry = self.bridge.collect_operational_telemetry()
                return ToolResult(success=True, output=telemetry.to_dict())

            elif act_upper == "AUDIT_GOVERNANCE":
                audit_res = self.bridge.audit_governance_integrity()
                return ToolResult(success=True, output=audit_res)

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported operational action '{action}'. "
                    f"Supported: PROCESS_TURN, COMPILE_INTENT, SEARCH_MEMORY, COLLECT_TELEMETRY, AUDIT_GOVERNANCE.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"Operational OS execution failure: {str(e)}")
