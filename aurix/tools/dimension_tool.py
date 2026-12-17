"""Universal Tool Gateway adapter for AURIX Dimension (Milestone 56).
Exposes 4D temporal simulation generation, true 4D spatial visualization,
and interactive WebGL artifact creation to the Aurix Agent Runtime.
"""

from __future__ import annotations

import os
from typing import Dict, Any, List, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.dimension.simulation_orchestrator import AurixDimensionEngine


class DimensionTool(BaseTool):
    """Tool adapter for interactive 3D/4D simulation and visualization."""

    name = "dimension_4d_core"
    description = (
        "AURIX Dimension 4D simulation engine: generates interactive 3D/4D time-dependent simulations "
        "(cardiac electromechanics, Keplerian planetary orbits, 4-stroke combustion engines, robotics digital twins) "
        "and true 4D spatial projections (tesseract hypercube). Exports standalone interactive WebGL HTML artifacts."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(self, engine: Optional[AurixDimensionEngine] = None):
        self.engine = engine or AurixDimensionEngine()

    def execute(self, **kwargs: Any) -> ToolResult:
        subsystem = kwargs.get("subsystem", "create_simulation")
        payload = kwargs.get("payload", {})

        try:
            prompt = payload.get("prompt", "4D Cardiac Ventricular Cycle")
            category = payload.get("category")
            duration = payload.get("duration_sec", 10.0)

            spec = self.engine.create_simulation_spec(prompt, category=category, duration_sec=duration)

            out_filename = f"{spec.simulation_id}.html"
            out_path = os.path.join(self.engine.output_dir, out_filename)
            self.engine.export_interactive_simulation_html(spec, out_path)

            return ToolResult(
                success=True,
                output={
                    "simulation_id": spec.simulation_id,
                    "title": spec.title,
                    "category": spec.category,
                    "duration_sec": spec.duration_sec,
                    "is_true_spatial_4d": spec.is_true_spatial_4d,
                    "keyframes_count": len(spec.keyframes),
                    "components_count": len(spec.components),
                    "interactive_html_artifact": out_path,
                    "accessible_summary": spec.accessible_description,
                    "scientific_references": spec.references,
                },
            )

        except Exception as ex:
            return ToolResult(success=False, output=None, error=f"Dimension simulation failed: {str(ex)}")
