"""Unit tests for Milestone 35: AURIX Application Development Engine."""

import pytest
from typing import Any, Dict

from aurix.appdev.blueprint_synthesizer import (
    AppBlueprintSynthesizer,
    DatabaseType,
    AuthType,
)
from aurix.appdev.fullstack_generator import (
    FullStackCodeGenerator,
)
from aurix.appdev.devops_pipeline import (
    DevOpsPipelineSynthesizer,
)
from aurix.tools.appdev_tool import AurixAppDevelopmentTool


class TestAppDevelopmentEngine:
    """Test suite verifying architectural blueprints, full-stack code synthesis, and DevOps container pipelines."""

    def test_blueprint_synthesis_task_manager(self) -> None:
        synth = AppBlueprintSynthesizer()
        prompt = "Create an agile task management board with task tracking, status, and user assignment."

        bp = synth.synthesize_from_prompt(prompt)
        assert bp.app_name == "AgileTaskManager"
        assert bp.auth_type == AuthType.JWT_BEARER
        assert len(bp.endpoints) >= 5
        assert any(e.path == "/health" for e in bp.endpoints)
        assert any(e.path == "/api/v1/items" for e in bp.endpoints)

        # Entity check
        entity_names = [ent.name for ent in bp.entities]
        assert "User" in entity_names
        assert "TaskItem" in entity_names

        # UI components check
        assert len(bp.ui_components) >= 2
        assert any(c.name == "DashboardView" for c in bp.ui_components)

    def test_blueprint_synthesis_ecommerce(self) -> None:
        synth = AppBlueprintSynthesizer()
        prompt = "Build a cloud-native ecommerce store with product inventory and orders on PostgreSQL."

        bp = synth.synthesize_from_prompt(prompt, app_name="ApexStore")
        assert bp.app_name == "ApexStore"
        assert bp.database_type == DatabaseType.POSTGRESQL

        entity_names = [ent.name for ent in bp.entities]
        assert "Product" in entity_names
        assert "Order" in entity_names

    def test_fullstack_code_generator_files_and_syntax(self) -> None:
        synth = AppBlueprintSynthesizer()
        gen = FullStackCodeGenerator()

        bp = synth.synthesize_from_prompt("Build an internal analytics metrics portal")
        codebase = gen.generate_codebase(bp)

        assert codebase.file_count >= 7
        assert codebase.total_loc > 100
        assert codebase.syntax_verified is True

        # Frontend verification
        html = codebase.files["frontend/index.html"]
        assert "<!DOCTYPE html>" in html
        assert bp.app_name in html
        assert 'id="global-search"' in html
        assert 'id="items-table"' in html

        css = codebase.files["frontend/index.css"]
        assert "--bg-primary" in css
        assert "--radius-md" in css
        assert ".metric-card" in css

        js = codebase.files["frontend/app.js"]
        assert "fetchItems()" in js
        assert "renderTable" in js

        # Backend verification
        main_py = codebase.files["backend/main.py"]
        assert "FastAPI" in main_py
        assert '@app.get("/health")' in main_py
        assert '@app.get("/api/v1/items"' in main_py

        db_py = codebase.files["backend/database.py"]
        assert "DatabaseClient" in db_py
        assert "CREATE TABLE IF NOT EXISTS items" in db_py

        models_py = codebase.files["backend/models.py"]
        assert "BaseModel" in models_py
        assert "ItemCreateRequest" in models_py

    def test_devops_pipeline_synthesis(self) -> None:
        devops = DevOpsPipelineSynthesizer()
        artifacts = devops.synthesize_pipeline(app_name="TelemetryHub", port=8080)

        # Dockerfile checks
        df = artifacts.dockerfile
        assert "FROM python:3.10-slim AS builder" in df
        assert "FROM python:3.10-slim AS runtime" in df
        assert "useradd -u 10001 -m aurixuser" in df
        assert "USER aurixuser" in df
        assert "EXPOSE 8080" in df
        assert "HEALTHCHECK" in df

        # Docker Compose checks
        dc = artifacts.docker_compose
        assert "version: '3.8'" in dc
        assert "telemetryhub_service" in dc
        assert '"8080:8080"' in dc

        # CI/CD workflow checks
        ci = artifacts.ci_workflow
        assert "name: CI/CD Pipeline - TelemetryHub" in ci
        assert "lint-and-test:" in ci
        assert "container-build:" in ci
        assert "docker/build-push-action" in ci

    def test_appdev_tool_gateway(self) -> None:
        tool = AurixAppDevelopmentTool()

        # 1. Dry run
        dry = tool.execute(action="synthesize_blueprint", dry_run=True)
        assert dry.success is True
        assert dry.output["dry_run"] is True

        # 2. Synthesize blueprint via gateway
        bp_res = tool.execute(
            action="synthesize_blueprint",
            prompt="Build a real-time IoT device monitoring platform",
            app_name="IoTCommandCenter",
        )
        assert bp_res.success is True
        assert bp_res.output["app_name"] == "IoTCommandCenter"
        assert len(bp_res.output["endpoints"]) >= 5

        # 3. Generate codebase via gateway
        code_res = tool.execute(
            action="generate_codebase",
            prompt="Build a lightweight note taking service",
            app_name="QuickNotes",
        )
        assert code_res.success is True
        assert code_res.output["file_count"] >= 7
        assert code_res.output["syntax_verified"] is True

        # 4. Synthesize DevOps pipeline via gateway
        pipe_res = tool.execute(
            action="synthesize_pipeline",
            app_name="QuickNotes",
            port=5000,
        )
        assert pipe_res.success is True
        assert "QuickNotes" in pipe_res.output["dockerfile"]

        # 5. Build full end-to-end project via gateway
        full_res = tool.execute(
            action="build_full_project",
            prompt="Enterprise CRM Deals Pipeline",
            app_name="ApexCRM",
        )
        assert full_res.success is True
        assert "blueprint" in full_res.output
        assert "source_files" in full_res.output
        assert "devops_pipeline" in full_res.output
        assert len(full_res.output["source_files"]) >= 7
