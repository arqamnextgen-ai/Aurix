"""High-Impact Action Consensus Gate for AURIX Guardian.

Enforces Byzantine-tolerant structured multi-agent consensus before permitting
execution of high-impact or security-critical actions (e.g., production deployments,
schema migrations, firewall modifications), issuing cryptographically verifiable execution tokens.
"""

from enum import Enum
import hashlib
import hmac
import time
import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from aurix.consensus.consensus_engine import (
    ByzantineConsensusProtocol,
    ConsensusStrategy,
    VoteDecision,
    ConsensusStatus,
)


class GateStatus(str, Enum):
    """Lifecycle status of a high-impact action gate request."""
    PENDING_CONSENSUS = "PENDING_CONSENSUS"
    RATIFIED = "RATIFIED"
    CHALLENGED = "CHALLENGED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


class HighImpactActionRequest(BaseModel):
    """Request contract for executing a high-impact operation."""
    request_id: str
    action_type: str
    initiator_agent_id: str
    target_resource: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    impact_summary: str = ""
    required_quorum: int = 3
    required_strategy: ConsensusStrategy = ConsensusStrategy.SUPERMAJORITY
    proposal_id: Optional[str] = None
    status: GateStatus = GateStatus.PENDING_CONSENSUS
    created_at: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "action_type": self.action_type,
            "initiator_agent_id": self.initiator_agent_id,
            "target_resource": self.target_resource,
            "parameters": self.parameters,
            "impact_summary": self.impact_summary,
            "required_quorum": self.required_quorum,
            "required_strategy": self.required_strategy.value,
            "proposal_id": self.proposal_id,
            "status": self.status.value,
            "created_at": self.created_at,
        }


class ExecutionToken(BaseModel):
    """Cryptographic bearer token required to execute high-impact operations."""
    token_id: str
    request_id: str
    action_type: str
    initiator_agent_id: str
    ratification_hash: str
    valid_until: float
    is_used: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "token_id": self.token_id,
            "request_id": self.request_id,
            "action_type": self.action_type,
            "initiator_agent_id": self.initiator_agent_id,
            "ratification_hash": self.ratification_hash,
            "valid_until": self.valid_until,
            "is_used": self.is_used,
        }


class HighImpactConsensusGate:
    """Interlocks high-impact operations behind Byzantine consensus verification."""

    def __init__(
        self,
        consensus_engine: Optional[ByzantineConsensusProtocol] = None,
        signing_key: bytes = b"AURIX_GUARDIAN_SECRET_KEY_2026",
    ) -> None:
        self.consensus = consensus_engine or ByzantineConsensusProtocol()
        self.signing_key = signing_key
        self.active_requests: Dict[str, HighImpactActionRequest] = {}
        self.issued_tokens: Dict[str, ExecutionToken] = {}

    def submit_high_impact_action(
        self,
        action_type: str,
        initiator_agent_id: str,
        target_resource: str,
        parameters: Optional[Dict[str, Any]] = None,
        impact_summary: str = "",
        required_strategy: ConsensusStrategy = ConsensusStrategy.SUPERMAJORITY,
        required_quorum: int = 3,
        request_id: Optional[str] = None,
    ) -> HighImpactActionRequest:
        """Submits a dangerous action for mandatory multi-agent Byzantine consensus."""
        rid = request_id or f"gate-{uuid.uuid4().hex[:8]}"

        # Submit consensus proposal
        proposal = self.consensus.submit_proposal(
            title=f"High-Impact Gate Approval: {action_type} on {target_resource}",
            proposed_action=action_type,
            arguments=parameters or {},
            required_strategy=required_strategy,
            proposer_id=initiator_agent_id,
            proposal_id=f"prop-{rid}",
        )

        req = HighImpactActionRequest(
            request_id=rid,
            action_type=action_type,
            initiator_agent_id=initiator_agent_id,
            target_resource=target_resource,
            parameters=parameters or {},
            impact_summary=impact_summary,
            required_quorum=required_quorum,
            required_strategy=required_strategy,
            proposal_id=proposal.proposal_id,
            status=GateStatus.PENDING_CONSENSUS,
        )
        self.active_requests[rid] = req
        return req

    def cast_voter_ballot(
        self,
        request_id: str,
        voter_agent_id: str,
        agent_role: str,
        decision: VoteDecision = VoteDecision.APPROVE,
        confidence: float = 1.0,
        critique: str = "",
    ) -> Dict[str, Any]:
        """Casts an authorized agent's vote on the gated action."""
        if request_id not in self.active_requests:
            raise KeyError(f"High-impact request '{request_id}' not found.")
        req = self.active_requests[request_id]
        if not req.proposal_id:
            raise ValueError(f"No proposal bound to request '{request_id}'.")

        proposal = self.consensus.cast_vote(
            proposal_id=req.proposal_id,
            voter_id=voter_agent_id,
            agent_role=agent_role,
            decision=decision,
            confidence=confidence,
            critique=critique,
        )
        matching_vote = next((v for v in proposal.votes if v.voter_id == voter_agent_id), None)
        return matching_vote.to_dict() if matching_vote else {}

    def _generate_token_signature(self, token_id: str, request_id: str, action: str) -> str:
        """Computes HMAC-SHA256 signature for the ratified token."""
        msg = f"{token_id}:{request_id}:{action}".encode("utf-8")
        return hmac.new(self.signing_key, msg, hashlib.sha256).hexdigest()

    def evaluate_gate(self, request_id: str) -> Dict[str, Any]:
        """Evaluates whether Byzantine consensus is reached and issues an execution token."""
        if request_id not in self.active_requests:
            raise KeyError(f"High-impact request '{request_id}' not found.")
        req = self.active_requests[request_id]

        eval_res = self.consensus.evaluate_consensus(req.proposal_id)
        ratified = eval_res["ratified"]

        if ratified:
            req.status = GateStatus.RATIFIED
            tid = f"tok-{uuid.uuid4().hex[:12]}"
            sig = self._generate_token_signature(tid, req.request_id, req.action_type)
            token = ExecutionToken(
                token_id=tid,
                request_id=req.request_id,
                action_type=req.action_type,
                initiator_agent_id=req.initiator_agent_id,
                ratification_hash=sig,
                valid_until=time.time() + 300.0,  # 5 minutes TTL
                is_used=False,
            )
            self.issued_tokens[tid] = token
            return {
                "request_id": req.request_id,
                "status": GateStatus.RATIFIED.value,
                "consensus_ratified": True,
                "execution_token": token.to_dict(),
                "approval_ratio": eval_res["approval_ratio"],
                "cert_id": eval_res["ratification_certificate"]["certificate_id"] if eval_res.get("ratification_certificate") else None,
            }
        else:
            req.status = GateStatus.REJECTED
            return {
                "request_id": req.request_id,
                "status": GateStatus.REJECTED.value,
                "consensus_ratified": False,
                "execution_token": None,
                "approval_ratio": eval_res["approval_ratio"],
                "rejection_reason": "Failed to achieve required Byzantine consensus threshold.",
            }

    def validate_execution_token(
        self,
        token_id: str,
        request_id: str,
        action_type: str,
    ) -> bool:
        """Validates bearer token authenticity, expiration, and single-use invariant."""
        if token_id not in self.issued_tokens:
            return False

        tok = self.issued_tokens[token_id]
        if tok.is_used:
            return False
        if time.time() > tok.valid_until:
            return False
        if tok.request_id != request_id or tok.action_type != action_type:
            return False

        expected_sig = self._generate_token_signature(tok.token_id, tok.request_id, tok.action_type)
        if not hmac.compare_digest(tok.ratification_hash, expected_sig):
            return False

        # Mark token as consumed
        tok.is_used = True
        return True
