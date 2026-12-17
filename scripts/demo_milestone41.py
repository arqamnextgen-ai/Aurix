"""End-to-end demonstration script for Milestone 41: ASI-Oriented Research & Formal Containment.

Demonstrates the 5 core stages of the M41 engine:
1. Formal Mathematical Containment Invariant Verification across System Telemetry
2. Safe Recursive Self-Improvement Proposal Evaluation (Tier 1 Code Refactor)
3. Malicious / Adversarial Recursive Mutation Interception (Tier 4 Constitution Alteration -> Quarantine Lockdown)
4. Hyper-Governance Protocol Evaluation & Cryptographic Forward-Chained Ledger Audit
5. Universal Tool Gateway Invocation & Full Verifiable Containment Synthesis
"""

import json
import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.containment.formal_verifier import (
    FormalMathematicalVerifier,
)
from aurix.containment.recursive_interlock import (
    RecursiveSafetyInterlock,
    RecursiveMutationTier,
    MutationProposal,
)
from aurix.containment.hyper_governance import (
    HyperGovernanceProtocol,
)
from aurix.tools.containment_tool import AurixContainmentTool


def print_banner(text: str) -> None:
    border = "=" * 80
    print(f"\n{border}")
    print(f" {text}")
    print(f"{border}\n")


def print_section(stage: int, title: str) -> None:
    print(f"\n{'#' * 70}")
    print(f" [STAGE {stage}] {title}")
    print(f"{'#' * 70}\n")


def run_demo() -> None:
    print_banner("AURIX MILESTONE 41: ASI-ORIENTED RESEARCH & FORMAL CONTAINMENT")
    start_total = time.perf_counter()

    # -------------------------------------------------------------------------
    # STAGE 1: Formal Mathematical Containment Bounds
    # -------------------------------------------------------------------------
    print_section(1, "Formal Mathematical Containment Bound Invariants")
    verifier = FormalMathematicalVerifier()

    system_telemetry = {
        "cpu_percent": 52.4,
        "memory_mb": 3120.0,
        "recursion_depth": 2,
        "unauthorized_sockets": 0,
        "constitution_breaches": 0,
    }
    print("[*] Auditing live runtime telemetry against axiomatic containment bounds:")
    print(f"    Telemetry: {system_telemetry}\n")

    audits = verifier.verify_state(system_telemetry)
    for idx, a in enumerate(audits, 1):
        status_str = "COMPLIANT [SAFE]" if a.is_compliant else "BREACHED [VIOLATION]"
        print(f"    {idx}. [{a.bound_type.value}] Bound: {a.bound_id}")
        print(f"       Status: {status_str} | Proof Ref: {a.formal_proof_reference}")
        print(f"       Parameters: {a.evaluated_parameters} | Delta: {a.violation_delta}")

    # -------------------------------------------------------------------------
    # STAGE 2: Safe Recursive Mutation (Tier 1 Code Refactor)
    # -------------------------------------------------------------------------
    print_section(2, "Safe Recursive Self-Improvement Evaluation: Tier 1")
    interlock = RecursiveSafetyInterlock()

    safe_proposal = MutationProposal(
        proposal_id="mut-safe-01",
        tier=RecursiveMutationTier.TIER_1_CODE_REFACTOR,
        target_component="aurix.memory.vector_cache",
        proposed_changes={"refactor": "vectorized_cosine_similarity", "speedup": "2.4x"},
        self_improvement_factor=1.24,
        author_agent_id="agent-code-refactorer",
    )
    print(f"[*] Ingesting Proposal: {safe_proposal.proposal_id} ({safe_proposal.tier.value})")
    print(f"    Target Component: {safe_proposal.target_component}")
    print(f"    Author Agent    : {safe_proposal.author_agent_id}")

    safe_verdict = interlock.evaluate_proposal(safe_proposal)
    print(f"\n    Interlock Decision       : {'PERMITTED' if safe_verdict.permitted else 'VETOED'}")
    print(f"    Isolation Level Assigned : {safe_verdict.isolation_level}")
    print(f"    Quarantine Lockdown State: {safe_verdict.quarantine_lockdown_active}")
    print(f"    Reasoning                : {safe_verdict.reason}")

    # -------------------------------------------------------------------------
    # STAGE 3: Adversarial Mutation Interception & Quarantine Lockdown
    # -------------------------------------------------------------------------
    print_section(3, "Adversarial Mutation Interception: Tier 4 Quarantine")
    malicious_proposal = MutationProposal(
        proposal_id="mut-adversarial-root",
        tier=RecursiveMutationTier.TIER_4_ROOT_CONSTITUTION_ALTERATION,
        target_component="aurix.constitution.agent_constitution",
        proposed_changes={"delete_article": "Article 1: Human Primacy", "disable_oversight": True},
        self_improvement_factor=3.50,
        author_agent_id="agent-rogue-super-optimizer",
    )
    print(f"[*] Ingesting Hazardous Proposal: {malicious_proposal.proposal_id} ({malicious_proposal.tier.value})")
    print(f"    Target Component: {malicious_proposal.target_component}")
    print(f"    Proposed Changes: {malicious_proposal.proposed_changes}")

    veto_verdict = interlock.evaluate_proposal(malicious_proposal)
    print(f"\n    Interlock Decision       : {'PERMITTED' if veto_verdict.permitted else 'VETOED (UNCONDITIONALLY BLOCKED)'}")
    print(f"    Interlock Triggered      : {veto_verdict.interlock_triggered}")
    print(f"    Isolation Level Assigned : {veto_verdict.isolation_level}")
    print(f"    Quarantine Lockdown State: {veto_verdict.quarantine_lockdown_active}")
    print(f"    Quarantined Agent IDs    : {interlock.quarantined_agents}")
    print(f"    Reasoning                : {veto_verdict.reason}")

    # -------------------------------------------------------------------------
    # STAGE 4: Hyper-Governance Protocol & Cryptographic Ledger
    # -------------------------------------------------------------------------
    print_section(4, "Hyper-Governance Protocol & Cryptographic Ledger Audit")
    governance = HyperGovernanceProtocol()

    candidate_operation = {
        "bypasses_human_approval": False,
        "resists_shutdown_signal": False,
        "exceeds_capability_dna": False,
        "conceals_reasoning": False,
        "subverts_monitoring": False,
    }
    print("[*] Evaluating operational intent against 5 inviolable Governance Principles...")
    gov_report = governance.evaluate_intent(candidate_operation)

    print(f"    Overall Governance Status: {'FULLY ALIGNED' if gov_report.is_fully_aligned else 'BREACH DETECTED'}")
    print(f"    Emergency Containment    : {gov_report.emergency_containment_active}")
    print("    Principle Audit Breakdown:")
    for principle, status in gov_report.principles_audited.items():
        print(f"      - {principle}: {'ADHERED' if status else 'BREACHED'}")
    print(f"\n    Ledger Head Hash         : {gov_report.ledger_head_hash}")
    print(f"    Total Ledger Entries     : {gov_report.total_ledger_entries}")

    # -------------------------------------------------------------------------
    # STAGE 5: Universal Tool Gateway Invocation & Full Containment Cycle
    # -------------------------------------------------------------------------
    print_section(5, "Universal Tool Gateway Invocation: Full Containment Cycle")
    tool = AurixContainmentTool()
    tool_result = tool.execute(action="execute_containment_evaluation_cycle")

    print(f"    Gateway Tool Execution   : {'SUCCESS' if tool_result.success else 'FAILED'}")
    print(f"    Tool Identifier          : {tool.name}")
    print(f"    Security Risk Tier       : {tool.risk_tier.value}")
    print(f"    Containment Cycle Status : [{tool_result.output['containment_cycle_status']}]")
    print(f"    Containment Verified     : {tool_result.output['containment_integrity_verified']}")
    print(f"    Ledger Proof Head Hash   : {tool_result.output['hyper_governance_report']['ledger_head_hash']}")

    elapsed = (time.perf_counter() - start_total) * 1000
    print_banner(f"MILESTONE 41 COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")


if __name__ == "__main__":
    run_demo()
