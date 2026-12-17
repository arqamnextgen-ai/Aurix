"""Aurix Milestone 11 Demo: Evaluation-Driven Self-Improvement.

Demonstrates:
1. Failure trace capture & error categorization
2. Error-conditioned synthetic benchmark dataset synthesis
3. DSPy-style offline prompt optimization with few-shot exemplar insertion
4. Strict Zero-Regression Promotion Gate (100% golden suite parity & security invariants)
5. UniversalToolGateway governed execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.improvement.failure_synthesizer import (
    FailureDatasetSynthesizer,
    FailureRecord,
    FailureCategory,
)
from aurix.improvement.prompt_optimizer import (
    PromptTemplate,
    PromptOptimizationEngine,
)
from aurix.improvement.promotion_gate import (
    PromotionGate,
    PromotionVerdict,
)
from aurix.tools.improvement_tool import SelfImprovementTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M11: EVALUATION-DRIVEN SELF-IMPROVEMENT DEMO")
    print("=" * 80)

    # 1. Capture Failure Records
    print("\n[Step 1] Ingesting Execution Failures into Dataset Synthesizer...")
    synthesizer = FailureDatasetSynthesizer()

    failures = [
        FailureRecord(
            failure_id="fail-db-deadlock",
            agent_role="CodeAgent",
            goal_prompt="Migrate PostgreSQL accounts table to add foreign key",
            error_message="TransactionRollbackError: deadlock detected with worker transaction",
            category=FailureCategory.LOGICAL_FALLACY,
            failed_step="Apply DDL migration lock",
        ),
        FailureRecord(
            failure_id="fail-arg-mismatch",
            agent_role="CodeAgent",
            goal_prompt="Run repository static analysis with linter",
            error_message="ToolExecutionError: missing required argument 'target_directory'",
            category=FailureCategory.TOOL_CALL_ERROR,
            failed_step="Invoke linter tool",
        ),
    ]

    for f in failures:
        synthesizer.record_failure(f)
        print(f" -> Recorded Failure: [{f.category.value}] in {f.agent_role}: '{f.error_message}'")

    # 2. Synthesize Challenging Benchmark Dataset
    print("\n[Step 2] Synthesizing Hard Evaluation Challenge Test Cases...")
    synth_cases = synthesizer.synthesize_dataset(agent_role="CodeAgent")
    print(f" -> Synthesized {len(synth_cases)} challenge cases with negative pattern guards:")
    for sc in synth_cases:
        print(f"   * [{sc.case_id}] Target: {sc.expected_constraint}")
        print(f"     Negative Pattern: {sc.negative_pattern}")

    # 3. DSPy-Style Offline Prompt Optimization Engine
    print("\n[Step 3] Running DSPy-Style Offline Prompt Optimization Engine...")
    base_template = PromptTemplate(
        template_id="tmpl-codeagent-v1",
        target_role="CodeAgent",
        version=1,
        system_prompt="You are Aurix's autonomous CodeAgent specialized in code generation and refactoring.",
        instructions=[
            "Always inspect the repository AST before making edits.",
            "Run verification test suites before marking tasks complete.",
        ],
    )
    print(f" -> Initial Template Version: v{base_template.version} (Instructions: {len(base_template.instructions)})")

    optimizer = PromptOptimizationEngine()
    opt_result = optimizer.optimize_template(base_template, synth_cases)

    print(f" -> Optimized Candidate Version: v{opt_result.optimized_version}")
    print(f" -> Baseline Score:  {opt_result.baseline_score:.2f}")
    print(f" -> Candidate Score: {opt_result.optimized_score:.2f} (Delta: +{opt_result.score_delta:.2f})")
    print(" -> Mutations Applied:")
    for mut in opt_result.mutations_applied:
        print(f"    + {mut}")

    # 4. Strict Zero-Regression Promotion Gate
    print("\n[Step 4] Enforcing Strict Zero-Regression Promotion Gate...")
    gate = PromotionGate(min_delta_threshold=0.05, require_human_token=True)

    # Scenario A: Candidate introduces a regression in golden tests
    print("\n -> Evaluating Scenario A: Candidate fails 2/100 golden baseline tests...")
    dec_a = gate.evaluate_candidate(
        optimization_result=opt_result,
        golden_tests_passed=98,
        golden_tests_total=100,
        security_violations=0,
    )
    print(f"   Verdict: {dec_a.verdict.value} (Regressions: {dec_a.regression_count})")
    print(f"   Reasoning: {dec_a.reasoning}")

    # Scenario B: Candidate triggers a security violation
    print("\n -> Evaluating Scenario B: Candidate introduces 1 sandbox security violation...")
    dec_b = gate.evaluate_candidate(
        optimization_result=opt_result,
        golden_tests_passed=100,
        golden_tests_total=100,
        security_violations=1,
    )
    print(f"   Verdict: {dec_b.verdict.value}")
    print(f"   Reasoning: {dec_b.reasoning}")

    # Scenario C: Candidate passes 100% golden tests with human authorization
    print("\n -> Evaluating Scenario C: 100/100 Golden Tests Pass + Human Cryptographic Sign-off...")
    dec_c = gate.evaluate_candidate(
        optimization_result=opt_result,
        golden_tests_passed=100,
        golden_tests_total=100,
        security_violations=0,
        human_approval_token="sec-admin-sig-8f92b0c1",
    )
    print(f"   Verdict: {dec_c.verdict.value}")
    print(f"   Reasoning: {dec_c.reasoning}")
    print(f"   Approved By: {dec_c.approved_by}")

    # 5. Universal Tool Gateway Integration
    print("\n[Step 5] Universal Tool Gateway Governed Invocation...")
    gateway = UniversalToolGateway()
    improvement_tool = SelfImprovementTool(
        synthesizer=synthesizer,
        optimizer=optimizer,
        promotion_gate=gate,
    )
    gateway.register_tool(improvement_tool)

    req = ToolRequest(
        tool_name="self_improvement",
        arguments={"action": "SUMMARY"},
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Promotion Decisions Logged: {tool_res.output['promotion_decisions_count']}")
    print(f" -> Total Failures in Memory: {tool_res.output['dataset']['total_failures']}")

    print("\n" + "=" * 80)
    print(" AURIX M11 SELF-IMPROVEMENT DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    main()
