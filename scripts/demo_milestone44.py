#!/usr/bin/env python3
"""Milestone 44 Demonstration Script: Autonomous Model & Agent Continuous Self-Training Pipeline.

Demonstrates synthetic task self-play, ground-truth reward evaluation, autonomous DPO/SFT curation,
LoRA gradient step fine-tuning, runtime weight hot-swapping, student model distillation,
and anti-forgetting benchmark verification without manual human prompting.
"""

from __future__ import annotations

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.training.self_play import SelfPlayEngine, TaskDifficulty
from aurix.training.verification_reward import VerificationRewardGate
from aurix.training.dataset_curator import DatasetCurator
from aurix.training.lora_engine import AutonomousLoRAEngine, ModelTargetFamily
from aurix.training.model_spawner import TeacherStudentDistiller, TargetDeviceClass
from aurix.training.evaluation_gatekeeper import AntiForgettingGatekeeper
from aurix.tools.training_tool import AurixTrainingTool
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    start_time = time.perf_counter()
    print("\n" + "=" * 80)
    print(" AURIX MILESTONE 44: AUTONOMOUS MODEL & AGENT SELF-TRAINING PIPELINE")
    print("=" * 80 + "\n")

    # STAGE 1: Synthetic Self-Play & Task Synthesis
    print("#" * 70)
    print(" [STAGE 1] Autonomous Synthetic Self-Play & Task Generation")
    print("#" * 70 + "\n")

    engine = SelfPlayEngine("planetary-self-play-01")
    task = engine.generate_synthetic_task(
        domain="CODE_SYNTHESIS",
        difficulty=TaskDifficulty.ADVANCED,
        topic="sliding_window_rate_limiter",
    )
    print(f"[*] Synthesized Task : {task.task_id} | Domain: {task.domain} | Difficulty: {task.difficulty.value}")
    print(f"    - Task Directive : {task.prompt[:90]}...")
    print(f"    - Running 3 Agent Self-Play Candidate Trajectories...")

    trajectories = engine.run_self_play_candidates(task, candidate_count=3)
    for idx, traj in enumerate(trajectories):
        print(f"      [Candidate {idx + 1}] ID: {traj.trajectory_id} | Steps: {len(traj.reasoning_trace)} | Latency: {traj.execution_time_ms:.2f} ms")

    # STAGE 2: Empirical Verification & Ground-Truth Reward Gate
    print("\n" + "#" * 70)
    print(" [STAGE 2] Empirical Sandbox Verification & Ground-Truth Reward Scoring")
    print("#" * 70 + "\n")

    reward_gate = VerificationRewardGate("planetary-reward-gate-01")
    outcomes = reward_gate.batch_evaluate(task, trajectories)

    for idx, out in enumerate(outcomes):
        status_str = "PASS (+1.0)" if out.passed else f"FAIL ({out.reward_score})"
        print(f"[*] Trajectory {idx + 1} ({out.trajectory_id}): {status_str}")
        if not out.passed:
            print(f"    - Failure Diagnostics: {out.test_failures[0] if out.test_failures else 'N/A'}")

    # STAGE 3: Autonomous DPO / SFT Dataset Curation
    print("\n" + "#" * 70)
    print(" [STAGE 3] Autonomous Dataset Curation: SFT & DPO Preference Pairs")
    print("#" * 70 + "\n")

    curator = DatasetCurator("planetary-curator-01")
    cur_res = curator.curate_datasets_from_evaluations(task, trajectories, outcomes)
    print(f"[*] Dataset Curation Status: {cur_res['curation_status']}")
    print(f"    - New SFT Instruction Samples Formatted : {cur_res['new_sft_samples']}")
    print(f"    - New DPO Preference Pairs Synthesized  : {cur_res['new_dpo_pairs']}")

    manifest = curator.export_dataset_manifest()
    sample_dpo = manifest["dpo_pairs"][0]
    print(f"    - Sample DPO Pair ID                    : {sample_dpo['pair_id']}")
    print(f"    - DPO Reward Margin                     : +{sample_dpo['reward_margin']} (Chosen vs Rejected)")

    # STAGE 4: Autonomous LoRA Fine-Tuning & Weight Hot-Swapping
    print("\n" + "#" * 70)
    print(" [STAGE 4] Autonomous LoRA Fine-Tuning & Zero-Downtime Weight Hot-Swap")
    print("#" * 70 + "\n")

    lora = AutonomousLoRAEngine("planetary-lora-engine-01")
    print(f"[*] Commencing Parameter-Efficient Fine-Tuning for: {ModelTargetFamily.AURIX_VECTOR.value}")
    train_res = lora.train_lora_adapter(
        target_family=ModelTargetFamily.AURIX_VECTOR,
        training_samples=120,
        epochs=3,
        rank=16,
    )
    print(f"    - Trained Adapter ID : {train_res['adapter_id']} (Rank={16}, Alpha={32})")
    print(f"    - Step Loss Decay    : {train_res['initial_loss']} -> {train_res['final_loss']}")
    print(f"    - Loss History Steps : {train_res['loss_curve_sample']}")
    print(f"    - Checksum Signature : {train_res['weights_checksum'][:32]}...")

    swap_res = lora.hot_swap_adapter(train_res["adapter_id"])
    print(f"\n[+] Runtime Weight Hot-Swap Status: {swap_res['hot_swap_status']}")
    print(f"    - Active Family      : {swap_res['target_family']}")
    print(f"    - Live Adapter       : {swap_res['activated_adapter_id']}")

    # STAGE 5: Distillation Spawner, Anti-Forgetting Gate & Gateway Cycle
    print("\n" + "#" * 70)
    print(" [STAGE 5] Student Model Distillation, Anti-Forgetting Audit & Gateway")
    print("#" * 70 + "\n")

    distiller = TeacherStudentDistiller("planetary-distiller-01")
    dist_res = distiller.spawn_and_distill_student(
        teacher_model="AURIX_APEX_FLAGSHIP",
        target_name="vector-edge-nano",
        device_class=TargetDeviceClass.EDGE_FLEET_NODE,
        target_params_m=1100.0,
    )
    print(f"[*] Distilled Student Model: {dist_res['student_model_id']}")
    print(f"    - Teacher Architecture : {dist_res['teacher_model']} (70B params)")
    print(f"    - Student Parameter Size: 1.1B params (Compression: {dist_res['compression_ratio']})")
    print(f"    - Inference Acceleration: {dist_res['inference_speedup']} speedup")
    print(f"    - Knowledge Retention   : {dist_res['teacher_knowledge_retention']}")

    gatekeeper = AntiForgettingGatekeeper("planetary-gatekeeper-01")
    benchmarks = {
        "CODE_SYNTHESIS": 96.5,
        "SYSTEMS_ARCHITECTURE": 91.5,
        "SCIENTIFIC_REASONING": 89.0,
        "MATHEMATICAL_PROOF": 90.0,
        "ADVERSARIAL_ROBUSTNESS": 94.0,
        "AUTONOMOUS_OPERATION": 92.5,
    }
    gate_report = gatekeeper.evaluate_checkpoint(
        train_res["adapter_id"],
        "AURIX_VECTOR",
        benchmarks,
    )
    print(f"\n[*] Anti-Catastrophic Forgetting Audit:")
    print(f"    - Benchmark Retention Index : {gate_report.retention_index_pct}%")
    print(f"    - Forgetting Detected       : {gate_report.catastrophic_forgetting_detected}")
    print(f"    - Deployment Authorized     : {gate_report.deployment_authorized}")
    print(f"    - Readiness Certificate     : {gate_report.certificate_hash}")

    tool = AurixTrainingTool(
        self_play=engine,
        reward_gate=reward_gate,
        curator=curator,
        lora_engine=lora,
        distiller=distiller,
        gatekeeper=gatekeeper,
    )
    req = ToolRequest(tool_name="training_core", arguments={"action": "full_self_training_cycle"})
    tool_res = tool.execute(req)
    print(f"\n[*] Universal Tool Gateway Invocation:")
    print(f"    - Gateway Tool Status       : {'SUCCESS' if tool_res.success else 'FAILED'}")
    print(f"    - Tool Name                 : {tool.name}")
    print(f"    - Risk Tier                 : {tool.risk_tier.value}")
    print(f"    - Execution Latency         : {tool_res.execution_time_ms:.2f} ms")

    elapsed = (time.perf_counter() - start_time) * 1000.0
    print("\n" + "=" * 80)
    print(f" MILESTONE 44 DEMONSTRATION COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
