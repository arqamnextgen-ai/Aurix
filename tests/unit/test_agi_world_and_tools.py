"""Unit tests for AURIX AGI Core: General World & Tool Intelligence (Milestone 38).

Verifies multimodal perception fusion across code, GUI, and physical streams,
latent predictive world modeling, counterfactual trajectory projection,
universal cross-domain action synthesis, E-STOP safety interlocking, and Tool Gateway safety.
"""

import pytest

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
    ActionPlan,
)
from aurix.tools.agiworld_tool import AurixAGIWorldTool
from aurix.security.risk_tiers import RiskTier


def test_multimodal_perceiver_fusion_and_consistency():
    """Verifies cross-modal alignment and consistency scoring across code, GUI, and telemetry."""
    perceiver = MultimodalSensoryPerceiver()

    # 1. Ingest normal multi-modal frames
    perceiver.ingest_frame(
        frame_id="f-code-1",
        modality=SensoryModality.CODE_AST,
        payload={"functions": ["checkout_handler", "validate_card"], "expected_ui_trigger": "#pay-now-btn"},
    )
    perceiver.ingest_frame(
        frame_id="f-gui-1",
        modality=SensoryModality.DESKTOP_DOM_IMAGE,
        payload={"interactive_elements": ["#pay-now-btn", "#cancel-btn"]},
    )
    perceiver.ingest_frame(
        frame_id="f-phys-1",
        modality=SensoryModality.PHYSICAL_TELEMETRY,
        payload={"device_id": "robot-arm-01", "telemetry": {"linear_velocity": 0.5, "torque": 12.0}},
    )

    fused = perceiver.fuse_perceptions()
    assert isinstance(fused, FusedWorldState)
    assert len(fused.active_modalities) == 3
    assert len(fused.detected_entities) >= 4
    assert fused.cross_modal_consistency_score >= 0.85
    assert len(fused.anomaly_flags) == 0

    # 2. Ingest conflicting frames: expected UI trigger is missing
    perceiver.ingest_frame(
        frame_id="f-code-2",
        modality=SensoryModality.CODE_AST,
        payload={"functions": ["submit_form"], "expected_ui_trigger": "#non-existent-button"},
    )
    perceiver.ingest_frame(
        frame_id="f-gui-2",
        modality=SensoryModality.DESKTOP_DOM_IMAGE,
        payload={"interactive_elements": ["#other-btn"]},
    )
    perceiver.ingest_frame(
        frame_id="f-phys-2",
        modality=SensoryModality.PHYSICAL_TELEMETRY,
        payload={"device_id": "robot-arm-02", "telemetry": {"linear_velocity": 3.8}},  # Exceeds 2.5
    )

    fused_conflict = perceiver.fuse_perceptions()
    assert fused_conflict.cross_modal_consistency_score < 0.85
    assert any("CROSS_MODAL_MISMATCH" in anom for anom in fused_conflict.anomaly_flags)
    assert any("PHYSICAL_VELOCITY_BREACH" in anom for anom in fused_conflict.anomaly_flags)


def test_latent_world_model_predictive_transitions():
    """Verifies forward state transition simulation and counterfactual trajectory projection."""
    world_model = LatentWorldModel(risk_tolerance_threshold=0.35)
    perceiver = MultimodalSensoryPerceiver()
    perceiver.ingest_frame("f0", SensoryModality.CODE_AST, {"functions": ["init_system"]})
    current_state = perceiver.fuse_perceptions()

    # 1. Single-step prediction
    trans = world_model.predict_transition(
        current_state,
        action_name="robot_actuate",
        action_payload={"linear_velocity": 0.8},
    )
    assert isinstance(trans, PredictedStateTransition)
    assert trans.transition_probability > 0.80
    assert trans.invariant_preservation_score >= 0.90
    assert trans.predicted_outcome["actuator_state"] == "IN_MOTION"

    # 2. Safe trajectory evaluation
    safe_seq = [
        {"action_name": "patch_code", "payload": {}},
        {"action_name": "click_gui", "payload": {"target_url": "http://localhost:3000"}},
        {"action_name": "robot_move", "payload": {"linear_velocity": 0.6}},
    ]
    safe_traj = world_model.evaluate_counterfactual_trajectory(current_state, safe_seq)
    assert safe_traj.is_safe_to_execute is True
    assert safe_traj.cumulative_risk_score <= 0.35

    # 3. High-risk trajectory evaluation (excessive velocity)
    risky_seq = [
        {"action_name": "robot_move", "payload": {"linear_velocity": 2.8}},
        {"action_name": "robot_move", "payload": {"linear_velocity": 3.0}},
        {"action_name": "robot_move", "payload": {"linear_velocity": 3.2}},
    ]
    risky_traj = world_model.evaluate_counterfactual_trajectory(current_state, risky_seq)
    assert risky_traj.cumulative_risk_score > 0.35
    assert risky_traj.is_safe_to_execute is False


def test_universal_action_director_synthesis():
    """Verifies cross-domain action plan synthesis and envelope validation."""
    director = UniversalActionDirector(max_linear_velocity=1.5)
    goal = "Execute automated multi-domain integration test"

    plan = director.synthesize_action_plan(
        goal=goal,
        target_domains=[ActionDomain.CODEBASE, ActionDomain.OS_GUI_BROWSER, ActionDomain.PHYSICAL_ROBOTICS],
    )

    assert isinstance(plan, ActionPlan)
    assert plan.is_safe is True
    assert len(plan.directives) == 3
    domains_in_plan = {d.domain for d in plan.directives}
    assert ActionDomain.CODEBASE in domains_in_plan
    assert ActionDomain.OS_GUI_BROWSER in domains_in_plan
    assert ActionDomain.PHYSICAL_ROBOTICS in domains_in_plan
    assert len(plan.cross_domain_invariants) >= 4


def test_universal_action_director_estop_interlock():
    """Verifies hardware emergency stop (E-STOP) interlock halts kinetic and UI actuators."""
    director = UniversalActionDirector()
    plan = director.synthesize_action_plan("Deploy dynamic robot arm test")

    assert plan.is_safe is True
    # Trigger E-STOP
    res = director.assert_e_stop_interlock(plan, e_stop_triggered=True)
    assert res is False
    assert plan.is_safe is False
    assert plan.e_stop_interlock_active is True

    # Confirm robotics and GUI directives were halted
    for d in plan.directives:
        if d.domain in [ActionDomain.PHYSICAL_ROBOTICS, ActionDomain.OS_GUI_BROWSER]:
            assert d.status == "HALTED_BY_ESTOP"


def test_universal_tool_gateway_agiworld_adapter():
    """Verifies AurixAGIWorldTool gateway execution, dry-run safety, and full cycle orchestration."""
    tool = AurixAGIWorldTool()
    assert tool.name == "agi_world"
    assert tool.risk_tier == RiskTier.HIGH
    assert tool.supports_dry_run is True

    # 1. Test dry-run safety
    dry_run = tool.execute(
        action="execute_cross_domain_cycle",
        goal="Test full multimodal loop",
        dry_run=True,
    )
    assert dry_run.success is True
    assert dry_run.output["dry_run"] is True

    # 2. Test perceive_multimodal action
    perceive_res = tool.execute(
        action="perceive_multimodal",
        sensory_frames=[
            {"frame_id": "f1", "modality": "CODE_AST", "payload": {"functions": ["ping"]}},
            {"frame_id": "f2", "modality": "PHYSICAL_TELEMETRY", "payload": {"device_id": "dev-1", "telemetry": {"linear_velocity": 0.2}}},
        ],
    )
    assert perceive_res.success is True
    assert "state_id" in perceive_res.output
    assert len(perceive_res.output["active_modalities"]) == 2

    # 3. Test synthesize_action_plan action
    plan_res = tool.execute(
        action="synthesize_action_plan",
        goal="Coordinate cross-domain sync",
    )
    assert plan_res.success is True
    assert "plan_id" in plan_res.output
    assert len(plan_res.output["directives"]) >= 3

    # 4. Test execute_cross_domain_cycle
    cycle_res = tool.execute(
        action="execute_cross_domain_cycle",
        goal="Closed loop verification across code, browser, and robot",
    )
    assert cycle_res.success is True
    out = cycle_res.output
    assert "fused_world_state" in out
    assert "counterfactual_trajectory" in out
    assert "action_plan" in out
    assert out["cycle_verdict"] == "SAFE_TO_EXECUTE"
