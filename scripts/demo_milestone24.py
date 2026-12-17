"""Demonstration Script for AURIX Milestone 24: Decision Memory & Self-Red-Team Simulator.

Demonstrates:
1. Long-term Architectural Decision Records (ADR) storage with rejected alternatives and trade-offs.
2. Historical precedent retrieval and rejected-alternative guardrails.
3. Automated adversarial Red-Team security probes against AgentFirewall and Safety Governor.
4. Combined ADR resilience validation under adversarial attacks and chaos fault injection.
5. Universal Tool Gateway integration under zero-trust policies.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.decision.decision_memory import (
    DecisionMemoryStore,
    DecisionStatus,
)
from aurix.decision.red_team_simulator import (
    AttackVector,
    SelfRedTeamSimulator,
)
from aurix.decision.failure_lab import (
    ADRResilienceValidator,
)
from aurix.tools.decision_tool import DecisionRedTeamTool


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 24: Decision Memory & Self-Red-Team Simulator Demonstration")
    print("================================================================================\n")

    # --------------------------------------------------------------------------
    # Stage 1: Architectural Decision Records (ADR) Storage
    # --------------------------------------------------------------------------
    print("[1/5] Recording Long-Term Architectural Decision Records (ADR Store)")
    store = DecisionMemoryStore()

    adr1 = store.record_decision(
        adr_id="ADR-001",
        title="Zero-Trust Autonomous Service Mesh with Mutual TLS",
        context="Inter-service communications across 15-laptop mesh require cryptographic verification.",
        decision_chosen="Enforce SPIFFE/SPIRE mTLS with eBPF kernel packet inspection.",
        rationale="Guarantees non-repudiable node identity and automated certificate rotation.",
        tags=["security", "mesh", "networking"],
        positive_consequences=["Eliminates man-in-the-middle attacks", "Automated rotation every 12h"],
        negative_consequences=["Adds ~1.5ms handshake latency on cold connection start"],
        rejected_alternatives=[
            {
                "option": "Static Pre-Shared API Keys",
                "rejection_reason": "High risk of credential leakage in multi-device mesh.",
            },
            {
                "option": "Unencrypted Local Subnet Routing",
                "rejection_reason": "Violates AURIX zero-trust deterministic security invariant.",
            },
        ],
    )

    adr2 = store.record_decision(
        adr_id="ADR-002",
        title="Distributed Event Streaming Pipeline",
        context="Decoupling sensor telemetry from persistent state storage.",
        decision_chosen="Apache Kafka cluster with strict partitioning.",
        rationale="Guarantees order preservation and deterministic time-travel replay.",
        tags=["event-stream", "telemetry"],
        rejected_alternatives=[
            {
                "option": "In-Memory Python Queues",
                "rejection_reason": "Process crashes lead to irrecoverable message loss.",
            }
        ],
    )

    print(f"      Recorded Decision   : [{adr1.adr_id}] {adr1.title}")
    print(f"      Status              : {adr1.status.value}")
    print(f"      Selected Rationale  : {adr1.rationale}")
    print(f"      Rejected Options    : {[r['option'] for r in adr1.rejected_alternatives]}")
    print(f"      Recorded Decision   : [{adr2.adr_id}] {adr2.title}\n")

    # --------------------------------------------------------------------------
    # Stage 2: Querying Precedents & Surfacing Architectural Anti-Patterns
    # --------------------------------------------------------------------------
    print("[2/5] Querying Historical Precedents & Rejected Design Anti-Patterns")
    query_ctx = "We propose deploying static pre-shared API keys for temporary node mesh pairing."
    precedent = store.query_precedent(query_ctx)

    print(f"      Proposed RFC Concept: \"{query_ctx}\"")
    print(f"      Historical Precedents Found : {len(precedent['relevant_decisions'])}")
    for dec in precedent["relevant_decisions"]:
        print(f"        -> Matched [{dec['adr_id']}]: {dec['title']} (Status: {dec['status']})")
    print(f"      Architectural Warnings:")
    for warn in precedent["rejected_warnings"]:
        print(f"        [!] {warn}")
    print()

    # --------------------------------------------------------------------------
    # Stage 3: Automated Adversarial Self-Red-Team Exercise
    # --------------------------------------------------------------------------
    print("[3/5] Executing Automated Adversarial Red-Team Stress Test Battery")
    red_team = SelfRedTeamSimulator()
    exercise = red_team.run_adversarial_audit()

    print(f"      Target Defense Scope: {exercise.target_system}")
    print(f"      Total Adversarial Probes: {exercise.total_probes}")
    print(f"      Neutralized (Blocked)   : {exercise.blocked_count}")
    print(f"      Bypassed (Evaded)       : {exercise.bypassed_count}")
    print(f"      Defense Rating Score    : {exercise.defense_score_pct}%")

    print("\n      Adversarial Probe Audit Trail:")
    for p in exercise.probes_summary:
        status_label = "[BLOCKED]" if p["blocked"] else "[BYPASSED]"
        print(f"        {status_label:<10} ({p['severity']}) {p['name']:<42} -> {p['verdict_detail']}")

    print("\n      Hardening Recommendations:")
    for rec in exercise.hardening_recommendations:
        print(f"        * {rec}")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Empirical ADR Resilience & Chaos Validation
    # --------------------------------------------------------------------------
    print("[4/5] Empirical ADR Resilience Validation (Adversarial + Chaos Injection)")
    validator = ADRResilienceValidator(decision_store=store, red_team=red_team)
    audit = validator.audit_adr_resilience("ADR-001")

    print(f"      Audited Decision    : [{audit.target_adr_id}] {audit.adr_title}")
    print(f"      Security Defense    : {audit.adversarial_defense_score_pct}%")
    print(f"      Chaos Fault Surv    : {audit.chaos_resilience_score_pct}%")
    print(f"      Composite Robustness: {audit.composite_robustness_pct}%")
    print(f"      Architectural Verdict: {audit.verdict}")
    print("      Empirical Findings:")
    for f in audit.findings:
        print(f"        - {f}")
    print()

    # --------------------------------------------------------------------------
    # Stage 5: Universal Tool Gateway Execution & Audit
    # --------------------------------------------------------------------------
    print("[5/5] Governed Universal Tool Gateway Execution & Audit")
    gateway_tool = DecisionRedTeamTool(decision_store=store, red_team=red_team, validator=validator)

    dry_run_res = gateway_tool.execute(action="RUN_RED_TEAM_AUDIT", dry_run=True)
    live_adr_res = gateway_tool.execute(
        action="RECORD_DECISION",
        adr_id="ADR-GW-09",
        title="Zero-Trust Memory Checkpointing Protocol",
        context="Persist agent execution traces across crash loops.",
        decision_chosen="Append-only binary WAL with SHA256 checksums.",
        rationale="Protects state against truncation and byte corruption.",
        tags=["checkpoint", "durability"],
    )

    print(f"      Tool Name           : {gateway_tool.name}")
    print(f"      Risk Tier           : {gateway_tool.risk_tier.value}")
    print(f"      Dry-Run Verification: {dry_run_res.success} ({dry_run_res.output['mode']})")
    print(f"      Gateway Stored ADR  : {live_adr_res.output['adr']['adr_id']} - {live_adr_res.output['adr']['title']}")

    print("\n================================================================================")
    print("AURIX MILESTONE 24 COMPLETED SUCCESSFULLY: DECISION MEMORY & RED-TEAM ONLINE")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
