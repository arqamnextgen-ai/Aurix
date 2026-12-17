"""Comprehensive Unit & Integration Test Suite for AURIX Advanced Capabilities (M55)
Tests:
- Extreme Problem-Solving Engine
- Workflow Transformation Engine & Slide Transformation Mode
- Advanced 3D Visualization Engine
- Robotics Development Accelerator & Kinematic Safety Interlocks
- Interactive 3D Playable Game Engine
- Research-to-Animated-Storybook Engine
- Universal Plugin Ecosystem & Connector Vault
- Advanced Capabilities Tool Adapter
- FastAPI Server Endpoints
"""

import os
import pytest
import httpx

from aurix.reasoning.problem_solver import ExtremeProblemSolver
from aurix.workflow.transformation_engine import WorkflowTransformationEngine
from aurix.visualization.three_d_engine import Advanced3DVisualizationEngine
from aurix.robotics.accelerator import RoboticsAccelerator
from aurix.games.game_engine import InteractiveGameEngine
from aurix.story.storybook_engine import ResearchToStorybookEngine
from aurix.plugins.connector_ecosystem import plugin_manager, UniversalPluginManager
from aurix.tools.advanced_capabilities_tool import AdvancedCapabilitiesTool
from aurix.server import app


# ---------------------------------------------------------------------------
# 1. Extreme Problem-Solving Engine Tests
# ---------------------------------------------------------------------------
def test_extreme_problem_solver():
    solver = ExtremeProblemSolver()
    problem = "Mitigate thermal throttling and latency jitter in high-frequency trading FPGA acceleration clusters."
    solution = solver.solve(problem, domain="engineering")

    assert solution.problem_statement == problem
    assert len(solution.hypotheses) >= 3
    assert solution.verification_verdict in ["VERIFIED_CONSISTENT", "QUALIFIED_PASS"]
    assert 0.0 <= solution.confidence_score <= 1.0
    assert len(solution.reproducible_steps) >= 3
    assert len(solution.limitations) >= 1
    assert "FPGA" in solution.synthesis_summary or "thermal" in solution.synthesis_summary.lower()


# ---------------------------------------------------------------------------
# 2. Workflow Transformation Engine Tests
# ---------------------------------------------------------------------------
def test_workflow_transformation_engine(tmp_path):
    # Create test workspace files with duplicates and action items
    file1 = tmp_path / "project_brief.txt"
    file1.write_text("TODO: Finalize telemetry pipeline. System architecture review completed.", encoding="utf-8")

    file2 = tmp_path / "financial_q3.csv"
    file2.write_text("revenue,cost,margin\n1000,400,600", encoding="utf-8")

    file3 = tmp_path / "project_brief_copy.txt"
    file3.write_text("TODO: Finalize telemetry pipeline. System architecture review completed.", encoding="utf-8")

    engine = WorkflowTransformationEngine(workspace_root=str(tmp_path))
    slide_out = str(tmp_path / "presentation.html")
    report = engine.run_full_transformation(str(tmp_path), presentation_output=slide_out)

    assert report.total_files_scanned == 3
    assert report.total_duplicates_found == 1
    assert report.unique_files == 2
    assert os.path.exists(slide_out)
    with open(slide_out, "r", encoding="utf-8") as f:
        html = f.read()
        assert "presentation" in html.lower() or "slide" in html.lower()


# ---------------------------------------------------------------------------
# 3. Advanced 3D Visualization Engine Tests
# ---------------------------------------------------------------------------
def test_advanced_3d_visualization(tmp_path):
    engine = Advanced3DVisualizationEngine(output_dir=str(tmp_path))
    spec = engine.generate_scene_spec("6-DOF Robotic Arm Manipulator", category="robotics")

    assert len(spec.components) >= 3
    assert spec.category == "robotics"

    out_html = str(tmp_path / "test_scene.html")
    engine.export_interactive_html(spec, out_html)

    assert os.path.exists(out_html)
    with open(out_html, "r", encoding="utf-8") as f:
        content = f.read()
        assert "THREE.WebGLRenderer" in content
        assert "OrbitControls" in content
        assert "btnExplode" in content


# ---------------------------------------------------------------------------
# 4. Robotics Development Accelerator Tests
# ---------------------------------------------------------------------------
def test_robotics_accelerator(tmp_path):
    # Create mock ROS 2 package
    pkg_dir = tmp_path / "aurix_robot_pkg"
    pkg_dir.mkdir()
    (pkg_dir / "package.xml").write_text('<package format="3"><name>aurix_nav</name></package>', encoding="utf-8")

    # Create mock URDF
    urdf_content = """
    <robot name="aurix_arm">
      <link name="base_link" />
      <link name="arm_link" />
      <joint name="shoulder_joint" type="revolute">
        <parent link="base_link" />
        <child link="arm_link" />
        <limit lower="-1.57" upper="1.57" />
      </joint>
    </robot>
    """
    (pkg_dir / "robot.urdf").write_text(urdf_content, encoding="utf-8")

    acc = RoboticsAccelerator()
    analysis = acc.analyze_robotics_workspace(str(tmp_path))

    assert analysis.is_ros2 is True
    assert "aurix_nav" in analysis.packages_found
    assert len(analysis.models) == 1
    assert analysis.models[0].robot_name == "aurix_arm"
    assert analysis.models[0].degrees_of_freedom == 1

    # Safety command validation
    safe_cmd = acc.validate_motion_command(0.5, 0.2, is_hardware_action=False)
    assert safe_cmd["allowed"] is True

    # Physical hardware action without supervisor auth must be rejected
    unsafe_cmd = acc.validate_motion_command(0.5, 0.2, is_hardware_action=True, supervisor_auth=None)
    assert unsafe_cmd["allowed"] is False
    assert "PHYSICAL_ACTION_UNAUTHORIZED" in unsafe_cmd["reason"]


# ---------------------------------------------------------------------------
# 5. Interactive 3D Playable Game Engine Tests
# ---------------------------------------------------------------------------
def test_playable_game_engine(tmp_path):
    engine = InteractiveGameEngine(output_dir=str(tmp_path))
    gdd = engine.generate_gdd("3D Space Flight Interceptor")

    assert gdd.genre == "space_flight"
    assert len(gdd.controls_map) >= 3
    assert len(gdd.entities) >= 2

    out_game = str(tmp_path / "game_build.html")
    build = engine.build_playable_html(gdd, out_game)

    assert build.build_status == "PROTOTYPE_PLAYABLE"
    assert os.path.exists(out_game)
    with open(out_game, "r", encoding="utf-8") as f:
        html = f.read()
        assert "AudioContext" in html
        assert "scoreVal" in html
        assert "healthBar" in html


# ---------------------------------------------------------------------------
# 6. Research-to-Animated-Storybook Engine Tests
# ---------------------------------------------------------------------------
def test_research_to_storybook_engine(tmp_path):
    engine = ResearchToStorybookEngine(output_dir=str(tmp_path))
    source_paper = (
        "Recent advancements demonstrate self-organizing synchronization in neural ensembles [Smith et al., 2024]. "
        "Dynamic equilibrium reduces overall thermodynamic loss [Chen, 2025]."
    )
    spec = engine.generate_storybook(source_paper, title="Symphony of the Mind")

    assert len(spec.scenes) >= 3
    assert len(spec.bibliography) >= 1
    assert any("[Smith" in b or "[Chen" in b for b in spec.bibliography)

    out_book = str(tmp_path / "storybook.html")
    engine.export_animated_storybook_html(spec, out_book)

    assert os.path.exists(out_book)
    with open(out_book, "r", encoding="utf-8") as f:
        html = f.read()
        assert "SpeechSynthesisUtterance" in html
        assert "Visual Metaphor:" in html


# ---------------------------------------------------------------------------
# 7. Universal Plugin Ecosystem Tests
# ---------------------------------------------------------------------------
def test_plugin_manager():
    mgr = UniversalPluginManager()
    connectors = mgr.list_connectors()
    assert len(connectors) >= 5

    # Connect account securely
    res = mgr.connect_account("openai_models", "sk-proj-test1234567890abcdef", user_id="test_user")
    assert res["success"] is True
    assert res["masked_credential"] == "sk-p...cdef"

    # Execute action
    exec_res = mgr.execute_connector_action(
        "openai_models",
        "chat_completion",
        {"prompt": "Analyze trading latency"},
        user_id="test_user",
    )
    assert exec_res["success"] is True

    # Audit log check
    logs = mgr.get_recent_audit_logs()
    assert len(logs) >= 2
    assert any(l["action"] == "chat_completion" for l in logs)

    # Disconnect
    disc_res = mgr.disconnect_account("openai_models", user_id="test_user")
    assert disc_res["success"] is True

    # Action after disconnect should fail
    fail_res = mgr.execute_connector_action(
        "openai_models",
        "chat_completion",
        {"prompt": "Test"},
        user_id="test_user",
    )
    assert fail_res["success"] is False


# ---------------------------------------------------------------------------
# 8. Advanced Capabilities Unified Tool Adapter Test
# ---------------------------------------------------------------------------
def test_advanced_capabilities_tool():
    tool = AdvancedCapabilitiesTool()

    # Extreme problem solver
    res_solver = tool.execute(
        subsystem="extreme_problem_solver",
        payload={"problem": "Develop fault-tolerant consensus for quantum sensor mesh."},
    )
    assert res_solver.success is True
    assert "verdict" in res_solver.output

    # 3D scene
    res_3d = tool.execute(
        subsystem="3d_visualization",
        payload={"prompt": "Solid state LiDAR unit", "category": "engineering"},
    )
    assert res_3d.success is True
    assert os.path.exists(res_3d.output["html_artifact"])


# ---------------------------------------------------------------------------
# 9. Server API Endpoints Tests
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_api_plugins_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # GET /api/plugins
        resp = await client.get("/api/plugins")
        assert resp.status_code == 200
        data = resp.json()
        assert "connectors" in data
        assert len(data["connectors"]) >= 5

        # POST /api/plugins/connect
        conn_resp = await client.post(
            "/api/plugins/connect",
            json={"connector_id": "gemini_pro", "credential_token": "AIzaSyTestApiKey987654"},
        )
        assert conn_resp.status_code == 200
        assert conn_resp.json()["status"] == "connected"

        # POST /api/plugins/execute
        exec_resp = await client.post(
            "/api/plugins/execute",
            json={"connector_id": "gemini_pro", "action": "generate_content", "params": {"prompt": "Hello"}},
        )
        assert exec_resp.status_code == 200
        assert exec_resp.json()["success"] is True

        # POST /api/capabilities/extreme_solve
        solve_resp = await client.post(
            "/api/capabilities/extreme_solve",
            json={"problem": "Balance energy storage across distributed microgrids."},
        )
        assert solve_resp.status_code == 200
        assert solve_resp.json()["confidence"] > 0

        # POST /api/capabilities/3d_visualization
        viz_resp = await client.post(
            "/api/capabilities/3d_visualization",
            json={"prompt": "Satellite Solar Panel Mechanism", "category": "engineering"},
        )
        assert viz_resp.status_code == 200
        assert "scene_url" in viz_resp.json()

        # POST /api/capabilities/playable_game
        game_resp = await client.post(
            "/api/capabilities/playable_game",
            json={"prompt": "Kinetic maze puzzle"},
        )
        assert game_resp.status_code == 200
        assert "game_url" in game_resp.json()
