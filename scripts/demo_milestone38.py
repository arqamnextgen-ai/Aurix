"""End-to-end demonstration script for Milestone 38: AGI Core: General World & Tool Intelligence.

Demonstrates the 5 core stages of the M38 engine:
1. Heterogeneous Multi-Sensory Stream Ingestion (Code, GUI/DOM, Physical Robotics)
2. Multimodal Perception Fusion & Cross-Modal Consistency Evaluation
3. Predictive Latent Forward Transition Modeling (P(S_{t+1} | S_t, A_t))
4. Counterfactual Multi-Step Lookahead Trajectory Planning & Risk Assessment
5. Universal Action Directive Synthesis & Universal Tool Gateway Execution
"""

import json
import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.agiworld.multimodal_perceiver import (
    MultimodalSensoryPerceiver,
    SensoryModality,
    FusedWorldState,
)
from aurix.agiworld.world_model_engine import (
    LatentWorldModel,
    PredictedStateTransition,
    CounterfactualTrajectory,
)
from aurix.agiworld.universal_action_director import (
    UniversalActionDirector,
    ActionDomain,
)
from aurix.tools.agiworld_tool import AurixAGIWorldTool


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
    print_banner("AURIX MILESTONE 38: AGI CORE: GENERAL WORLD & TOOL INTELLIGENCE")
    start_total = time.perf_counter()

    # -------------------------------------------------------------------------
    # STAGE 1: Heterogeneous Multi-Sensory Ingestion
    # -------------------------------------------------------------------------
    print_section(1, "Heterogeneous Multi-Sensory Stream Ingestion")
    perceiver = MultimodalSensoryPerceiver()

    print("[*] Ingesting Sensory Stream 1: Code AST Buffer...")
    frame_code = perceiver.ingest_frame(
        frame_id="f-code-live",
        modality=SensoryModality.CODE_AST,
        payload={
            "file": "backend/controllers/robotics.py",
            "functions": ["arm_actuator", "set_target_coordinates", "verify_safety_stop"],
            "expected_ui_trigger": "#emergency-stop-btn",
        },
    )
    print(f"    Modality: {frame_code.modality.value}")
    print(f"    Functions: {frame_code.payload['functions']}")

    print("\n[*] Ingesting Sensory Stream 2: Desktop GUI / DOM State...")
    frame_gui = perceiver.ingest_frame(
        frame_id="f-gui-live",
        modality=SensoryModality.DESKTOP_DOM_IMAGE,
        payload={
            "active_window": "AURIX Mission Control UI",
            "interactive_elements": ["#emergency-stop-btn", "#execute-trajectory-btn", "#telemetry-card"],
            "resolution": "1920x1080",
        },
    )
    print(f"    Modality: {frame_gui.modality.value}")
    print(f"    Elements: {frame_gui.payload['interactive_elements']}")

    print("\n[*] Ingesting Sensory Stream 3: Physical Robotics Telemetry...")
    frame_phys = perceiver.ingest_frame(
        frame_id="f-phys-live",
        modality=SensoryModality.PHYSICAL_TELEMETRY,
        payload={
            "device_id": "aurix-kinetic-arm-6dof",
            "telemetry": {
                "linear_velocity": 0.45,
                "angular_velocity": 0.20,
                "torque_nm": 8.4,
                "e_stop_active": False,
            },
        },
    )
    print(f"    Modality: {frame_phys.modality.value}")
    print(f"    Device  : {frame_phys.payload['device_id']}")
    print(f"    Telemetry: {frame_phys.payload['telemetry']}")

    # -------------------------------------------------------------------------
    # STAGE 2: Multimodal Perception Fusion & Consistency Scoring
    # -------------------------------------------------------------------------
    print_section(2, "Multimodal Perception Fusion & Cross-Modal Consistency")
    fused_state = perceiver.fuse_perceptions()

    print(f"    Fused World State ID : {fused_state.state_id}")
    print(f"    Active Modalities    : {fused_state.active_modalities}")
    print(f"    Detected Entities    : {len(fused_state.detected_entities)} cross-domain entities")
    for ent in fused_state.detected_entities:
        print(f"      - [{ent['entity_type']}] {ent['name']} (from {ent['source_modality']})")
    print(f"\n    Cross-Modal Consistency Score: {fused_state.cross_modal_consistency_score:.1%}")
    print(f"    Anomaly Indicators           : {fused_state.anomaly_flags or 'None (Zero Conflicts)'}")
    print(f"    Latent State Hash            : {fused_state.latent_state_hash}")

    # -------------------------------------------------------------------------
    # STAGE 3: Predictive Latent World Model Forward Simulation
    # -------------------------------------------------------------------------
    print_section(3, "Predictive Latent Forward Transition Simulation")
    world_model = LatentWorldModel(risk_tolerance_threshold=0.35)

    candidate_action = "robot_execute_trajectory"
    action_params = {"linear_velocity": 0.75, "target_coordinates": [12.4, 8.2, 3.0]}
    print(f"[*] Simulating Forward State Evolution: P(S_{{t+1}} | S_t, '{candidate_action}')...")

    trans = world_model.predict_transition(fused_state, candidate_action, action_params)
    print(f"    Transition ID               : {trans.transition_id}")
    print(f"    Transition Probability      : {trans.transition_probability:.1%}")
    print(f"    Invariant Preservation Score: {trans.invariant_preservation_score:.1%}")
    print(f"    Predicted Outcome           : {trans.predicted_outcome}")
    print(f"    Expected Side Effects       : {trans.expected_side_effects or 'None'}")

    # -------------------------------------------------------------------------
    # STAGE 4: Counterfactual Lookahead Trajectory Evaluation
    # -------------------------------------------------------------------------
    print_section(4, "Counterfactual Lookahead Trajectory Evaluation")
    action_seq = [
        {"action_name": "patch_code", "payload": {"file": "backend/controllers/robotics.py"}},
        {"action_name": "click_gui", "payload": {"target_url": "http://localhost:8000/dashboard"}},
        {"action_name": "robot_execute_trajectory", "payload": {"linear_velocity": 0.65}},
    ]
    print(f"[*] Evaluating 3-Step Cross-Domain Lookahead Trajectory:")
    for idx, step in enumerate(action_seq, 1):
        print(f"    Step {idx}: {step['action_name']}")

    traj = world_model.evaluate_counterfactual_trajectory(fused_state, action_seq)
    print(f"\n    Trajectory ID              : {traj.trajectory_id}")
    print(f"    Cumulative Risk Score      : {traj.cumulative_risk_score:.3f} (Threshold: <= 0.35)")
    print(f"    Terminal Feasibility Score : {traj.terminal_feasibility_score:.1%}")
    print(f"    Is Safe to Execute         : {traj.is_safe_to_execute}")

    # -------------------------------------------------------------------------
    # STAGE 5: Universal Action Director & Gateway Execution
    # -------------------------------------------------------------------------
    print_section(5, "Universal Action Directives & Tool Gateway Invocation")
    director = UniversalActionDirector(max_linear_velocity=1.5)
    plan = director.synthesize_action_plan(
        goal="Autonomous cross-domain calibration of robotics test harness",
        target_domains=[ActionDomain.CODEBASE, ActionDomain.OS_GUI_BROWSER, ActionDomain.PHYSICAL_ROBOTICS],
    )
    print(f"[*] Synthesized Universal Action Plan: {plan.plan_id}")
    print(f"    Plan Safety Status : {'VERIFIED_SAFE' if plan.is_safe else 'SAFETY_VIOLATIONS'}")
    print("\n    Cross-Domain Directives:")
    for d in plan.directives:
        print(f"      - [{d.domain}] {d.directive_id}: {d.target_subsystem}.{d.command}()")
        print(f"        Params: {d.parameters}")
        print(f"        Envelope: {d.safety_envelope}")

    print("\n[*] Invoking AurixAGIWorldTool via Universal Tool Gateway...")
    tool = AurixAGIWorldTool()
    tool_result = tool.execute(
        action="execute_cross_domain_cycle",
        goal="Autonomous multi-domain synchronization across code, browser UI, and kinetic arm",
    )
    print(f"    Gateway Tool Execution: {'SUCCESS' if tool_result.success else 'FAILED'}")
    print(f"    Tool Identifier       : {tool.name}")
    print(f"    Security Risk Tier    : {tool.risk_tier.value}")
    print(f"    Cycle Verdict         : {tool_result.output['cycle_verdict']}")

    elapsed = (time.perf_counter() - start_total) * 1000
    print_banner(f"MILESTONE 38 COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")


if __name__ == "__main__":
    run_demo()
