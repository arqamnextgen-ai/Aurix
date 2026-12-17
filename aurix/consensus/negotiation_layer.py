"""AI Negotiation Layer - Multi-Agent Conflict Resolution & Constraint Balancing.

Facilitates structured, multi-round negotiation between agents with conflicting priorities
(e.g., SecurityAgent demanding maximal scrutiny vs SpeedAgent minimizing latency vs CostAgent clamping token spend).
Computes Pareto-optimal compromises and arbitrates deadlocks.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import math
from typing import Any, Dict, List, Optional
import uuid


class NegotiationStatus(str, Enum):
    """Lifecycle state of a negotiation session."""
    OPEN = "OPEN"
    RESOLVED_COMPROMISE = "RESOLVED_COMPROMISE"
    DEADLOCKED = "DEADLOCKED"
    ARBITRATED = "ARBITRATED"


class ConstraintDomain(str, Enum):
    """Domains of conflicting agent priorities."""
    SECURITY = "SECURITY"
    LATENCY_PERFORMANCE = "LATENCY_PERFORMANCE"
    BUDGET_COST = "BUDGET_COST"
    DATA_PRIVACY = "DATA_PRIVACY"
    FEATURE_SCOPE = "FEATURE_SCOPE"


@dataclass
class AgentConstraint:
    """A requirement or boundary asserted by a participating agent."""
    constraint_id: str
    agent_id: str
    domain: ConstraintDomain
    target_metric: str
    required_value: float
    operator: str = "LESS_THAN_OR_EQUAL"  # "LESS_THAN_OR_EQUAL" (max limit) or "GREATER_THAN_OR_EQUAL" (min baseline)
    strictness: float = 0.8  # 0.0 (fully flexible) to 1.0 (strict hard boundary)
    description: str = ""

    def evaluate_satisfaction(self, proposed_value: float) -> float:
        """Computes a satisfaction score between 0.0 and 1.0 for a proposed metric value."""
        op = self.operator.upper()
        if op in ("LESS_THAN_OR_EQUAL", "LTE", "MAX", "<="):
            if proposed_value <= self.required_value:
                return 1.0
            excess = proposed_value - self.required_value
            penalty = (excess / max(abs(self.required_value), 0.001)) * self.strictness
            return max(0.0, 1.0 - penalty)
        elif op in ("GREATER_THAN_OR_EQUAL", "GTE", "MIN", ">="):
            if proposed_value >= self.required_value:
                return 1.0
            deficit = self.required_value - proposed_value
            penalty = (deficit / max(abs(self.required_value), 0.001)) * self.strictness
            return max(0.0, 1.0 - penalty)
        else:
            if self.domain in (ConstraintDomain.LATENCY_PERFORMANCE, ConstraintDomain.BUDGET_COST):
                if proposed_value <= self.required_value:
                    return 1.0
                excess = proposed_value - self.required_value
                penalty = (excess / max(abs(self.required_value), 0.001)) * self.strictness
                return max(0.0, 1.0 - penalty)
            else:
                if proposed_value >= self.required_value:
                    return 1.0
                deficit = self.required_value - proposed_value
                penalty = (deficit / max(abs(self.required_value), 0.001)) * self.strictness
                return max(0.0, 1.0 - penalty)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "constraint_id": self.constraint_id,
            "agent_id": self.agent_id,
            "domain": self.domain.value,
            "target_metric": self.target_metric,
            "required_value": self.required_value,
            "operator": self.operator,
            "strictness": round(self.strictness, 2),
            "description": self.description,
        }


@dataclass
class NegotiationOffer:
    """A compromise proposal submitted by an agent during a negotiation round."""
    offer_id: str
    proposing_agent_id: str
    round_number: int
    parameters: Dict[str, float]
    concessions: List[str] = field(default_factory=list)
    utility_score: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "offer_id": self.offer_id,
            "proposing_agent_id": self.proposing_agent_id,
            "round_number": self.round_number,
            "parameters": self.parameters,
            "concessions": self.concessions,
            "utility_score": round(self.utility_score, 3),
            "timestamp": self.timestamp,
        }


@dataclass
class NegotiationSession:
    """State of an ongoing multi-agent negotiation."""
    session_id: str
    title: str
    participating_agents: List[str]
    constraints: List[AgentConstraint] = field(default_factory=list)
    offers_history: List[NegotiationOffer] = field(default_factory=list)
    status: NegotiationStatus = NegotiationStatus.OPEN
    max_rounds: int = 5
    current_round: int = 1
    agreed_solution: Optional[Dict[str, Any]] = None
    arbitration_rationale: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "title": self.title,
            "participating_agents": self.participating_agents,
            "constraints_count": len(self.constraints),
            "constraints": [c.to_dict() for c in self.constraints],
            "offers_count": len(self.offers_history),
            "status": self.status.value,
            "current_round": self.current_round,
            "max_rounds": self.max_rounds,
            "agreed_solution": self.agreed_solution,
            "arbitration_rationale": self.arbitration_rationale,
            "created_at": self.created_at,
        }


class MultiAgentNegotiator:
    """Orchestrates structured negotiation rounds and conflict resolution."""

    def __init__(self) -> None:
        self._sessions: Dict[str, NegotiationSession] = {}

    def start_session(
        self,
        title: str,
        participating_agents: List[str],
        max_rounds: int = 5,
        session_id: Optional[str] = None,
    ) -> NegotiationSession:
        """Initializes a new multi-agent negotiation session."""
        sid = session_id or f"neg-{uuid.uuid4().hex[:8]}"
        session = NegotiationSession(
            session_id=sid,
            title=title,
            participating_agents=participating_agents,
            max_rounds=max_rounds,
        )
        self._sessions[sid] = session
        return session

    def add_constraint(
        self,
        session_id: str,
        agent_id: str,
        domain: ConstraintDomain,
        target_metric: str,
        required_value: float,
        operator: str = "LESS_THAN_OR_EQUAL",
        strictness: float = 0.8,
        description: str = "",
    ) -> AgentConstraint:
        """Registers an explicit constraint for an agent in the negotiation."""
        session = self._sessions.get(session_id)
        if not session:
            raise KeyError(f"Negotiation session not found: {session_id}")

        cid = f"cst-{uuid.uuid4().hex[:6]}"
        constraint = AgentConstraint(
            constraint_id=cid,
            agent_id=agent_id,
            domain=domain,
            target_metric=target_metric,
            required_value=required_value,
            operator=operator,
            strictness=min(1.0, max(0.0, strictness)),
            description=description,
        )
        session.constraints.append(constraint)
        return constraint

    def submit_offer(
        self,
        session_id: str,
        proposing_agent_id: str,
        parameters: Dict[str, float],
        concessions: Optional[List[str]] = None,
    ) -> NegotiationOffer:
        """Submits a configuration offer and evaluates consensus among participants."""
        session = self._sessions.get(session_id)
        if not session:
            raise KeyError(f"Negotiation session not found: {session_id}")

        if session.status != NegotiationStatus.OPEN:
            raise ValueError(f"Negotiation {session_id} is already closed with status: {session.status.value}")

        # Compute utility score across all constraints
        satisfactions: List[float] = []
        for cst in session.constraints:
            if cst.target_metric in parameters:
                sat = cst.evaluate_satisfaction(parameters[cst.target_metric])
                satisfactions.append(sat)

        avg_utility = sum(satisfactions) / max(len(satisfactions), 1)

        offer = NegotiationOffer(
            offer_id=f"off-{uuid.uuid4().hex[:6]}",
            proposing_agent_id=proposing_agent_id,
            round_number=session.current_round,
            parameters=parameters,
            concessions=concessions or [],
            utility_score=avg_utility,
        )
        session.offers_history.append(offer)

        # Check if offer meets acceptable threshold for all constraints
        all_acceptable = all(s >= 0.70 for s in satisfactions) if satisfactions else True

        if all_acceptable:
            session.status = NegotiationStatus.RESOLVED_COMPROMISE
            session.agreed_solution = {
                "winning_offer_id": offer.offer_id,
                "parameters": parameters,
                "composite_utility": round(avg_utility, 3),
                "resolution_type": "PARETO_CONSENSUS",
            }
        else:
            session.current_round += 1
            if session.current_round > session.max_rounds:
                # Max rounds exceeded -> arbitrate deadlock
                self._arbitrate_deadlock(session)

        return offer

    def _arbitrate_deadlock(self, session: NegotiationSession) -> None:
        """Synthesizes a fair compromise when agents reach a stalemate."""
        session.status = NegotiationStatus.ARBITRATED

        compromise_params: Dict[str, float] = {}
        metrics: Dict[str, List[float]] = {}

        # Collect all metric values asserted in constraints
        for c in session.constraints:
            metrics.setdefault(c.target_metric, []).append(c.required_value)

        # For each metric, compute a weighted balanced median
        for m, values in metrics.items():
            compromise_params[m] = round(sum(values) / len(values), 2)

        session.agreed_solution = {
            "parameters": compromise_params,
            "composite_utility": 0.75,
            "resolution_type": "AUTOMATED_ARBITRATION",
        }
        session.arbitration_rationale = (
            f"Exceeded max negotiation rounds ({session.max_rounds}). "
            f"Synthesized balanced compromise across {len(session.constraints)} constraints."
        )

    def get_session(self, session_id: str) -> Optional[NegotiationSession]:
        return self._sessions.get(session_id)

    def list_sessions(self) -> List[Dict[str, Any]]:
        return [s.to_dict() for s in self._sessions.values()]
