"""Decision Memory Store for Long-Term Architectural Decision Records (ADRs).

Maintains structured records of engineering and architectural decisions, the chosen
rationale, rejected alternatives, operational consequences, and precedent retrieval.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class DecisionStatus(str, Enum):
    """Lifecycle status of an architectural decision."""
    PROPOSED = "PROPOSED"
    ACCEPTED = "ACCEPTED"
    SUPERSEDED = "SUPERSEDED"
    DEPRECATED = "DEPRECATED"
    REJECTED = "REJECTED"


@dataclass
class ArchitectureDecisionRecord:
    """Structured Architectural Decision Record (ADR)."""
    adr_id: str
    title: str
    status: DecisionStatus
    context: str
    decision_chosen: str
    rationale: str
    rejected_alternatives: List[Dict[str, str]] = field(default_factory=list)
    positive_consequences: List[str] = field(default_factory=list)
    negative_consequences: List[str] = field(default_factory=list)
    author: str = "aurix-architect"
    tags: List[str] = field(default_factory=list)
    superseded_by: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "adr_id": self.adr_id,
            "title": self.title,
            "status": self.status.value,
            "context": self.context,
            "decision_chosen": self.decision_chosen,
            "rationale": self.rationale,
            "rejected_alternatives": self.rejected_alternatives,
            "positive_consequences": self.positive_consequences,
            "negative_consequences": self.negative_consequences,
            "author": self.author,
            "tags": self.tags,
            "superseded_by": self.superseded_by,
            "created_at": self.created_at,
        }


class DecisionMemoryStore:
    """Searchable long-term memory store for architectural decisions and precedents."""

    def __init__(self):
        self._records: Dict[str, ArchitectureDecisionRecord] = {}

    def record_decision(
        self,
        title: str,
        context: str,
        decision_chosen: str,
        rationale: str,
        status: DecisionStatus = DecisionStatus.ACCEPTED,
        rejected_alternatives: Optional[List[Dict[str, str]]] = None,
        positive_consequences: Optional[List[str]] = None,
        negative_consequences: Optional[List[str]] = None,
        author: str = "aurix-architect",
        tags: Optional[List[str]] = None,
        adr_id: Optional[str] = None,
    ) -> ArchitectureDecisionRecord:
        """Stores a new Architectural Decision Record."""
        record_id = adr_id or f"ADR-{len(self._records) + 1:03d}"
        adr = ArchitectureDecisionRecord(
            adr_id=record_id,
            title=title,
            status=status,
            context=context,
            decision_chosen=decision_chosen,
            rationale=rationale,
            rejected_alternatives=rejected_alternatives or [],
            positive_consequences=positive_consequences or [],
            negative_consequences=negative_consequences or [],
            author=author,
            tags=tags or [],
        )
        self._records[record_id] = adr
        return adr

    def get_decision(self, adr_id: str) -> Optional[ArchitectureDecisionRecord]:
        """Retrieves a specific ADR by ID."""
        return self._records.get(adr_id)

    def search_decisions(
        self,
        query: Optional[str] = None,
        status: Optional[DecisionStatus] = None,
        tag: Optional[str] = None,
    ) -> List[ArchitectureDecisionRecord]:
        """Finds ADRs matching text keywords, status, or tags."""
        results = []
        q_lower = query.lower() if query else None

        for adr in self._records.values():
            if status and adr.status != status:
                continue
            if tag and tag.lower() not in [t.lower() for t in adr.tags]:
                continue
            if q_lower:
                text_corpus = f"{adr.title} {adr.context} {adr.decision_chosen} {adr.rationale}".lower()
                if q_lower not in text_corpus:
                    continue
            results.append(adr)

        return results

    def supersede_decision(
        self,
        old_adr_id: str,
        new_adr_id: str,
        reason: str,
    ) -> ArchitectureDecisionRecord:
        """Marks an older ADR as superseded by a newer decision."""
        if old_adr_id not in self._records:
            raise KeyError(f"ADR not found: {old_adr_id}")

        old_adr = self._records[old_adr_id]
        old_adr.status = DecisionStatus.SUPERSEDED
        old_adr.superseded_by = new_adr_id
        old_adr.negative_consequences.append(f"Superseded by {new_adr_id}: {reason}")
        return old_adr

    def query_precedent(self, proposed_context: str) -> Dict[str, Any]:
        """Analyzes a proposed context against past decisions to find relevant precedents or rejected patterns."""
        p_lower = proposed_context.lower()
        matched_decisions: List[Dict[str, Any]] = []
        rejected_warnings: List[str] = []

        for adr in self._records.values():
            # Check for conceptual overlap
            score = 0
            words = [w for w in p_lower.split() if len(w) > 3]
            for w in words:
                if w in adr.title.lower() or w in adr.context.lower() or w in adr.decision_chosen.lower():
                    score += 1

            if score > 0:
                matched_decisions.append({
                    "adr_id": adr.adr_id,
                    "title": adr.title,
                    "status": adr.status.value,
                    "decision": adr.decision_chosen,
                    "relevance_score": score,
                })

            # Check if proposed approach matches an explicitly rejected alternative
            for rej in adr.rejected_alternatives:
                opt = rej.get("option", "").lower()
                if opt and any(opt in w or w in opt for w in words):
                    rejected_warnings.append(
                        f"Warning: Option '{rej.get('option')}' was rejected in {adr.adr_id} ({adr.title}) due to: {rej.get('rejection_reason')}"
                    )

        matched_decisions.sort(key=lambda x: x["relevance_score"], reverse=True)

        return {
            "has_precedents": len(matched_decisions) > 0,
            "relevant_decisions": matched_decisions[:5],
            "rejected_warnings": rejected_warnings,
            "recommendation": "Review historical ADRs before finalizing architectural RFC" if matched_decisions else "No direct historical conflicts found.",
        }

    def list_all(self) -> List[Dict[str, Any]]:
        """Returns all ADRs in chronological order."""
        return [adr.to_dict() for adr in self._records.values()]
