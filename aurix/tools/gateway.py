"""Universal Tool Gateway - Governed execution boundary for all Aurix tools.

Provides standardized contract routing, dry-run emulation, permission checks,
credential handle resolution, independent verification, and chained audit logging.
"""

import time
import logging
from typing import Dict, Any, Optional, List

from aurix.tools.base import BaseTool, ToolRequest, ToolResult, ToolMetadata, VerificationResult
from aurix.tools.registry import ToolRegistry
from aurix.security.risk_tiers import RiskTier
from aurix.security.firewall import AgentFirewall, FirewallViolationError
from aurix.security.policy_engine import PolicyEngine, PermissionDeniedError
from aurix.security.approval_queue import HumanApprovalQueue, ApprovalStatus
from aurix.security.credential_vault import CredentialVault
from aurix.observability.audit import AuditLogger, AuditTrail

logger = logging.getLogger("aurix.tools.gateway")


class UniversalToolGateway:
    """Central gateway routing all tool requests through zero-trust security and verification."""

    def __init__(
        self,
        registry: Optional[ToolRegistry] = None,
        firewall: Optional[AgentFirewall] = None,
        policy_engine: Optional[PolicyEngine] = None,
        approval_queue: Optional[HumanApprovalQueue] = None,
        credential_vault: Optional[CredentialVault] = None,
        audit_trail: Optional[AuditLogger] = None,
    ) -> None:
        self.registry = registry or ToolRegistry()
        self.firewall = firewall or AgentFirewall()
        self.approval_queue = approval_queue or HumanApprovalQueue()
        self.policy_engine = policy_engine or PolicyEngine(firewall=self.firewall, approval_queue=self.approval_queue)
        self.credential_vault = credential_vault or CredentialVault()
        self.audit_trail = audit_trail or AuditLogger()

    def register_tool(self, tool: BaseTool) -> None:
        """Registers a tool with the gateway's registry and updates policy risk map."""
        self.registry.register(tool)
        if hasattr(self.policy_engine, "tool_risk_map"):
            self.policy_engine.tool_risk_map[tool.name] = tool.risk_tier

    def execute_request(self, request: ToolRequest) -> ToolResult:
        """Executes a tool request through full governance and verification layers."""
        start_time = time.perf_counter()
        tool = self.registry.get(request.tool_name)
        if not tool:
            return ToolResult(
                success=False,
                output=None,
                error=f"Tool '{request.tool_name}' is not registered in Universal Tool Gateway.",
                dry_run=request.dry_run,
            )

        # Handle Dry-Run Simulation directly if requested
        if request.dry_run:
            result = tool.dry_run(**request.arguments)
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            result.execution_time_ms = round(elapsed_ms, 2)
            result.dry_run = True
            return result

        # 1. Deterministic Policy Check & Authorization
        allowed_tools = request.metadata.get("allowed_tools", {"*"})
        override_approval_id = request.metadata.get("override_approval_request_id")

        try:
            sanitized_args = self.policy_engine.authorize_action(
                agent_id=request.caller_agent_id,
                tool_name=request.tool_name,
                parameters=request.arguments,
                allowed_tools=allowed_tools,
                session_id=request.session_id,
                override_approval_request_id=override_approval_id,
            )
        except PermissionDeniedError as exc:
            err_msg = str(exc)
            if "requires human approval" in err_msg:
                approval_id = None
                if "ID: " in err_msg:
                    approval_id = err_msg.split("ID: ")[-1].strip()
                return ToolResult(
                    success=False,
                    output=None,
                    error=err_msg,
                    metadata={"status": "APPROVAL_REQUIRED", "approval_id": approval_id},
                    dry_run=False,
                )
            return ToolResult(
                success=False,
                output=None,
                error=f"Policy Denied: {err_msg}",
                dry_run=False,
            )
        except FirewallViolationError as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"Firewall Violation: {str(exc)}",
                dry_run=False,
            )

        # 2. Resolve Credential Handles
        resolved_args = self._resolve_credentials(sanitized_args, request.caller_agent_id, tool.name)

        # 3. Live Execution
        try:
            result = tool.execute(**resolved_args)
        except Exception as exc:
            logger.error("Exception executing %s: %s", tool.name, str(exc))
            result = ToolResult(
                success=False,
                output=None,
                error=f"Execution Exception: {str(exc)}",
                dry_run=False,
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        result.execution_time_ms = round(elapsed_ms, 2)
        result.dry_run = False

        # 4. Sanitize Output Against Credential Vault
        if isinstance(result.output, str):
            result.output = self.credential_vault.mask_text(result.output)
        if result.error and isinstance(result.error, str):
            result.error = self.credential_vault.mask_text(result.error)

        # 5. Audit Trail Registration
        self.audit_trail.log_action(
            actor_id=request.caller_agent_id,
            action_type="TOOL_GATEWAY_EXECUTE",
            target=tool.name,
            details={
                "request_id": request.request_id,
                "dry_run": False,
                "risk_tier": tool.risk_tier.value,
                "success": result.success,
                "execution_time_ms": result.execution_time_ms,
            },
        )

        return result

    def _resolve_credentials(self, args: Dict[str, Any], agent_id: str, tool_name: str) -> Dict[str, Any]:
        """Recursively resolves auth_handle:// values within arguments."""
        resolved = {}
        for key, value in args.items():
            if isinstance(value, str) and value.startswith("auth_handle://"):
                try:
                    resolved[key] = self.credential_vault.resolve_secret(
                        handle=value,
                        caller_agent_id=agent_id,
                        caller_tool_name=tool_name,
                    )
                except Exception as exc:
                    logger.warning("Failed to resolve credential %s: %s", value, str(exc))
                    resolved[key] = value
            elif isinstance(value, dict):
                resolved[key] = self._resolve_credentials(value, agent_id, tool_name)
            else:
                resolved[key] = value
        return resolved

    def list_metadata(self) -> List[ToolMetadata]:
        """Returns standard metadata for all tools registered in the gateway."""
        metadata_list = []
        for name in self.registry.list_tools():
            tool = self.registry.get(name)
            if tool:
                metadata_list.append(tool.get_metadata())
        return metadata_list
