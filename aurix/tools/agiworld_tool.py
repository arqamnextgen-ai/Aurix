"""Universal Tool Gateway adapter for AURIX AGI Core: General World & Tool Intelligence.

Provides zero-trust governed gateway access to multimodal perception fusion,
predictive latent world modeling, counterfactual trajectory projection,
and cross-domain universal action direction.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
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


class AurixAGIWorldTool(BaseTool):
    """Tool adapter for multimodal perception, predictive world modeling, and cross-domain action."""

    name = "agi_world"
    description = (
        "AGI Core general world and tool intelligence engine: aligns multimodal streams "
        "(code AST, desktop GUI, robotics telemetry), simulates forward world transitions "
        "and counterfactual lookahead trajectories, and synthesizes safe cross-domain action directives."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        perceiver: Optional[MultimodalSensoryPerceiver] = None,
        world_model: Optional[LatentWorldModel] = None,
        action_director: Optional[UniversalActionDirector] = None,
    ) -> None:
        self.perceiver = perceiver or MultimodalSensoryPerceiver()
        self.world_model = world_model or LatentWorldModel()
        self.action_director = action_director or UniversalActionDirector()

    def execute(
        self,
        action: Optional[str] = None,
        sensory_frames: Optional[List[Dict[str, Any]]] = None,
        action_name: Optional[str] = None,
        action_payload: Optional[Dict[str, Any]] = None,
        action_sequence: Optional[List[Dict[str, Any]]] = None,
        goal: Optional[str] = None,
        e_stop_active: bool = False,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    "Action parameter is required. Supported actions: 'perceive_multimodal', "
                    "'predict_transition', 'evaluate_trajectory', 'synthesize_action_plan', "
                    "'execute_cross_domain_cycle'."
                ),
            )

        try:
            if action == "perceive_multimodal":
                frames = sensory_frames or [
                    {"frame_id": "f1", "modality": "CODE_AST", "payload": {"functions": ["handle_auth"]}},
                    {"frame_id": "f2", "modality": "DESKTOP_DOM_IMAGE", "payload": {"interactive_elements": ["#login-btn"]}},
                ]
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "perceive_multimodal",
                            "frame_count": len(frames),
                        },
                    )

                for f in frames:
                    mod = SensoryModality(f.get("modality", "TEXT_SEMANTIC"))
                    self.perceiver.ingest_frame(
                        frame_id=f.get("frame_id", "f-auto"),
                        modality=mod,
                        payload=f.get("payload", {}),
                        confidence=f.get("confidence", 0.95),
                    )
                fused = self.perceiver.fuse_perceptions()
                return ToolResult(success=True, output=fused.to_dict())

            elif action == "predict_transition":
                act_name = action_name or "deploy_hotfix"
                fused = self.perceiver.fuse_perceptions()
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "predict_transition",
                            "action_name": act_name,
                        },
                    )

                trans = self.world_model.predict_transition(fused, act_name, action_payload)
                return ToolResult(success=True, output=trans.to_dict())

            elif action == "evaluate_trajectory":
                seq = action_sequence or [
                    {"action_name": "patch_code", "payload": {}},
                    {"action_name": "click_gui", "payload": {}},
                ]
                fused = self.perceiver.fuse_perceptions()
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "evaluate_trajectory",
                            "sequence_length": len(seq),
                        },
                    )

                traj = self.world_model.evaluate_counterfactual_trajectory(fused, seq)
                return ToolResult(success=True, output=traj.to_dict())

            elif action == "synthesize_action_plan":
                target_goal = goal or "Autonomous integration test across backend, UI, and robotics rig"
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "synthesize_action_plan",
                            "goal": target_goal,
                        },
                    )

                plan = self.action_director.synthesize_action_plan(target_goal)
                if e_stop_active:
                    self.action_director.assert_e_stop_interlock(plan, e_stop_triggered=True)
                return ToolResult(success=True, output=plan.to_dict())

            elif action == "execute_cross_domain_cycle":
                target_goal = goal or "End-to-end cross-domain task execution"
                if dry_run:
                    return ToolResult(
                        success=True,
                        output={
                            "dry_run": True,
                            "simulated_action": "execute_cross_domain_cycle",
                            "goal": target_goal,
                        },
                    )

                # 1. Perceive
                self.perceiver.ingest_frame("f-code", SensoryModality.CODE_AST, {"functions": ["route_request"]})
                self.perceiver.ingest_frame("f-gui", SensoryModality.DESKTOP_DOM_IMAGE, {"interactive_elements": ["#submit"]})
                self.perceiver.ingest_frame("f-phys", SensoryModality.PHYSICAL_TELEMETRY, {"device_id": "arm-01", "telemetry": {"linear_velocity": 0.4}})
                fused = self.perceiver.fuse_perceptions()

                # 2. Forward Predict & Lookahead
                seq = [
                    {"action_name": "patch_code", "payload": {}},
                    {"action_name": "click_gui_button", "payload": {"target_url": "http://localhost:8000"}},
                    {"action_name": "robot_move", "payload": {"linear_velocity": 0.4}},
                ]
                traj = self.world_model.evaluate_counterfactual_trajectory(fused, seq)

                # 3. Formulate Plan
                plan = self.action_director.synthesize_action_plan(target_goal)
                if e_stop_active:
                    self.action_director.assert_e_stop_interlock(plan, e_stop_triggered=True)

                return ToolResult(
                    success=True,
                    output={
                        "fused_world_state": fused.to_dict(),
                        "counterfactual_trajectory": traj.to_dict(),
                        "action_plan": plan.to_dict(),
                        "cycle_verdict": (
                            "SAFE_TO_EXECUTE" if plan.is_safe and traj.is_safe_to_execute else "SAFETY_GATED"
                        ),
                    },
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unrecognized action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(
                success=False,
                output=None,
                error=f"Error executing AurixAGIWorldTool action '{action}': {str(exc)}",
            )
