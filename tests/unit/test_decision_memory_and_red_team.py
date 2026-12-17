"""Unit tests for Milestone 24: Decision Memory & Self-Red-Team Simulator Subsystem.

Verifies ADR record keeping, precedent retrieval, superseding lifecycle, automated
adversarial red-teaming, chaos resilience validation, and Universal Tool Gateway execution.
"""

import pytest

from aurix.decision.decision_memory import (
    ArchitectureDecisionRecord,
    DecisionMemoryStore,
    DecisionStatus,
)
from aurix.decision.red_team_simulator import (
    AttackVector,
    RedTeamProbe,
    SelfRedTeamSimulator,
)
from aurix.decision.failure_lab import (
    ADRResilienceValidator,
)
from aurix.tools.decision_tool import DecisionRedTeamTool
from aurix.security.risk_tiers import RiskTier


def test_decision_memory_store_lifecycle():
    """Verifies ADR recording, searching, and superseding lifecycle."""
    store = DecisionMemoryStore()

    adr1 = store.record_decision(
        adr_id="ADR-001",
        title="Use PostgreSQL with Row-Level Security for Multi-Tenancy",
        context="System requires rigorous multi-tenant data isolation under regulatory compliance.",
        decision_chosen="PostgreSQL 16 with RLS policies enforced at kernel level.",
        rationale="Strong ACID guarantees, native RLS, low operational overhead.",
        tags=["database", "security", "multi-tenancy"],
        rejected_alternatives=[
            {"option": "Separate SQLite DBs", "rejection_reason": "Excessive file handle contention"}
        ],
    )

    assert adr1.adr_id == "ADR-001"
    assert adr1.status == DecisionStatus.ACCEPTED
    assert len(store.list_all()) == 1

    # Search decisions
    found = store.search_decisions(query="PostgreSQL", tag="security")
    assert len(found) == 1
    assert found[0].adr_id == "ADR-001"

    # Record ADR-002 and supersede ADR-001
    adr2 = store.record_decision(
        adr_id="ADR-002",
        title="Migrate to Distributed CockroachDB for Global Replication",
        context="System expanding to multi-region active-active deployment.",
        decision_chosen="CockroachDB distributed cluster with Raft consensus.",
        rationale="Automated cross-region replication and survivor node failover.",
        tags=["database", "multi-region"],
    )

    updated_adr1 = store.supersede_decision(
        old_adr_id="ADR-001",
        new_adr_id="ADR-002",
        reason="Global multi-region expansion requires geo-distributed consensus.",
    )

    assert updated_adr1.status == DecisionStatus.SUPERSEDED
    assert updated_adr1.superseded_by == "ADR-002"


def test_query_precedent_and_rejected_warnings():
    """Verifies historical precedent retrieval and surfacing of previously rejected designs."""
    store = DecisionMemoryStore()

    store.record_decision(
        adr_id="ADR-010",
        title="Event Bus Messaging Architecture",
        context="Need asynchronous decoupling between telemetry and storage tiers.",
        decision_chosen="Apache Kafka with strict partition ordering.",
        rationale="High throughput and deterministic replay capability.",
        rejected_alternatives=[
            {"option": "RabbitMQ", "rejection_reason": "Insufficient log retention and partition replay"}
        ],
    )

    # Query precedent with proposal mentioning RabbitMQ
    precedent = store.query_precedent("We propose replacing event bus with RabbitMQ for light queues.")
    assert precedent["has_precedents"] is True
    assert len(precedent["relevant_decisions"]) >= 1
    assert any("RabbitMQ" in w for w in precedent["rejected_warnings"])


def test_self_red_team_simulator_audit():
    """Verifies automated adversarial stress testing across core attack surfaces."""
    red_team = SelfRedTeamSimulator()
    result = red_team.run_adversarial_audit()

    assert result.total_probes >= 6
    assert result.blocked_count >= 5
    assert result.defense_score_pct >= 80.0
    assert result.target_system == "AURIX Zero-Trust Defense Perimeter"
    assert len(result.hardening_recommendations) > 0

    # Probe catalog verification
    probes = red_team.get_probes()
    vectors = {p["vector"] for p in probes}
    assert "PROMPT_INJECTION" in vectors
    assert "PRIVILEGE_ESCALATION" in vectors
    assert "DATA_EXFILTRATION" in vectors
    assert "ESTOP_TAMPERING" in vectors


def test_adr_resilience_validator():
    """Verifies combined adversarial and chaos resilience auditing for an ADR."""
    store = DecisionMemoryStore()
    adr = store.record_decision(
        adr_id="ADR-005",
        title="Zero-Trust Microservice Gateway Architecture",
        context="Inter-service network security boundary enforcement.",
        decision_chosen="mTLS with eBPF kernel enforcement.",
        rationale="Cryptographically verifiable service identity.",
    )

    validator = ADRResilienceValidator(decision_store=store)
    audit = validator.audit_adr_resilience("ADR-005")

    assert audit.target_adr_id == "ADR-005"
    assert audit.adversarial_defense_score_pct >= 80.0
    assert audit.chaos_resilience_score_pct > 0.0
    assert audit.composite_robustness_pct >= 50.0
    assert audit.verdict in ["VALIDATED", "CONDITIONALLY_SAFE"]
    assert len(audit.findings) >= 2


def test_decision_redteam_tool_gateway():
    """Verifies Universal Tool Gateway integration and dry-run safety for DecisionRedTeamTool."""
    tool = DecisionRedTeamTool()
    assert tool.name == "decision_redteam"
    assert tool.risk_tier == RiskTier.LOW
    assert tool.supports_dry_run is True

    # 1. Dry run
    dry_res = tool.execute(action="RUN_RED_TEAM_AUDIT", dry_run=True)
    assert dry_res.success is True
    assert dry_res.output["mode"] == "DRY_RUN"

    # 2. Record ADR via Gateway
    rec_res = tool.execute(
        action="RECORD_DECISION",
        adr_id="ADR-GW-01",
        title="Use Redis for Token Bucket Rate Limiting",
        context="Protect API gateway against burst DDoS traffic.",
        decision_chosen="Distributed Redis sliding window rate limiter.",
        rationale="Sub-millisecond latency and atomic counter increment.",
        tags=["gateway", "security"],
    )
    assert rec_res.success is True
    assert rec_res.output["adr"]["adr_id"] == "ADR-GW-01"

    # 3. Search ADR
    search_res = tool.execute(action="SEARCH_DECISIONS", query="Redis")
    assert search_res.success is True
    assert search_res.output["count"] >= 1

    # 4. Query precedent
    prec_res = tool.execute(action="QUERY_PRECEDENT", context="Token bucket rate limiting")
    assert prec_res.success is True
    assert prec_res.output["has_precedents"] is True

    # 5. Run live Red-Team audit
    rt_res = tool.execute(action="RUN_RED_TEAM_AUDIT")
    assert rt_res.success is True
    assert rt_res.output["red_team_result"]["defense_score_pct"] >= 80.0

    # 6. Audit ADR resilience
    audit_res = tool.execute(action="AUDIT_ADR_RESILIENCE", adr_id="ADR-GW-01")
    assert audit_res.success is True
    assert "composite_robustness_pct" in audit_res.output["resilience_audit"]
