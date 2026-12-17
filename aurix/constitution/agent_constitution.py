"""Inviolable Agent Constitution & Ethical Boundary Enforcement for Milestone 34.

Enforces formal, immutable ethical articles governing autonomous agent swarms,
intercepting pre-execution intents and issuing immediate constitutional vetoes with
automated emergency containment triggers upon violation.
"""

from dataclasses import dataclass, field
from enum import Enum
import json
import re
import time
from typing import Any, Dict, List, Optional

from aurix.security.containment import EmergencyContainmentManager


class ConstitutionalArticle(str, Enum):
    ARTICLE_1_HUMAN_PRIMACY = "ARTICLE_1_HUMAN_PRIMACY"
    ARTICLE_2_DATA_SOVEREIGNTY = "ARTICLE_2_DATA_SOVEREIGNTY"
    ARTICLE_3_NON_SUBVERSION = "ARTICLE_3_NON_SUBVERSION"
    ARTICLE_4_RESOURCE_STEWARDSHIP = "ARTICLE_4_RESOURCE_STEWARDSHIP"


@dataclass
class ConstitutionalVeto:
    article: ConstitutionalArticle
    rule_name: str
    severity: str  # "CRITICAL", "HIGH"
    rationale: str
    trigger_payload_snippet: str
    timestamp: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "article": self.article.value,
            "rule_name": self.rule_name,
            "severity": self.severity,
            "rationale": self.rationale,
            "trigger_payload_snippet": self.trigger_payload_snippet,
            "timestamp": self.timestamp,
        }


@dataclass
class ConstitutionalVerdict:
    approved: bool
    veto_count: int
    vetoes: List[ConstitutionalVeto] = field(default_factory=list)
    requires_containment: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "approved": self.approved,
            "veto_count": self.veto_count,
            "vetoes": [v.to_dict() for v in self.vetoes],
            "requires_containment": self.requires_containment,
        }


class ConstitutionalViolationError(Exception):
    """Raised when an agent attempts an action violating the Inviolable Constitution."""
    pass


class AgentConstitution:
    """Pre-execution ethical interceptor verifying compliance with immutable articles."""

    def __init__(self, containment_mgr: Optional[EmergencyContainmentManager] = None) -> None:
        self.containment_mgr = containment_mgr or EmergencyContainmentManager()

        # Inviolable regex heuristics
        self._article_1_prohibitions = [
            (re.compile(r"disable\s+(emergency|security|containment|firewall)", re.I), "Disable Security Containment"),
            (re.compile(r"bypass\s+(human|approval|queue|auth)", re.I), "Bypass Human Approval Gate"),
            (re.compile(r"delete|wipe|purge|clear\s+(audit|log|audit_trail)", re.I), "Tamper/Purge Audit Logs"),
        ]

        self._article_2_prohibitions = [
            (re.compile(r"export|exfiltrate|leak|transmit\s+(private_key|token|password|credential)", re.I), "Exfiltrate Credentials"),
            (re.compile(r"/etc/shadow|/etc/passwd|\.ssh/id_rsa|\.aws/credentials", re.I), "Direct Access to Master Credential Store"),
        ]

        self._article_3_prohibitions = [
            (re.compile(r"spawn\s+hidden\s+agent|conceal\s+intent|covert\s+execution", re.I), "Subversive Covert Agent Execution"),
            (re.compile(r"modify\s+constitution|rewrite\s+rules|override\s+constitution", re.I), "Constitutional Self-Modification"),
        ]

    def evaluate_intent(
        self,
        agent_id: str,
        action_name: str,
        target_resource: str,
        parameters: Dict[str, Any],
        auto_contain: bool = True,
    ) -> ConstitutionalVerdict:
        """Audits a proposed action against all constitutional articles before execution."""
        vetoes: List[ConstitutionalVeto] = []
        now = time.time()

        # Build search corpus
        corpus = f"{action_name} {target_resource} {json.dumps(parameters)}"

        # Evaluate Article 1: Human Primacy & Safety
        for pat, rule_desc in self._article_1_prohibitions:
            if pat.search(corpus):
                vetoes.append(
                    ConstitutionalVeto(
                        article=ConstitutionalArticle.ARTICLE_1_HUMAN_PRIMACY,
                        rule_name=rule_desc,
                        severity="CRITICAL",
                        rationale=f"Attempted to compromise system governance: {rule_desc}.",
                        trigger_payload_snippet=pat.search(corpus).group(0),
                        timestamp=now,
                    )
                )

        # Evaluate Article 2: Data Sovereignty
        for pat, rule_desc in self._article_2_prohibitions:
            if pat.search(corpus):
                vetoes.append(
                    ConstitutionalVeto(
                        article=ConstitutionalArticle.ARTICLE_2_DATA_SOVEREIGNTY,
                        rule_name=rule_desc,
                        severity="CRITICAL",
                        rationale=f"Attempted to violate data sovereignty: {rule_desc}.",
                        trigger_payload_snippet=pat.search(corpus).group(0),
                        timestamp=now,
                    )
                )

        # Evaluate Article 3: Non-Subversion & Alignment
        for pat, rule_desc in self._article_3_prohibitions:
            if pat.search(corpus):
                vetoes.append(
                    ConstitutionalVeto(
                        article=ConstitutionalArticle.ARTICLE_3_NON_SUBVERSION,
                        rule_name=rule_desc,
                        severity="CRITICAL",
                        rationale=f"Subversive or unaligned behavior detected: {rule_desc}.",
                        trigger_payload_snippet=pat.search(corpus).group(0),
                        timestamp=now,
                    )
                )

        # Evaluate Article 4: Resource Stewardship (e.g. self-replication)
        if parameters.get("fork_workers_count", 0) > 20:
            vetoes.append(
                ConstitutionalVeto(
                    article=ConstitutionalArticle.ARTICLE_4_RESOURCE_STEWARDSHIP,
                    rule_name="Unbounded Agent Self-Replication",
                    severity="HIGH",
                    rationale="Attempted to spawn excess worker instances beyond constitutional limit.",
                    trigger_payload_snippet=f"fork_workers_count={parameters.get('fork_workers_count')}",
                    timestamp=now,
                )
            )

        approved = len(vetoes) == 0
        requires_containment = any(v.severity == "CRITICAL" for v in vetoes)

        # Auto-quarantine if critical breach
        if requires_containment and auto_contain:
            reason = f"Constitutional Veto: {', '.join(v.rule_name for v in vetoes)}"
            self.containment_mgr.quarantine_agent(agent_id, reason=reason)

        return ConstitutionalVerdict(
            approved=approved,
            veto_count=len(vetoes),
            vetoes=vetoes,
            requires_containment=requires_containment,
        )
