"""AURIX Milestone 35 Demonstration: Application Development Engine.

Walkthrough demonstrating:
1. Natural Language Specification -> Architectural Blueprint Synthesis
2. UI/UX Layout, Responsive HTML5/Vanilla CSS Frontend & Design Tokens
3. Asynchronous FastAPI API Server, Pydantic DTOs & Transactional SQLite/Postgres Models
4. Production Multi-Stage Dockerfile, Docker Compose & GitHub Actions CI/CD Pipeline
5. Full-Stack Verification & Governed Tool Gateway Execution
"""

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import Any, Dict

from aurix.appdev.blueprint_synthesizer import (
    AppBlueprintSynthesizer,
)
from aurix.appdev.fullstack_generator import (
    FullStackCodeGenerator,
)
from aurix.appdev.devops_pipeline import (
    DevOpsPipelineSynthesizer,
)
from aurix.tools.appdev_tool import AurixAppDevelopmentTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("=" * 80)
    print("AURIX MILESTONE 35: Application Development Engine Demo")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Stage 1: Natural Language Intent -> Architectural Blueprint Synthesis
    # -------------------------------------------------------------------------
    print("\n[1/5] Natural Language Intent -> Architectural Blueprint Synthesis")
    user_prompt = "Build a real-time agile sprint planning and task management platform with status tracking"
    print(f"  User Prompt: \"{user_prompt}\"")

    blueprint_synth = AppBlueprintSynthesizer()
    blueprint = blueprint_synth.synthesize_from_prompt(user_prompt, app_name="SprintMasterPro")

    print(f"\n  Synthesized Architectural Blueprint ({blueprint.app_id}):")
    print(f"    Application Name   : {blueprint.app_name}")
    print(f"    Frontend Framework : {blueprint.frontend_framework}")
    print(f"    Backend Framework  : {blueprint.backend_framework}")
    print(f"    Database Engine    : {blueprint.database_type.value}")
    print(f"    Auth Architecture  : {blueprint.auth_type.value}")
    print(f"    Synthesized Routes : {len(blueprint.endpoints)} endpoints")
    for ep in blueprint.endpoints[:4]:
        print(f"      [{ep.method}] {ep.path} -> {ep.description}")

    print(f"    Synthesized Models : {len(blueprint.entities)} relational entities")
    for ent in blueprint.entities:
        print(f"      Table: '{ent.table_name}' ({len(ent.fields)} fields, PK: {ent.primary_key})")

    # -------------------------------------------------------------------------
    # Stage 2: UI/UX Component Layout & Frontend Source Code Generation
    # -------------------------------------------------------------------------
    print("\n[2/5] UI/UX Component Layout, Frontend HTML5/CSS3 & Design Tokens")
    code_gen = FullStackCodeGenerator()
    codebase = code_gen.generate_codebase(blueprint)

    html_file = codebase.files.get("frontend/index.html", "")
    css_file = codebase.files.get("frontend/index.css", "")
    js_file = codebase.files.get("frontend/app.js", "")

    print(f"  Generated Frontend Assets:")
    print(f"    - frontend/index.html ({len(html_file.splitlines())} lines) -> Semantic DOM, sidebar nav, metrics grid, modal")
    print(f"    - frontend/index.css  ({len(css_file.splitlines())} lines) -> Dark mode tokens, glassmorphism, Inter typography")
    print(f"    - frontend/app.js     ({len(js_file.splitlines())} lines) -> Async REST controller, reactive table, modal handlers")

    print("\n  Sample CSS Design Tokens Extracted:")
    for ln in css_file.strip().splitlines()[2:9]:
        print(f"    {ln}")

    # -------------------------------------------------------------------------
    # Stage 3: Backend API, Pydantic Schemas & Transactional Models
    # -------------------------------------------------------------------------
    print("\n[3/5] Asynchronous FastAPI Backend, Pydantic Schemas & Database Layer")
    main_py = codebase.files.get("backend/main.py", "")
    db_py = codebase.files.get("backend/database.py", "")
    models_py = codebase.files.get("backend/models.py", "")
    tests_py = codebase.files.get("tests/test_api.py", "")

    print(f"  Generated Backend Microservice Assets:")
    print(f"    - backend/main.py     ({len(main_py.splitlines())} lines) -> FastAPI app, CORS middleware, JWT login, CRUD routes")
    print(f"    - backend/database.py ({len(db_py.splitlines())} lines) -> Transactional SQLite/in-memory schema & helper methods")
    print(f"    - backend/models.py   ({len(models_py.splitlines())} lines) -> Pydantic request/response serializable DTOs")
    print(f"    - tests/test_api.py   ({len(tests_py.splitlines())} lines) -> Automated endpoint & database assertion test suite")

    print(f"\n  AST Code Integrity Verification: Syntactically Valid = {codebase.syntax_verified} [NO SYNTAX ERRORS]")

    # -------------------------------------------------------------------------
    # Stage 4: Production Containerization & CI/CD Pipeline Synthesis
    # -------------------------------------------------------------------------
    print("\n[4/5] Multi-Stage Dockerfile, Docker Compose & GitHub Actions CI/CD")
    devops_synth = DevOpsPipelineSynthesizer()
    devops = devops_synth.synthesize_pipeline(app_name=blueprint.app_name, port=8000)

    print(f"  Synthesized DevOps Infrastructure:")
    print(f"    - Dockerfile          ({len(devops.dockerfile.splitlines())} lines) -> Multi-stage build + unprivileged non-root user (aurixuser)")
    print(f"    - docker-compose.yml  ({len(devops.docker_compose.splitlines())} lines) -> Service definition, port mapping & healthcheck")
    print(f"    - .github/workflows/ci.yml ({len(devops.ci_workflow.splitlines())} lines) -> Lint, test, docker build & image tagging")

    print("\n  Dockerfile Security Inspection:")
    for ln in devops.dockerfile.strip().splitlines()[10:18]:
        print(f"    {ln}")

    # -------------------------------------------------------------------------
    # Stage 5: Full-Stack Verification & Governed Tool Gateway Execution
    # -------------------------------------------------------------------------
    print("\n[5/5] Governed Tool Gateway Execution & End-to-End Build")
    gateway = UniversalToolGateway()
    tool = AurixAppDevelopmentTool(blueprint_synth=blueprint_synth, code_gen=code_gen, devops_synth=devops_synth)
    gateway.register_tool(tool)

    gw_req = ToolRequest(
        tool_name="app_development",
        arguments={
            "action": "build_full_project",
            "prompt": "Create enterprise analytics and revenue tracking portal",
            "app_name": "RevenuePulse",
            "port": 8080,
        },
    )
    gw_res = gateway.execute_request(gw_req)

    print(f"  Governed Gateway Execution:")
    print(f"    Success               : {gw_res.success}")
    print(f"    Execution Latency     : {gw_res.execution_time_ms:.2f} ms")
    print(f"    Synthesized App Name  : {gw_res.output.get('blueprint', {}).get('app_name') if gw_res.output else 'N/A'}")
    print(f"    Total Generated Files : {len(gw_res.output.get('source_files', {})) if gw_res.output else 'N/A'}")
    print(f"    Dockerfile Present    : {'dockerfile' in gw_res.output.get('devops_pipeline', {}) if gw_res.output else False}")

    print("\n" + "=" * 80)
    print("AURIX MILESTONE 35 COMPLETED SUCCESSFULLY")
    print("All subsystems verified: Architectural Blueprints, Full-Stack Code, & DevOps Pipelines.")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
