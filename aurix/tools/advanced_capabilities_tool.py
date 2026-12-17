"""AURIX Advanced Capabilities Tool Adapter
Exposes the Extreme Problem-Solving Engine, Workflow Transformation Engine,
Advanced 3D Visualization, Robotics Accelerator, Playable Game Engine,
Storybook Generator, and Universal Plugin Ecosystem to the Aurix Agent Runtime.
"""

from __future__ import annotations

import os
from typing import Dict, Any, List, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.reasoning.problem_solver import ExtremeProblemSolver
from aurix.workflow.transformation_engine import WorkflowTransformationEngine
from aurix.visualization.three_d_engine import Advanced3DVisualizationEngine
from aurix.robotics.accelerator import RoboticsAccelerator
from aurix.games.game_engine import InteractiveGameEngine
from aurix.story.storybook_engine import ResearchToStorybookEngine
from aurix.plugins.connector_ecosystem import plugin_manager


class AdvancedCapabilitiesTool(BaseTool):
    """Unified tool exposing AURIX's advanced reasoning, 3D visualization,
    robotics acceleration, playable games, and plugin connector ecosystem.
    """

    name = "advanced_capabilities"
    description = (
        "Executes advanced multidisciplinary tasks: extreme_problem_solver, "
        "workflow_transformation (bulk scan & slide creation), 3d_visualization, "
        "robotics_accelerator (ROS analysis & kinematics), playable_game_builder, "
        "research_to_storybook, and plugin_connector (connect, execute)."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(self):
        self.problem_solver = ExtremeProblemSolver()
        self.workflow_engine = WorkflowTransformationEngine()
        self.viz_engine = Advanced3DVisualizationEngine()
        self.robotics_acc = RoboticsAccelerator()
        self.game_engine = InteractiveGameEngine()
        self.storybook_engine = ResearchToStorybookEngine()

    def execute(self, **kwargs) -> ToolResult:
        subsystem = kwargs.get("subsystem", "")
        payload = kwargs.get("payload", {})

        try:
            if subsystem == "extreme_problem_solver":
                problem_text = payload.get("problem", "")
                domain = payload.get("domain", "multidisciplinary")
                solution = self.problem_solver.solve(problem_text, domain=domain)
                return ToolResult(
                    success=True,
                    output={
                        "summary": solution.synthesis_summary,
                        "verdict": solution.verification_verdict,
                        "confidence_score": solution.confidence_score,
                        "hypotheses_count": len(solution.hypotheses),
                        "reproducible_steps": solution.reproducible_steps,
                        "limitations": solution.limitations,
                    },
                )

            elif subsystem == "workflow_transformation":
                target_dir = payload.get("directory", os.getcwd())
                gen_slides = payload.get("generate_slides", True)
                deck_title = payload.get("deck_title", "Workspace Transformation Deck")
                output_slide_path = os.path.join(os.getcwd(), "artifacts", "slides", "executive_transformation.html")

                report = self.workflow_engine.run_full_transformation(
                    target_dir=target_dir,
                    presentation_output=output_slide_path if gen_slides else None,
                    max_files=payload.get("max_files", 150),
                )
                return ToolResult(
                    success=True,
                    output={
                        "summary": report.executive_summary,
                        "scanned_files": report.total_files_scanned,
                        "duplicates": report.total_duplicates_found,
                        "clusters": list(report.clusters.keys()),
                        "action_items_count": len(report.action_items),
                        "presentation_artifact": output_slide_path if gen_slides else None,
                    },
                )

            elif subsystem == "3d_visualization":
                prompt = payload.get("prompt", "Robotic Arm Manipulator")
                category = payload.get("category", "engineering")
                spec = self.viz_engine.generate_scene_spec(prompt, category=category)
                output_html = os.path.join(os.getcwd(), "artifacts", "3d", "interactive_scene.html")
                self.viz_engine.export_interactive_html(spec, output_html)
                return ToolResult(
                    success=True,
                    output={
                        "title": spec.title,
                        "category": spec.category,
                        "components_count": len(spec.components),
                        "html_artifact": output_html,
                        "accessible_summary": spec.accessible_fallback_text,
                    },
                )

            elif subsystem == "robotics_accelerator":
                action = payload.get("action", "analyze_workspace")
                if action == "analyze_workspace":
                    path = payload.get("directory", os.getcwd())
                    res = self.robotics_acc.analyze_robotics_workspace(path)
                    return ToolResult(
                        success=True,
                        output={
                            "is_ros2": res.is_ros2,
                            "packages": res.packages_found,
                            "nodes_count": len(res.nodes),
                            "models_count": len(res.models),
                            "safety_violations": res.safety_violations,
                            "recommendations": res.recommendations,
                        },
                    )
                elif action == "validate_motion":
                    res = self.robotics_acc.validate_motion_command(
                        linear_velocity_mps=payload.get("linear_vel", 0.5),
                        angular_velocity_radps=payload.get("angular_vel", 0.2),
                        is_hardware_action=payload.get("is_hardware", False),
                        supervisor_auth=payload.get("supervisor_auth"),
                    )
                    return ToolResult(
                        success=res.get("allowed", False),
                        output=res,
                        error=None if res.get("allowed") else res.get("reason"),
                    )

            elif subsystem == "playable_game_builder":
                prompt = payload.get("prompt", "3D Space Interceptor flight game")
                gdd = self.game_engine.generate_gdd(prompt)
                out_path = os.path.join(os.getcwd(), "artifacts", "games", "playable_prototype.html")
                build = self.game_engine.build_playable_html(gdd, out_path)
                return ToolResult(
                    success=True,
                    output={
                        "title": build.title,
                        "genre": build.genre,
                        "status": build.build_status,
                        "controls": gdd.controls_map,
                        "playable_html_artifact": build.output_html_path,
                    },
                )

            elif subsystem == "research_to_storybook":
                source = payload.get("source_text", "Scientific inquiry into emergent complexity.")
                title = payload.get("title", "Chronicles of Discovery")
                spec = self.storybook_engine.generate_storybook(source, title=title)
                out_path = os.path.join(os.getcwd(), "artifacts", "storybooks", "storybook_narrative.html")
                self.storybook_engine.export_animated_storybook_html(spec, out_path)
                return ToolResult(
                    success=True,
                    output={
                        "title": spec.title,
                        "scenes_count": len(spec.scenes),
                        "citations": spec.bibliography,
                        "animated_html_artifact": out_path,
                    },
                )

            elif subsystem == "plugin_connector":
                action = payload.get("action", "list")
                if action == "list":
                    res = plugin_manager.list_connectors(
                        category=payload.get("category"),
                        search_query=payload.get("search"),
                    )
                    return ToolResult(success=True, output={"connectors": res})
                elif action == "connect":
                    res = plugin_manager.connect_account(
                        connector_id=payload.get("connector_id"),
                        credential_token=payload.get("token", ""),
                    )
                    return ToolResult(success=True, output=res)
                elif action == "execute":
                    res = plugin_manager.execute_connector_action(
                        connector_id=payload.get("connector_id"),
                        action=payload.get("connector_action", ""),
                        params=payload.get("params", {}),
                    )
                    return ToolResult(
                        success=res.get("success", False),
                        output=res,
                        error=None if res.get("success") else res.get("error"),
                    )

            return ToolResult(success=False, output=None, error=f"Unknown advanced capability subsystem: '{subsystem}'")

        except Exception as ex:
            return ToolResult(success=False, output=None, error=f"Advanced capabilities execution failed: {str(ex)}")
