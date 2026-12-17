"""Unit tests for Milestone 44: Autonomous Model & Agent Continuous Self-Training Pipeline."""

import pytest

from aurix.training.self_play import (
    SelfPlayEngine,
    SyntheticTask,
    TaskDifficulty,
)
from aurix.training.verification_reward import (
    VerificationRewardGate,
)
from aurix.training.dataset_curator import (
    DatasetCurator,
    TrainingPairType,
)
from aurix.training.lora_engine import (
    AutonomousLoRAEngine,
    ModelTargetFamily,
)
from aurix.training.model_spawner import (
    TeacherStudentDistiller,
    TargetDeviceClass,
)
from aurix.training.evaluation_gatekeeper import (
    AntiForgettingGatekeeper,
)
from aurix.tools.training_tool import AurixTrainingTool
from aurix.tools.base import ToolRequest


def test_synthetic_self_play_and_candidate_generation():
    """Verifies synthetic challenge synthesis and multi-candidate self-play trajectories."""
    engine = SelfPlayEngine("test-self-play")
    task = engine.generate_synthetic_task(
        domain="CODE_SYNTHESIS",
        difficulty=TaskDifficulty.ADVANCED,
        topic="token_bucket_limiter",
    )

    assert task.task_id.startswith("task-code-")
    assert "token bucket limiter" in task.prompt
    assert "test_rate_limiter" in task.test_suite_code

    trajectories = engine.run_self_play_candidates(task, candidate_count=3)
    assert len(trajectories) == 3
    assert trajectories[0].task_id == task.task_id
    assert len(trajectories[0].reasoning_trace) > 0


def test_verification_reward_gate_scoring():
    """Verifies empirical code execution and ground-truth RL reward assignment."""
    engine = SelfPlayEngine("test-self-play")
    task = engine.generate_synthetic_task(domain="CODE_SYNTHESIS")
    trajectories = engine.run_self_play_candidates(task, candidate_count=3)

    gate = VerificationRewardGate("test-reward-gate")
    outcomes = gate.batch_evaluate(task, trajectories)

    assert len(outcomes) == 3
    # Candidate 0 contains correct deque sliding window logic
    assert outcomes[0].passed is True
    assert outcomes[0].reward_score == 1.0

    # Candidate 1 contains burst leak flaw
    assert outcomes[1].passed is False
    assert outcomes[1].reward_score < 0.0

    # Candidate 2 is unconditional
    assert outcomes[2].passed is False
    assert outcomes[2].reward_score == -1.0


def test_dataset_curator_sft_and_dpo_synthesis():
    """Verifies automatic extraction of verified SFT and DPO preference training pairs."""
    engine = SelfPlayEngine("test-self-play")
    task = engine.generate_synthetic_task(domain="CODE_SYNTHESIS")
    trajectories = engine.run_self_play_candidates(task, candidate_count=3)

    gate = VerificationRewardGate("test-reward-gate")
    outcomes = gate.batch_evaluate(task, trajectories)

    curator = DatasetCurator("test-curator")
    summary = curator.curate_datasets_from_evaluations(task, trajectories, outcomes)

    assert summary["new_sft_samples"] == 1
    assert summary["new_dpo_pairs"] >= 1

    manifest = curator.export_dataset_manifest()
    assert manifest["sft_samples_count"] == 1
    assert manifest["dpo_pairs_count"] >= 1
    assert manifest["dpo_pairs"][0]["reward_margin"] > 0


def test_lora_fine_tuning_and_weight_hot_swapping():
    """Verifies autonomous LoRA step updates, loss convergence, and zero-downtime hot-swapping."""
    lora = AutonomousLoRAEngine("test-lora")
    train_res = lora.train_lora_adapter(
        target_family=ModelTargetFamily.AURIX_VECTOR,
        training_samples=80,
        epochs=3,
        rank=16,
    )

    assert train_res["adapter_id"].startswith("lora-aurix_vector-")
    assert train_res["final_loss"] < train_res["initial_loss"]
    assert len(train_res["weights_checksum"]) == 64

    # Hot-swap adapter into active model family
    swap_res = lora.hot_swap_adapter(train_res["adapter_id"])
    assert swap_res["success"] is True
    assert swap_res["activated_adapter_id"] == train_res["adapter_id"]

    registry = lora.get_adapter_registry()
    assert registry["active_adapters"]["aurix_vector"] == train_res["adapter_id"]


def test_model_spawner_distillation_and_anti_forgetting_gate():
    """Verifies teacher-student distillation and anti-forgetting regression verification."""
    # Distillation
    distiller = TeacherStudentDistiller("test-spawner")
    dist_res = distiller.spawn_and_distill_student(
        teacher_model="AURIX_APEX",
        target_name="vector-micro-edge",
        device_class=TargetDeviceClass.EDGE_FLEET_NODE,
        target_params_m=1000.0,
    )

    assert dist_res["student_model_id"].startswith("student-vector-micro-edge-")
    assert "x" in dist_res["compression_ratio"]

    # Anti-forgetting Gate: Passing Candidate
    gatekeeper = AntiForgettingGatekeeper("test-gatekeeper")
    benchmarks_pass = {
        "CODE_SYNTHESIS": 96.0,
        "SYSTEMS_ARCHITECTURE": 91.0,
        "SCIENTIFIC_REASONING": 88.5,
        "MATHEMATICAL_PROOF": 89.0,
        "ADVERSARIAL_ROBUSTNESS": 94.0,
        "AUTONOMOUS_OPERATION": 92.0,
    }
    report_pass = gatekeeper.evaluate_checkpoint(
        checkpoint_id="chk-vector-01",
        target_family="AURIX_VECTOR",
        benchmark_results=benchmarks_pass,
    )
    assert report_pass.deployment_authorized is True
    assert report_pass.catastrophic_forgetting_detected is False
    assert report_pass.certificate_hash.startswith("CERT-GATE-")

    # Anti-forgetting Gate: Degraded Candidate (Math degraded below 95% baseline)
    benchmarks_fail = {
        "CODE_SYNTHESIS": 98.0,
        "SYSTEMS_ARCHITECTURE": 90.0,
        "SCIENTIFIC_REASONING": 88.0,
        "MATHEMATICAL_PROOF": 62.0,  # Severe catastrophic forgetting
        "ADVERSARIAL_ROBUSTNESS": 94.0,
        "AUTONOMOUS_OPERATION": 91.0,
    }
    report_fail = gatekeeper.evaluate_checkpoint(
        checkpoint_id="chk-vector-degraded",
        target_family="AURIX_VECTOR",
        benchmark_results=benchmarks_fail,
    )
    assert report_fail.deployment_authorized is False
    assert report_fail.catastrophic_forgetting_detected is True
    assert "Catastrophic forgetting detected" in report_fail.rejection_reason


def test_universal_tool_gateway_training_adapter():
    """Verifies Universal Tool Gateway execution for training_core adapter."""
    tool = AurixTrainingTool()

    # Dry-run
    dry_req = ToolRequest(tool_name="training_core", arguments={"action": "full_self_training_cycle"}, dry_run=True)
    dry_res = tool.execute(dry_req)
    assert dry_res.success is True
    assert dry_res.output["status"] == "DRY_RUN_PERMITTED"

    # End-to-end full training cycle
    cycle_req = ToolRequest(tool_name="training_core", arguments={"action": "full_self_training_cycle"})
    cycle_res = tool.execute(cycle_req)
    assert cycle_res.success is True
    assert cycle_res.output["status"] == "AUTONOMOUS_TRAINING_CYCLE_SUCCESS"
    assert cycle_res.output["deployment_authorized"] is True
    assert cycle_res.output["curated_sft"] >= 1
    assert cycle_res.output["curated_dpo"] >= 1
    assert cycle_res.output["weights_hot_swapped"] is True
