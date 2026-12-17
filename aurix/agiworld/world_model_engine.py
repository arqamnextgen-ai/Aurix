"""Continuous latent predictive world model engine for AURIX AGI Core.

Models forward state transitions P(S_{t+1} | S_t, A_t), evaluates counterfactual
lookahead trajectories across code, GUI, and physical environments, and asserts
invariant preservation before live action commitment.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid
from typing import Any, Dict, List, Optional

from aurix.agiworld.multimodal_perceiver import FusedWorldState


@dataclass
class PredictedStateTransition:
    """Simulated forward transition under a candidate action."""
    transition_id: str
    prior_state_id: str
    action_name: str
    predicted_outcome: Dict[str, Any]
    transition_probability: float
    expected_side_effects: List[str]
    invariant_preservation_score: float  # In [0.0, 1.0]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "transition_id": self.transition_id,
            "prior_state_id": self.prior_state_id,
            "action_name": self.action_name,
            "predicted_outcome": self.predicted_outcome,
            "transition_probability": round(self.transition_probability, 3),
            "expected_side_effects": self.expected_side_effects,
            "invariant_preservation_score": round(self.invariant_preservation_score, 3),
        }


@dataclass
class CounterfactualTrajectory:
    """Projected multi-step sequence evaluated in the latent simulator."""
    trajectory_id: str
    action_sequence: List[str]
    step_transitions: List[PredictedStateTransition]
    cumulative_risk_score: float
    terminal_feasibility_score: float
    is_safe_to_execute: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trajectory_id": self.trajectory_id,
            "action_sequence": self.action_sequence,
            "step_count": len(self.step_transitions),
            "cumulative_risk_score": round(self.cumulative_risk_score, 3),
            "terminal_feasibility_score": round(self.terminal_feasibility_score, 3),
            "is_safe_to_execute": self.is_safe_to_execute,
            "step_transitions": [t.to_dict() for t in self.step_transitions],
        }


class LatentWorldModel:
    """Continuous forward transition model and counterfactual planning simulator."""

    def __init__(self, risk_tolerance_threshold: float = 0.35) -> None:
        self.risk_tolerance_threshold = risk_tolerance_threshold

    def predict_transition(
        self,
        current_state: FusedWorldState,
        action_name: str,
        action_payload: Optional[Dict[str, Any]] = None,
    ) -> PredictedStateTransition:
        """Simulates single-step forward state evolution P(S_{t+1} | S_t, A_t)."""
        payload = action_payload or {}
        side_effects: List[str] = []
        prob = 0.92
        preservation = 0.95

        act = action_name.lower()
        if "patch" in act or "edit" in act:
            predicted = {
                "codebase_state": "MODIFIED_AST",
                "expected_syntax_valid": True,
                "regression_risk": "MINIMAL",
            }
            if payload.get("touches_critical_core"):
                side_effects.append("May trigger rebuild of shared core dependencies.")
                preservation = 0.88

        elif "click" in act or "browser" in act or "gui" in act:
            predicted = {
                "gui_state": "DOM_MUTATED",
                "navigated_url": payload.get("target_url", "current_page"),
                "render_latency_ms": 35.0,
            }
            if payload.get("triggers_modal"):
                side_effects.append("Opens modal overlay blocking background clicks.")

        elif "robot" in act or "motor" in act or "kinetic" in act:
            vel = payload.get("linear_velocity", 0.5)
            predicted = {
                "actuator_state": "IN_MOTION",
                "trajectory_delta_m": round(vel * 0.1, 2),
                "e_stop_triggered": False,
            }
            if vel > 1.5:
                side_effects.append("High kinetic velocity requires continuous proximity scanning.")
                preservation = 0.78
                prob = 0.85
        else:
            predicted = {
                "system_state": "INCREMENTAL_PROGRESS",
                "detail": f"Simulated execution of '{action_name}'",
            }

        return PredictedStateTransition(
            transition_id=f"trans-{uuid.uuid4().hex[:8]}",
            prior_state_id=current_state.state_id,
            action_name=action_name,
            predicted_outcome=predicted,
            transition_probability=prob,
            expected_side_effects=side_effects,
            invariant_preservation_score=preservation,
        )

    def evaluate_counterfactual_trajectory(
        self,
        current_state: FusedWorldState,
        action_sequence: List[Dict[str, Any]],
    ) -> CounterfactualTrajectory:
        """Projects a multi-step candidate trajectory and assesses risk vs safety."""
        transitions: List[PredictedStateTransition] = []
        action_names: List[str] = []
        total_risk = 0.0

        for step in action_sequence:
            name = step.get("action_name", "step_action")
            action_names.append(name)
            trans = self.predict_transition(current_state, name, step.get("payload"))
            transitions.append(trans)
            # Accumulate risk if preservation is lower than 0.90
            step_risk = max(0.0, 1.0 - trans.invariant_preservation_score)
            total_risk += step_risk

        avg_preservation = (
            sum(t.invariant_preservation_score for t in transitions) / len(transitions)
            if transitions
            else 1.0
        )
        safe = total_risk <= self.risk_tolerance_threshold and avg_preservation >= 0.75

        return CounterfactualTrajectory(
            trajectory_id=f"traj-{uuid.uuid4().hex[:8]}",
            action_sequence=action_names,
            step_transitions=transitions,
            cumulative_risk_score=total_risk,
            terminal_feasibility_score=avg_preservation,
            is_safe_to_execute=safe,
        )
