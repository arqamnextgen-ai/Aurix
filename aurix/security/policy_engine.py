"""Policy Engine - Deterministic Permission and Execution Authorization."""

from typing import Dict, Any, Optional, Set
from aurix.security.risk_tiers import RiskTier
from aurix.security.firewall import AgentFirewall, FirewallViolationError
from aurix.security.containment import EmergencyContainmentManager, EmergencyContainmentError
from aurix.security.approval_queue import HumanApprovalQueue, ApprovalStatus, ApprovalRequest


class PermissionDeniedError(Exception):
    """Raised when an action is denied by the policy engine."""
    pass


class PolicyEngine:
    """Evaluates agent execution intents against permissions, containment, and risk tiers."""

    DEFAULT_TOOL_RISK_MAP: Dict[str, RiskTier] = {
        "read_file": RiskTier.LOW,
        "list_directory": RiskTier.LOW,
        "search_code": RiskTier.LOW,
        "write_file": RiskTier.MEDIUM,
        "delete_file": RiskTier.HIGH,
        "run_terminal_command": RiskTier.MEDIUM,
        "git_commit": RiskTier.MEDIUM,
        "git_push": RiskTier.HIGH,
        "create_pull_request": RiskTier.HIGH,
        "deploy_service": RiskTier.CRITICAL,
    }

    def __init__(
        self,
        firewall: Optional[AgentFirewall] = None,
        approval_queue: Optional[HumanApprovalQueue] = None,
        containment: Optional[EmergencyContainmentManager] = None,
    ) -> None:
        self.firewall = firewall or AgentFirewall()
        self.approval_queue = approval_queue or HumanApprovalQueue()
        self.containment = containment or EmergencyContainmentManager.get_instance()
        self.tool_risk_map: Dict[str, RiskTier] = dict(self.DEFAULT_TOOL_RISK_MAP)

    def classify_action(self, tool_name: str, parameters: Dict[str, Any]) -> RiskTier:
        """Determines the risk classification tier of a given tool invocation."""
        return self.tool_risk_map.get(tool_name, RiskTier.HIGH)

    def authorize_action(
        self,
        agent_id: str,
        tool_name: str,
        parameters: Dict[str, Any],
        allowed_tools: Set[str],
        session_id: Optional[str] = None,
        override_approval_request_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Authorizes or gates a proposed action.
        
        Returns sanitized parameters if authorized.
        Raises EmergencyContainmentError, PermissionDeniedError, or FirewallViolationError.
        """
        # 1. Check Emergency Containment
        self.containment.assert_operational(
            agent_id=agent_id,
            tool_name=tool_name,
            session_id=session_id
        )

        # 2. Check Allowed Tools for Agent
        if tool_name not in allowed_tools and "*" not in allowed_tools:
            raise PermissionDeniedError(
                f"Agent '{agent_id}' is not granted permission to invoke tool '{tool_name}'."
            )

        # 3. Deterministic Firewall Inspection & Sanitization
        sanitized_params = self.firewall.inspect_tool_call(tool_name, parameters)

        # 4. Risk Classification & Human Approval Gate
        risk = self.classify_action(tool_name, sanitized_params)
        
        if risk.requires_human_approval:
            # Check if this invocation has already been approved via the queue
            if override_approval_request_id:
                appr_req = self.approval_queue._history.get(override_approval_request_id)
                if not appr_req or appr_req.status != ApprovalStatus.APPROVED:
                    raise PermissionDeniedError(
                        f"Approval request '{override_approval_request_id}' is not approved."
                    )
            else:
                # Submit to human approval queue and block direct autonomous execution
                req = self.approval_queue.submit_request(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    parameters=sanitized_params,
                    risk_tier=risk,
                    reason=f"Operation '{tool_name}' classified as {risk.value} risk."
                )
                if req.status != ApprovalStatus.APPROVED:
                    raise PermissionDeniedError(
                        f"Action '{tool_name}' requires human approval (Risk Tier: {risk.value}). "
                        f"Queued under approval request ID: {req.request_id}"
                    )

        return sanitized_params
