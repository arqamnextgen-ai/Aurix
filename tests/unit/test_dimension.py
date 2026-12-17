"""Comprehensive Unit & API Test Suite for AURIX Dimension 3D/4D (Milestone 56)
Tests:
- 4D Time-dependent biological cardiac simulation (ventricular contraction, pressure metrics)
- 4D Celestial Keplerian orbital mechanics (planetary positions, velocities)
- 4D Mechanical internal combustion 4-stroke cycle
- True 4D spatial visualization (SO(4) projected tesseract hypercube)
- Standalone HTML5 WebGL artifact export with timeline scrubber and speed controls
- DimensionTool Universal Tool Gateway adapter
- FastAPI REST endpoint: POST /api/dimension/simulate
"""

import os
import pytest
import httpx

from aurix.dimension import (
    AurixDimensionEngine,
    Simulation4DSpec,
    SimulationStateKeyframe,
)
from aurix.tools.dimension_tool import DimensionTool
from aurix.server import app


# ---------------------------------------------------------------------------
# 1. 4D Temporal Cardiac Simulation Test
# ---------------------------------------------------------------------------
def test_dimension_cardiac_simulation(tmp_path):
    engine = AurixDimensionEngine(output_dir=str(tmp_path))
    spec = engine.create_simulation_spec("Human heart cardiac cycle simulation", duration_sec=5.0)

    assert spec.category == "cardiac_biological"
    assert spec.is_true_spatial_4d is False
    assert len(spec.components) >= 3
    assert len(spec.keyframes) >= 50
    assert "left_ventricle_pressure_mmhg" in spec.keyframes[5].metrics

    out_html = str(tmp_path / "cardiac_sim.html")
    engine.export_interactive_simulation_html(spec, out_html)

    assert os.path.exists(out_html)
    with open(out_html, "r", encoding="utf-8") as f:
        html = f.read()
        assert "timeSlider" in html
        assert "btnPlayPause" in html
        assert "speedSelect" in html
        assert "THREE.WebGLRenderer" in html


# ---------------------------------------------------------------------------
# 2. 4D Celestial Keplerian Orbital Simulation Test
# ---------------------------------------------------------------------------
def test_dimension_orbital_simulation(tmp_path):
    engine = AurixDimensionEngine(output_dir=str(tmp_path))
    spec = engine.create_simulation_spec("Keplerian solar planetary orbits", duration_sec=4.0)

    assert spec.category == "kepler_orbital"
    assert len(spec.keyframes) >= 40
    # Check that outer and inner planet positions change over time
    k0 = spec.keyframes[0]
    k20 = spec.keyframes[20]
    pos0 = k0.object_transforms["planet_inner"]["position"]
    pos20 = k20.object_transforms["planet_inner"]["position"]
    assert pos0 != pos20


# ---------------------------------------------------------------------------
# 3. 4D Mechanical 4-Stroke Cycle Simulation Test
# ---------------------------------------------------------------------------
def test_dimension_engine_simulation(tmp_path):
    engine = AurixDimensionEngine(output_dir=str(tmp_path))
    spec = engine.create_simulation_spec("4-stroke internal combustion mechanical engine", duration_sec=6.0)

    assert spec.category == "engine_mechanical"
    assert any("Intake" in k.description for k in spec.keyframes)
    assert any("Compression" in k.description for k in spec.keyframes)
    assert any("Power" in k.description for k in spec.keyframes)
    assert any("Exhaust" in k.description for k in spec.keyframes)


# ---------------------------------------------------------------------------
# 4. True 4D Spatial Tesseract Simulation Test
# ---------------------------------------------------------------------------
def test_dimension_tesseract_spatial_4d(tmp_path):
    engine = AurixDimensionEngine(output_dir=str(tmp_path))
    spec = engine.create_simulation_spec("True 4D spatial tesseract hypercube projection", duration_sec=5.0)

    assert spec.category == "spatial_4d_tesseract"
    assert spec.is_true_spatial_4d is True
    assert "SO(4)" in spec.title or "Tesseract" in spec.title


# ---------------------------------------------------------------------------
# 5. DimensionTool Gateway Adapter Test
# ---------------------------------------------------------------------------
def test_dimension_tool_adapter(tmp_path):
    engine = AurixDimensionEngine(output_dir=str(tmp_path))
    tool = DimensionTool(engine=engine)

    res = tool.execute(
        subsystem="create_simulation",
        payload={"prompt": "Planetary orbits around sun", "duration_sec": 3.0},
    )

    assert res.success is True
    assert res.output["category"] == "kepler_orbital"
    assert os.path.exists(res.output["interactive_html_artifact"])


# ---------------------------------------------------------------------------
# 6. FastAPI Server Endpoint Test
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_api_dimension_simulate_endpoint():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/dimension/simulate",
            json={"prompt": "True 4D spatial tesseract hypercube", "duration_sec": 4.0},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["is_true_spatial_4d"] is True
        assert data["keyframes_count"] >= 40
        assert "simulation_url" in data
