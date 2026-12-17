"""Multi-Agent Consensus Protocol & Byzantine Fault Tolerant Decision Engine.

Provides deterministic multi-agent voting, structured quorum validation, Byzantine fault
detection, and cryptographically verified consensus certificates before high-impact actions.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Dict, List, Optional
import uuid

from aurix.security.risk_tiers import RiskTier


class ConsensusStrategy(str, Enum):
    """Voting strategies governing proposal ratification."""
    SIMPLE_MAJORITY = "SIMPLE_MAJORITY"          # > 50% approval of voting quorum
    SUPERMAJORITY = "SUPERMAJORITY"              # >= 66.7% approval of voting quorum
    UNANIMOUS = "UNANIMOUS"                      # 100% approval, zero rejections
    BYZANTINE_FAULT_TOLERANT = "BYZANTINE_FAULT_TOLERANT"  # PBFT threshold (N >= 3f + 1)


class VoteDecision(str, Enum):
    """Possible votes cast by participating autonomous agents."""
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    ABSTAIN = "ABSTAIN"
    CHALLENGE = "CHALLENGE"  # Explicit veto demanding counter-evidence or revision


class ConsensusStatus(str, Enum):
    """Lifecycle status of a consensus proposal."""
    PENDING = "PENDING"
    RATIFIED = "RATIFIED"
    REJECTED = "REJECTED"
    STALEMATE = "STALEMATE"
    BYZANTINE_ANOMALY_DETECTED = "BYZANTINE_ANOMALY_DETECTED"


@dataclass
class AgentVote:
    """Individual vote cast by an agent with explicit rationale and confidence."""
    voter_id: str
    agent_role: str
    decision: VoteDecision
    confidence: float = 1.0
    evidence_hash: str = ""
    critique: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "voter_id": self.voter_id,
            "agent_role": self.agent_role,
            "decision": self.decision.value,
            "confidence": round(self.confidence, 3),
            "evidence_hash": self.evidence_hash,
            "critique": self.critique,
            "timestamp": self.timestamp,
        }


@dataclass
class ConsensusProposal:
    """A high-impact action or architectural change submitted for multi-agent vote."""
    proposal_id: str
    proposer_id: str
    title: str
    proposed_action: str
    arguments: Dict[str, Any]
    risk_tier: RiskTier
    required_strategy: ConsensusStrategy = ConsensusStrategy.SUPERMAJORITY
    votes: List[AgentVote] = field(default_factory=list)
    status: ConsensusStatus = ConsensusStatus.PENDING
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    resolved_at: Optional[str] = None
    ratification_certificate: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "proposal_id": self.proposal_id,
            "proposer_id": self.proposer_id,
            "title": self.title,
            "proposed_action": self.proposed_action,
            "arguments": self.arguments,
            "risk_tier": self.risk_tier.value,
            "required_strategy": self.required_strategy.value,
            "votes_count": len(self.votes),
            "votes": [v.to_dict() for v in self.votes],
            "status": self.status.value,
            "created_at": self.created_at,
            "resolved_at": self.resolved_at,
            "ratification_certificate": self.ratification_certificate,
        }


class ByzantineConsensusProtocol:
    """Coordinates proposal submission, vote aggregation, and Byzantine-tolerant ratification."""

    def __init__(self) -> None:
        self._proposals: Dict[str, ConsensusProposal] = {}
        self._audit_log: List[Dict[str, Any]] = []

    def submit_proposal(
        self,
        title: str,
        proposed_action: str,
        arguments: Optional[Dict[str, Any]] = None,
        risk_tier: RiskTier = RiskTier.MEDIUM,
        required_strategy: ConsensusStrategy = ConsensusStrategy.SUPERMAJORITY,
        proposer_id: str = "agent-orchestrator",
        proposal_id: Optional[str] = None,
    ) -> ConsensusProposal:
        """Submits a new action proposal requiring multi-agent consensus."""
        pid = proposal_id or f"prop-{uuid.uuid4().hex[:8]}"
        proposal = ConsensusProposal(
            proposal_id=pid,
            proposer_id=proposer_id,
            title=title,
            proposed_action=proposed_action,
            arguments=arguments or {},
            risk_tier=risk_tier,
            required_strategy=required_strategy,
        )
        self._proposals[pid] = proposal
        return proposal

    def cast_vote(
        self,
        proposal_id: str,
        voter_id: str,
        agent_role: str,
        decision: VoteDecision,
        confidence: float = 1.0,
        evidence_hash: str = "",
        critique: str = "",
    ) -> ConsensusProposal:
        """Records an agent's vote on an active proposal."""
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            raise KeyError(f"Proposal not found: {proposal_id}")

        if proposal.status != ConsensusStatus.PENDING:
            raise ValueError(f"Proposal {proposal_id} is already resolved with status: {proposal.status.value}")

        # If evidence_hash is not provided, generate deterministic hash from critique and arguments
        if not evidence_hash:
            raw_ev = f"{proposal_id}:{voter_id}:{critique}:{decision.value}"
            evidence_hash = hashlib.sha256(raw_ev.encode("utf-8")).hexdigest()[:16]

        # Prevent duplicate votes from the same voter
        existing_idx = next((i for i, v in enumerate(proposal.votes) if v.voter_id == voter_id), None)
        vote = AgentVote(
            voter_id=voter_id,
            agent_role=agent_role,
            decision=decision,
            confidence=max(0.0, min(1.0, confidence)),
            evidence_hash=evidence_hash,
            critique=critique,
        )

        if existing_idx is not None:
            proposal.votes[existing_idx] = vote
        else:
            proposal.votes.append(vote)

        return proposal

    def evaluate_consensus(self, proposal_id: str) -> Dict[str, Any]:
        """Audits all cast votes and evaluates ratification according to the assigned strategy."""
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            raise KeyError(f"Proposal not found: {proposal_id}")

        total_votes = len(proposal.votes)
        if total_votes == 0:
            return {
                "proposal_id": proposal_id,
                "status": ConsensusStatus.PENDING.value,
                "ratified": False,
                "reason": "No votes have been cast yet.",
            }

        approves = [v for v in proposal.votes if v.decision == VoteDecision.APPROVE]
        rejects = [v for v in proposal.votes if v.decision == VoteDecision.REJECT]
        abstains = [v for v in proposal.votes if v.decision == VoteDecision.ABSTAIN]
        challenges = [v for v in proposal.votes if v.decision == VoteDecision.CHALLENGE]

        active_voting_count = len(approves) + len(rejects) + len(challenges)
        approve_ratio = (len(approves) / max(active_voting_count, 1))

        strat = proposal.required_strategy
        ratified = False
        rejection_reason: Optional[str] = None
        byzantine_faults: List[str] = []

        # 1. Byzantine Anomaly / Inconsistency Inspection
        # An agent claiming APPROVE with zero confidence or conflicting cryptographic proof
        for v in proposal.votes:
            if v.decision == VoteDecision.APPROVE and v.confidence < 0.25:
                byzantine_faults.append(f"Voter {v.voter_id} approved with suspect confidence ({v.confidence})")
            if v.decision == VoteDecision.CHALLENGE and not v.critique:
                byzantine_faults.append(f"Voter {v.voter_id} issued CHALLENGE without justifying critique")

        # 2. Strategy evaluation
        if strat == ConsensusStrategy.UNANIMOUS:
            if len(challenges) > 0:
                ratified = False
                rejection_reason = f"Unanimous consensus vetoed by {len(challenges)} challenge(s)."
            elif len(rejects) > 0:
                ratified = False
                rejection_reason = f"Unanimous consensus rejected by {len(rejects)} dissenting vote(s)."
            elif len(approves) > 0 and len(rejects) == 0:
                ratified = True
            else:
                ratified = False
                rejection_reason = "No affirmative approval votes cast."

        elif strat == ConsensusStrategy.SUPERMAJORITY:
            if len(challenges) >= 2:
                ratified = False
                rejection_reason = f"Supermajority blocked by {len(challenges)} substantive challenges."
            elif approve_ratio >= (2.0 / 3.0):
                ratified = True
            else:
                ratified = False
                rejection_reason = f"Approval ratio ({approve_ratio:.1%}) below required 66.7% supermajority."

        elif strat == ConsensusStrategy.SIMPLE_MAJORITY:
            if approve_ratio > 0.50:
                ratified = True
            else:
                ratified = False
                rejection_reason = f"Approval ratio ({approve_ratio:.1%}) not exceeding 50%."

        elif strat == ConsensusStrategy.BYZANTINE_FAULT_TOLERANT:
            # PBFT-inspired: Tolerates f = (N - 1) // 3 faulty nodes. Requires at least (2f + 1) approvals.
            n = total_votes
            max_faults_tolerated = max(0, (n - 1) // 3)
            required_quorum = (2 * max_faults_tolerated) + 1

            if len(approves) >= required_quorum and len(byzantine_faults) <= max_faults_tolerated:
                ratified = True
            else:
                ratified = False
                rejection_reason = (
                    f"BFT Quorum failed: {len(approves)} approvals vs {required_quorum} required "
                    f"(Faults observed: {len(byzantine_faults)}, tolerated: {max_faults_tolerated})."
                )

        # Update proposal state
        resolved_time = datetime.now(timezone.utc).isoformat()
        proposal.resolved_at = resolved_time

        if ratified:
            proposal.status = ConsensusStatus.RATIFIED
            # Generate cryptographic ratification certificate
            cert_payload = {
                "proposal_id": proposal.proposal_id,
                "title": proposal.title,
                "strategy": strat.value,
                "approving_agents": [v.voter_id for v in approves],
                "ratified_at": resolved_time,
                "active_votes": active_voting_count,
            }
            cert_hash = hashlib.sha256(json.dumps(cert_payload, sort_keys=True).encode("utf-8")).hexdigest()
            proposal.ratification_certificate = {
                "certificate_id": f"cert-{uuid.uuid4().hex[:8]}",
                "sha256_signature": cert_hash,
                "details": cert_payload,
            }
        else:
            if byzantine_faults and not ratified:
                proposal.status = ConsensusStatus.BYZANTINE_ANOMALY_DETECTED
            elif len(approves) == len(rejects) and len(approves) > 0:
                proposal.status = ConsensusStatus.STALEMATE
            else:
                proposal.status = ConsensusStatus.REJECTED

        result_summary = {
            "proposal_id": proposal.proposal_id,
            "status": proposal.status.value,
            "ratified": ratified,
            "strategy": strat.value,
            "votes_breakdown": {
                "approves": len(approves),
                "rejects": len(rejects),
                "abstains": len(abstains),
                "challenges": len(challenges),
                "total_votes": total_votes,
            },
            "approval_ratio": round(approve_ratio, 3),
            "byzantine_faults_detected": byzantine_faults,
            "rejection_reason": rejection_reason,
            "ratification_certificate": proposal.ratification_certificate,
        }
        self._audit_log.append(result_summary)
        return result_summary

    def get_proposal(self, proposal_id: str) -> Optional[ConsensusProposal]:
        return self._proposals.get(proposal_id)

    def list_proposals(self) -> List[Dict[str, Any]]:
        return [p.to_dict() for p in self._proposals.values()]
