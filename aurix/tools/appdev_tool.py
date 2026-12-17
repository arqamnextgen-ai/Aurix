"""Universal Tool Gateway adapter for AURIX Application Development Engine.

Provides governed, zero-trust gateway access to end-to-end application synthesis:
architectural blueprint formulation, full-stack source code generation, and
production containerization / CI/CD pipeline generation.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.appdev.blueprint_synthesizer import (
    AppBlueprintSynthesizer,
)
from aurix.appdev.fullstack_generator import (
    FullStackCodeGenerator,
)
from aurix.appdev.devops_pipeline import (
    DevOpsPipelineSynthesizer,
)


class AurixAppDevelopmentTool(BaseTool):
    """Tool adapter for autonomous full-stack application synthesis and containerization."""

    name = "app_development"
    description = (
        "Synthesizes full production-ready applications from natural language: "
        "formulates UI/UX layouts and REST blueprints, generates responsive HTML5/CSS3 frontends "
        "and asynchronous FastAPI backends with database models, and generates multi-stage Dockerfiles and CI/CD pipelines."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        blueprint_synth: Optional[AppBlueprintSynthesizer] = None,
        code_gen: Optional[FullStackCodeGenerator] = None,
        devops_synth: Optional[DevOpsPipelineSynthesizer] = None,
    ) -> None:
        self.blueprint_synth = blueprint_synth or AppBlueprintSynthesizer()
        self.code_gen = code_gen or FullStackCodeGenerator()
        self.devops_synth = devops_synth or DevOpsPipelineSynthesizer()

    def execute(
        self,
        action: Optional[str] = None,
        prompt: Optional[str] = None,
        app_name: Optional[str] = None,
        port: int = 8000,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        if not action:
            return ToolResult(
                success=False,
                output=None,
                error="Action parameter is required (e.g. 'synthesize_blueprint', 'generate_codebase', 'synthesize_pipeline', 'build_full_project').",
            )

        act = action.lower().strip()

        # Dry-run handling
        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act,
                    "parameters_validated": True,
                    "message": f"AurixAppDevelopmentTool: Action '{act}' validated successfully without mutations.",
                },
            )

        try:
            # 1. Synthesize Blueprint
            if act in ("synthesize_blueprint", "blueprint"):
                p = prompt or "Enterprise Resource Management Dashboard"
                bp = self.blueprint_synth.synthesize_from_prompt(p, app_name=app_name)
                return ToolResult(success=True, output=bp.to_dict())

            # 2. Generate Full-Stack Codebase
            elif act in ("generate_codebase", "generate_code"):
                p = prompt or "Enterprise Resource Management Dashboard"
                bp = self.blueprint_synth.synthesize_from_prompt(p, app_name=app_name)
                codebase = self.code_gen.generate_codebase(bp)
                return ToolResult(success=codebase.syntax_verified, output=codebase.to_dict())

            # 3. Synthesize Containerization & CI/CD Pipeline
            elif act in ("synthesize_pipeline", "devops_pipeline"):
                name = app_name or "CloudApp"
                artifacts = self.devops_synth.synthesize_pipeline(app_name=name, port=port)
                return ToolResult(success=True, output=artifacts.to_dict())

            # 4. End-to-End Project Synthesis
            elif act in ("build_full_project", "synthesize_app", "end_to_end"):
                p = prompt or "Enterprise Resource Management Dashboard"
                bp = self.blueprint_synth.synthesize_from_prompt(p, app_name=app_name)
                codebase = self.code_gen.generate_codebase(bp)
                devops = self.devops_synth.synthesize_pipeline(app_name=bp.app_name, port=port)

                return ToolResult(
                    success=codebase.syntax_verified,
                    output={
                        "blueprint": bp.to_dict(),
                        "codebase_summary": codebase.to_dict(),
                        "source_files": codebase.files,
                        "devops_pipeline": devops.to_dict(),
                    },
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{act}'. Allowed actions: 'synthesize_blueprint', 'generate_codebase', 'synthesize_pipeline', 'build_full_project'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"AurixAppDevelopmentTool error: {str(e)}")
