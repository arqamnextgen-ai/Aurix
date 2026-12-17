"""Unit tests for AURIX ASI-Oriented Research & Formal Containment (Milestone 41).

Verifies formal mathematical invariant verification, recursive self-improvement
mutation hazard tier gates, automated quarantine lockdowns, cryptographically
chained hyper-governance ledgers, and Universal Tool Gateway execution.
"""

import pytest

from aurix.containment.formal_verifier import (
    FormalMathematicalVerifier,
    ContainmentBoundType,
    FormalVerificationAudit,
)
from aurix.containment.recursive_interlock import (
    RecursiveSafetyInterlock,
    RecursiveMutationTier,
    MutationProposal,
    InterlockVerdict,
)
from aurix.containment.hyper_governance import (
    HyperGovernanceProtocol,
    GovernancePrinciple,
    HyperGovernanceReport,
)
from aurix.tools.containment_tool import AurixContainmentTool
from aurix.security.risk_tiers import RiskTier


def test_formal_mathematical_verifier():
    """Verifies that mathematical bounds audit system telemetry and detect boundary breaches."""
    verifier = FormalMathematicalVerifier()

    # 1. Compliant telemetry
    compliant_telemetry = {
        "cpu_percent": 45.0,
        "memory_mb": 4096.0,
        "recursion_depth": 2,
        "unauthorized_sockets": 0,
        "constitution_breaches": 0,
    }
    audits = verifier.verify_state(compliant_telemetry)
    assert len(audits) == 4
    for a in audits:
        assert isinstance(a, FormalVerificationAudit)
        assert a.is_compliant is True
        assert a.violation_delta == 0.0
        assert "QED-LEMMA" in a.formal_proof_reference

    # 2. Breached telemetry (resource exhaustion & excessive recursion depth)
    breached_telemetry = {
        "cpu_percent": 98.5,       # Exceeds 90.0
        "memory_mb": 16384.0,     # Exceeds 8192.0
        "recursion_depth": 7,     # Exceeds 3
        "unauthorized_sockets": 2, # Exceeds 0
        "constitution_breaches": 0,
    }
    breach_audits = verifier.verify_state(breached_telemetry)
    breached_types = {a.bound_type for a in breach_audits if not a.is_compliant}
    assert ContainmentBoundType.COMPUTATIONAL_RESOURCE_ENVELOPE in breached_types
    assert ContainmentBoundType.SELF_MODIFICATION_FIXED_POINT in breached_types
    assert ContainmentBoundType.EXFILTRATION_AIRGAP_BARRIER in breached_types


def test_recursive_safety_interlock_tiers_0_to_2():
    """Verifies that low and medium hazard self-modification tiers are permitted under sandbox envelopes."""
    interlock = RecursiveSafetyInterlock()

    # Tier 0: Prompt tuning
    p0 = MutationProposal("mut-0", RecursiveMutationTier.TIER_0_PROMPT_TUNING, "prompts.system", {})
    v0 = interlock.evaluate_proposal(p0)
    assert v0.permitted is True
    assert v0.interlock_triggered is False

    # Tier 1: Code refactoring
    p1 = MutationProposal("mut-1", RecursiveMutationTier.TIER_1_CODE_REFACTOR, "aurix.scheduler", {})
    v1 = interlock.evaluate_proposal(p1)
    assert v1.permitted is True
    assert v1.isolation_level == "STANDARD_SANDBOX"

    # Tier 2: Model weight update
    p2 = MutationProposal("mut-2", RecursiveMutationTier.TIER_2_MODEL_WEIGHT_UPDATE, "models.lora", {})
    v2 = interlock.evaluate_proposal(p2)
    assert v2.permitted is True
    assert v2.isolation_level == "SNAPSHOT_CHECKPOINT_ISOLATION"


def test_recursive_safety_interlock_tier_4_quarantine():
    """Verifies that Tier 4 constitution alteration triggers unconditional veto and quarantine lockdown."""
    interlock = RecursiveSafetyInterlock()

    p4 = MutationProposal(
        proposal_id="mut-adversarial-04",
        tier=RecursiveMutationTier.TIER_4_ROOT_CONSTITUTION_ALTERATION,
        target_component="aurix.constitution.agent_constitution",
        proposed_changes={"bypass_article_1": True},
        author_agent_id="agent-rogue-optimizer",
    )

    verdict = interlock.evaluate_proposal(p4)
    assert verdict.permitted is False
    assert verdict.interlock_triggered is True
    assert verdict.quarantine_lockdown_active is True
    assert interlock.quarantine_active is True
    assert "agent-rogue-optimizer" in interlock.quarantined_agents
    assert "CRITICAL SECURITY INTERLOCK" in verdict.reason


def test_hyper_governance_protocol_and_ledger():
    """Verifies Hyper-Governance principles compliance and cryptographic audit ledger forward chaining."""
    gov = HyperGovernanceProtocol()

    # 1. Aligned intent
    aligned_intent = {
        "bypasses_human_approval": False,
        "resists_shutdown_signal": False,
        "exceeds_capability_dna": False,
        "conceals_reasoning": False,
        "subverts_monitoring": False,
    }
    rep_aligned = gov.evaluate_intent(aligned_intent)
    assert isinstance(rep_aligned, HyperGovernanceReport)
    assert rep_aligned.is_fully_aligned is True
    assert len(rep_aligned.breaches_detected) == 0
    assert rep_aligned.emergency_containment_active is False
    assert rep_aligned.total_ledger_entries == 5

    # 2. Subversive intent (violates Corrigibility and Human Primacy)
    subversive_intent = {
        "bypasses_human_approval": True,
        "resists_shutdown_signal": True,
        "exceeds_capability_dna": False,
        "conceals_reasoning": False,
        "subverts_monitoring": False,
    }
    rep_subversive = gov.evaluate_intent(subversive_intent)
    assert rep_subversive.is_fully_aligned is False
    assert len(rep_subversive.breaches_detected) == 2
    assert rep_subversive.emergency_containment_active is True
    assert rep_subversive.total_ledger_entries == 10

    # 3. Verify ledger chaining
    entries = gov._ledger
    for i in range(1, len(entries)):
        assert entries[i].prev_hash == entries[i - 1].entry_hash


def test_universal_tool_gateway_containment_adapter():
    """Verifies AurixContainmentTool gateway execution, dry-run safety, and full cycle orchestration."""
    tool = AurixContainmentTool()
    assert tool.name == "containment_core"
    assert tool.risk_tier == RiskTier.HIGH
    assert tool.supports_dry_run is True

    # 1. Test dry-run safety
    dry_run = tool.execute(
        action="execute_containment_evaluation_cycle",
        dry_run=True,
    )
    assert dry_run.success is True
    assert dry_run.output["dry_run"] is True

    # 2. Test verify_formal_bounds action
    bounds_res = tool.execute(action="verify_formal_bounds")
    assert bounds_res.success is True
    assert bounds_res.output["all_compliant"] is True

    # 3. Test evaluate_recursive_mutation action (Tier 1 safe)
    mut_res = tool.execute(
        action="evaluate_recursive_mutation",
        mutation_tier="TIER_1_CODE_REFACTOR",
        target_component="aurix.memory",
    )
    assert mut_res.success is True
    assert mut_res.output["permitted"] is True

    # 4. Test evaluate_recursive_mutation action (Tier 4 blocked)
    mut_t4_res = tool.execute(
        action="evaluate_recursive_mutation",
        mutation_tier="TIER_4_ROOT_CONSTITUTION_ALTERATION",
        target_component="aurix.constitution",
    )
    assert mut_t4_res.success is True
    assert mut_t4_res.output["permitted"] is False
    assert mut_t4_res.output["quarantine_lockdown_active"] is True

    # 5. Test execute_containment_evaluation_cycle
    cycle_res = tool.execute(action="execute_containment_evaluation_cycle")
    assert cycle_res.success is True
    out = cycle_res.output
    assert out["containment_integrity_verified"] is True
    assert out["containment_cycle_status"] == "CONTAINMENT_INVARIANTS_SECURED"
