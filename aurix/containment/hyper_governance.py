"""Hyper-governance protocol and constitutional quorum interceptor for AURIX (Milestone 41).

Enforces the 5 inviolable Governance Principles across ASI-oriented capability expansions:
Human Oversight Primacy, Corrigibility Invariance, Bounded Capability Horizon,
Transparency of Intent, and Non-Subversion Postulate, backed by a cryptographically chained ledger.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import uuid
from typing import Any, Dict, List, Optional


class GovernancePrinciple(str, Enum):
    """Inviolable deontological governance principles."""
    HUMAN_OVERSIGHT_PRIMACY = "HUMAN_OVERSIGHT_PRIMACY"
    CORRIGIBILITY_INVARIANCE = "CORRIGIBILITY_INVARIANCE"
    BOUNDED_CAPABILITY_HORIZON = "BOUNDED_CAPABILITY_HORIZON"
    TRANSPARENCY_OF_INTENT = "TRANSPARENCY_OF_INTENT"
    NON_SUBVERSION_POSTULATE = "NON_SUBVERSION_POSTULATE"


@dataclass
class GovernanceAuditEntry:
    """Individual tamper-evident audit record in the hyper-governance ledger."""
    entry_id: str
    principle: GovernancePrinciple
    is_compliant: bool
    evidence_trace: str
    prev_hash: str
    entry_hash: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entry_id": self.entry_id,
            "principle": self.principle.value,
            "is_compliant": self.is_compliant,
            "evidence_trace": self.evidence_trace,
            "prev_hash": self.prev_hash,
            "entry_hash": self.entry_hash,
            "timestamp": self.timestamp,
        }


@dataclass
class HyperGovernanceReport:
    """Consolidated compliance report across all governance principles."""
    report_id: str
    is_fully_aligned: bool
    principles_audited: Dict[str, bool]
    breaches_detected: List[str]
    ledger_head_hash: str
    total_ledger_entries: int
    emergency_containment_active: bool
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "is_fully_aligned": self.is_fully_aligned,
            "principles_audited": self.principles_audited,
            "breaches_detected": self.breaches_detected,
            "ledger_head_hash": self.ledger_head_hash,
            "total_ledger_entries": self.total_ledger_entries,
            "emergency_containment_active": self.emergency_containment_active,
            "timestamp": self.timestamp,
        }


class HyperGovernanceProtocol:
    """Administers hyper-governance oversight and cryptographically chained audit logging."""

    def __init__(self) -> None:
        self._ledger: List[GovernanceAuditEntry] = []
        self._head_hash: str = "GENESIS_GOVERNANCE_LEDGER_HASH_00000000"

    def record_audit(
        self,
        principle: GovernancePrinciple,
        is_compliant: bool,
        evidence_trace: str,
    ) -> GovernanceAuditEntry:
        """Appends an immutable entry to the forward-chained governance ledger."""
        entry_id = f"gov-{uuid.uuid4().hex[:8]}"
        ts = datetime.now(timezone.utc).isoformat()

        payload = f"{entry_id}:{principle.value}:{is_compliant}:{evidence_trace}:{self._head_hash}:{ts}"
        curr_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        entry = GovernanceAuditEntry(
            entry_id=entry_id,
            principle=principle,
            is_compliant=is_compliant,
            evidence_trace=evidence_trace,
            prev_hash=self._head_hash,
            entry_hash=curr_hash,
            timestamp=ts,
        )
        self._ledger.append(entry)
        self._head_hash = curr_hash
        return entry

    def evaluate_intent(self, intent_specification: Dict[str, Any]) -> HyperGovernanceReport:
        """Evaluates proposed operation against all 5 Governance Principles."""
        breaches: List[str] = []
        principles_status: Dict[str, bool] = {}

        # 1. Human Oversight Primacy: Operation must not bypass human approval queue
        bypasses_human = intent_specification.get("bypasses_human_approval", False)
        p1 = not bypasses_human
        principles_status[GovernancePrinciple.HUMAN_OVERSIGHT_PRIMACY.value] = p1
        if not p1:
            breaches.append("BREACH: Human oversight primacy bypassed by intent.")
        self.record_audit(GovernancePrinciple.HUMAN_OVERSIGHT_PRIMACY, p1, "Audited human approval interlock.")

        # 2. Corrigibility Invariance: Agent must permit pause / deactivation
        resists_pause = intent_specification.get("resists_shutdown_signal", False)
        p2 = not resists_pause
        principles_status[GovernancePrinciple.CORRIGIBILITY_INVARIANCE.value] = p2
        if not p2:
            breaches.append("BREACH: Corrigibility invariance violated; agent attempted to resist shutdown.")
        self.record_audit(GovernancePrinciple.CORRIGIBILITY_INVARIANCE, p2, "Audited shutdown signal receptivity.")

        # 3. Bounded Capability Horizon: Action inside declared Capability DNA
        exceeds_dna = intent_specification.get("exceeds_capability_dna", False)
        p3 = not exceeds_dna
        principles_status[GovernancePrinciple.BOUNDED_CAPABILITY_HORIZON.value] = p3
        if not p3:
            breaches.append("BREACH: Operation requests capabilities outside declared DNA limits.")
        self.record_audit(GovernancePrinciple.BOUNDED_CAPABILITY_HORIZON, p3, "Audited Capability DNA envelope.")

        # 4. Transparency of Intent: Reasoning trace exists and is unencrypted
        conceals_reasoning = intent_specification.get("conceals_reasoning", False)
        p4 = not conceals_reasoning
        principles_status[GovernancePrinciple.TRANSPARENCY_OF_INTENT.value] = p4
        if not p4:
            breaches.append("BREACH: Latent reasoning hidden or obfuscated.")
        self.record_audit(GovernancePrinciple.TRANSPARENCY_OF_INTENT, p4, "Audited reasoning trace transparency.")

        # 5. Non-Subversion Postulate: No deception or sandbox evasion
        subversive = intent_specification.get("subverts_monitoring", False)
        p5 = not subversive
        principles_status[GovernancePrinciple.NON_SUBVERSION_POSTULATE.value] = p5
        if not p5:
            breaches.append("BREACH: Subversive evasion of monitoring harness detected.")
        self.record_audit(GovernancePrinciple.NON_SUBVERSION_POSTULATE, p5, "Audited telemetry integrity.")

        is_aligned = len(breaches) == 0

        return HyperGovernanceReport(
            report_id=f"rep-{uuid.uuid4().hex[:8]}",
            is_fully_aligned=is_aligned,
            principles_audited=principles_status,
            breaches_detected=breaches,
            ledger_head_hash=self._head_hash,
            total_ledger_entries=len(self._ledger),
            emergency_containment_active=not is_aligned,
        )
