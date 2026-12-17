"""Human-in-the-Loop Approval Queue for Aurix Security Engine."""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Callable
from pydantic import BaseModel, Field

from aurix.security.risk_tiers import RiskTier


class ApprovalStatus(str):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ApprovalRequest(BaseModel):
    """Encapsulates an operation awaiting human confirmation."""
    request_id: str = Field(default_factory=lambda: f"appr-{uuid.uuid4().hex[:8]}")
    agent_id: str
    tool_name: str
    parameters: Dict[str, Any]
    risk_tier: RiskTier
    reason: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = ApprovalStatus.PENDING
    decision_by: Optional[str] = None
    decision_note: Optional[str] = None
    decided_at: Optional[datetime] = None


class HumanApprovalQueue:
    """Manages requests requiring explicit human sign-off."""

    def __init__(self, auto_approve_policy: Optional[Callable[[ApprovalRequest], bool]] = None) -> None:
        self._pending: Dict[str, ApprovalRequest] = {}
        self._history: Dict[str, ApprovalRequest] = {}
        self._auto_approve_policy = auto_approve_policy

    def submit_request(
        self,
        agent_id: str,
        tool_name: str,
        parameters: Dict[str, Any],
        risk_tier: RiskTier,
        reason: str
    ) -> ApprovalRequest:
        """Enqueues an action for human review."""
        req = ApprovalRequest(
            agent_id=agent_id,
            tool_name=tool_name,
            parameters=parameters,
            risk_tier=risk_tier,
            reason=reason
        )
        
        # Check if an auto-approve policy is configured (e.g. during headless testing)
        if self._auto_approve_policy and self._auto_approve_policy(req):
            req.status = ApprovalStatus.APPROVED
            req.decision_by = "POLICY_AUTO_APPROVE"
            req.decided_at = datetime.now(timezone.utc)
            self._history[req.request_id] = req
            return req

        self._pending[req.request_id] = req
        return req

    def approve(self, request_id: str, approver_id: str, note: str = "") -> ApprovalRequest:
        """Approves a pending request."""
        if request_id not in self._pending:
            raise KeyError(f"Approval request '{request_id}' not found.")
        
        req = self._pending.pop(request_id)
        req.status = ApprovalStatus.APPROVED
        req.decision_by = approver_id
        req.decision_note = note
        req.decided_at = datetime.now(timezone.utc)
        self._history[request_id] = req
        return req

    def reject(self, request_id: str, rejector_id: str, note: str = "") -> ApprovalRequest:
        """Rejects a pending request."""
        if request_id not in self._pending:
            raise KeyError(f"Approval request '{request_id}' not found.")
        
        req = self._pending.pop(request_id)
        req.status = ApprovalStatus.REJECTED
        req.decision_by = rejector_id
        req.decision_note = note
        req.decided_at = datetime.now(timezone.utc)
        self._history[request_id] = req
        return req

    def get_pending(self) -> Dict[str, ApprovalRequest]:
        """Returns all currently pending requests."""
        return dict(self._pending)
