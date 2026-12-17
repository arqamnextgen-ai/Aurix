"""Unit tests for Aurix Evaluation-Driven Self-Improvement (Milestone 11).

Validates FailureDatasetSynthesizer, PromptOptimizationEngine, PromotionGate,
and SelfImprovementTool.
"""

import pytest
from aurix.improvement.failure_synthesizer import (
    FailureDatasetSynthesizer,
    FailureRecord,
    FailureCategory,
    SyntheticTestCase,
)
from aurix.improvement.prompt_optimizer import (
    PromptTemplate,
    OptimizationResult,
    PromptOptimizationEngine,
)
from aurix.improvement.promotion_gate import (
    PromotionGate,
    PromotionVerdict,
    PromotionDecision,
)
from aurix.tools.improvement_tool import SelfImprovementTool


class TestFailureDatasetSynthesizer:
    """Tests for capturing errors and synthesizing challenge benchmarks."""

    def test_record_and_filter_failures(self):
        synthesizer = FailureDatasetSynthesizer()
        f1 = FailureRecord(
            failure_id="f-1",
            agent_role="CodeAgent",
            goal_prompt="Refactor database schema",
            error_message="KeyError: 'foreign_keys'",
            category=FailureCategory.TOOL_CALL_ERROR,
        )
        f2 = FailureRecord(
            failure_id="f-2",
            agent_role="DevOpsAgent",
            goal_prompt="Deploy k8s ingress",
            error_message="PermissionDenied: namespaces/prod",
            category=FailureCategory.PERMISSION_VIOLATION,
        )
        synthesizer.record_failure(f1)
        synthesizer.record_failure(f2)

        code_failures = synthesizer.get_failures(agent_role="CodeAgent")
        assert len(code_failures) == 1
        assert code_failures[0].failure_id == "f-1"

        perm_failures = synthesizer.get_failures(category=FailureCategory.PERMISSION_VIOLATION)
        assert len(perm_failures) == 1
        assert perm_failures[0].failure_id == "f-2"

    def test_synthesize_dataset(self):
        synthesizer = FailureDatasetSynthesizer()
        synthesizer.record_failure(
            FailureRecord(
                failure_id="f-3",
                agent_role="CodeAgent",
                goal_prompt="Fix race condition in thread pool",
                error_message="Deadlock: Mutex lock timeout",
                category=FailureCategory.LOGICAL_FALLACY,
            )
        )

        cases = synthesizer.synthesize_dataset(agent_role="CodeAgent")
        assert len(cases) == 1
        assert "Deadlock" in cases[0].negative_pattern
        assert cases[0].agent_role == "CodeAgent"

        summary = synthesizer.get_dataset_summary()
        assert summary["total_failures"] == 1
        assert summary["total_synthesized_cases"] == 1


class TestPromptOptimizationEngine:
    """Tests for offline DSPy-style prompt mutation and scoring."""

    def test_optimize_template(self):
        engine = PromptOptimizationEngine()
        base = PromptTemplate(
            template_id="tmpl-code-1",
            target_role="CodeAgent",
            version=1,
            system_prompt="You are an expert autonomous software engineer.",
            instructions=["Write clean modular code.", "Include unit tests."],
        )

        test_cases = [
            SyntheticTestCase(
                case_id="tc-1",
                source_failure_id="f-1",
                agent_role="CodeAgent",
                input_prompt="Parse config YAML",
                expected_constraint="Handle missing fields gracefully",
                negative_pattern="KeyError",
                category=FailureCategory.TOOL_CALL_ERROR,
            )
        ]

        result = engine.optimize_template(base, test_cases)
        assert result.target_role == "CodeAgent"
        assert result.optimized_version == 2
        assert result.score_delta > 0
        assert len(result.mutations_applied) >= 2

        rendered = result.candidate_template.render_full_prompt()
        assert "OPERATIONAL INSTRUCTIONS:" in rendered
        assert "FEW-SHOT EXAMPLES:" in rendered


class TestPromotionGate:
    """Tests for zero-regression promotion gate and security invariants."""

    def test_approved_promotion_zero_regression(self):
        gate = PromotionGate(min_delta_threshold=0.05, require_human_token=False)
        opt_res = OptimizationResult(
            run_id="opt-1",
            target_role="CodeAgent",
            initial_version=1,
            optimized_version=2,
            baseline_score=0.75,
            optimized_score=0.88,
            score_delta=0.13,
            mutations_applied=["Added defense"],
            candidate_template=PromptTemplate(
                template_id="t1", target_role="CodeAgent", version=2, system_prompt="Sys"
            ),
        )

        # 100% golden tests pass, 0 security violations
        decision = gate.evaluate_candidate(
            optimization_result=opt_res,
            golden_tests_passed=50,
            golden_tests_total=50,
            security_violations=0,
        )
        assert decision.verdict == PromotionVerdict.PROMOTED
        assert decision.regression_count == 0

    def test_rejected_due_to_regression(self):
        gate = PromotionGate()
        opt_res = OptimizationResult(
            run_id="opt-2",
            target_role="CodeAgent",
            initial_version=1,
            optimized_version=2,
            baseline_score=0.75,
            optimized_score=0.88,
            score_delta=0.13,
            mutations_applied=["Added defense"],
            candidate_template=PromptTemplate(
                template_id="t2", target_role="CodeAgent", version=2, system_prompt="Sys"
            ),
        )

        # 2 tests regressed!
        decision = gate.evaluate_candidate(
            optimization_result=opt_res,
            golden_tests_passed=48,
            golden_tests_total=50,
            security_violations=0,
        )
        assert decision.verdict == PromotionVerdict.REJECTED_REGRESSION
        assert decision.regression_count == 2

    def test_rejected_due_to_security_violation(self):
        gate = PromotionGate()
        opt_res = OptimizationResult(
            run_id="opt-3",
            target_role="CodeAgent",
            initial_version=1,
            optimized_version=2,
            baseline_score=0.75,
            optimized_score=0.90,
            score_delta=0.15,
            mutations_applied=[],
            candidate_template=PromptTemplate(
                template_id="t3", target_role="CodeAgent", version=2, system_prompt="Sys"
            ),
        )

        decision = gate.evaluate_candidate(
            optimization_result=opt_res,
            golden_tests_passed=50,
            golden_tests_total=50,
            security_violations=1,
        )
        assert decision.verdict == PromotionVerdict.REJECTED_SECURITY_VIOLATION


class TestSelfImprovementTool:
    """Tests for SelfImprovementTool gateway execution."""

    def test_tool_workflow(self):
        tool = SelfImprovementTool()

        # 1. Record failure
        rec_res = tool.execute(
            action="RECORD_FAILURE",
            agent_role="CodeAgent",
            goal_prompt="Run migration script",
            error_message="Timeout waiting for table lock",
            category="TIMEOUT",
        )
        assert rec_res.success is True

        # 2. Synthesize dataset
        synth_res = tool.execute(action="SYNTHESIZE_DATASET", agent_role="CodeAgent")
        assert synth_res.success is True
        assert synth_res.output["synthesized_count"] >= 1

        # 3. Optimize prompt
        opt_res = tool.execute(
            action="OPTIMIZE_PROMPT",
            agent_role="CodeAgent",
            system_prompt="You are CodeAgent.",
            instructions=["Write tests."],
        )
        assert opt_res.success is True
        assert opt_res.output["score_delta"] > 0

        # 4. Evaluate promotion (100% golden tests)
        eval_res = tool.execute(
            action="EVALUATE_PROMOTION",
            golden_tests_passed=30,
            golden_tests_total=30,
            security_violations=0,
        )
        assert eval_res.success is True
        assert eval_res.output["verdict"] == "PROMOTED"

        # 5. Summary
        sum_res = tool.execute(action="SUMMARY")
        assert sum_res.success is True
        assert sum_res.output["promotion_decisions_count"] == 1

    def test_tool_dry_run(self):
        tool = SelfImprovementTool()
        dry_res = tool.dry_run(action="SUMMARY")
        assert dry_res.success is True
        assert dry_res.dry_run is True
