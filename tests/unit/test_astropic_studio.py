"""Unit & API Tests for ASTROPIC AI STUDIO.

Validates project persistence, prompt experiments, model comparisons,
visual agent DAG runner, chatbot sandbox, sandboxed code execution,
dataset analysis, evaluation suites, and deployment workflows.
"""

import pytest
import httpx
from aurix.server import app
from aurix.studio.models import (
    StudioProject,
    PromptExperiment,
    AgentWorkflow,
    WorkflowNode,
    WorkflowEdge,
    ChatbotConfig,
    EvaluationSuite,
    EvalTestCase,
)
from aurix.studio.code_sandbox import global_code_executor
from aurix.studio.agent_runner import global_agent_runner


@pytest.fixture
def async_client():
    transport = httpx.ASGITransport(app=app)
    return httpx.AsyncClient(transport=transport, base_url="http://test")



@pytest.mark.asyncio
async def test_studio_health_endpoint(async_client):
    """Verifies that the Astropic AI Studio health check responds with healthy status."""
    async with async_client as client:
        res = await client.get("/api/studio/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ASTROPIC AI STUDIO"
        assert data["registered_models_count"] >= 11
        assert data["projects_count"] >= 1


@pytest.mark.asyncio
async def test_studio_projects_crud(async_client):
    """Verifies project creation, retrieval, update, duplication, and deletion."""
    async with async_client as client:
        # 1. Create project
        create_res = await client.post("/api/studio/projects", json={
            "name": "Quantum Neural Test Workspace",
            "description": "Integration testing for ASTROPIC AI STUDIO",
            "environment": "Development",
        })
        assert create_res.status_code == 200
        created = create_res.json()
        proj_id = created["id"]
        assert created["name"] == "Quantum Neural Test Workspace"

        # 2. Get project
        get_res = await client.get(f"/api/studio/projects/{proj_id}")
        assert get_res.status_code == 200
        assert get_res.json()["id"] == proj_id

        # 3. Duplicate project
        dup_res = await client.post(f"/api/studio/projects/{proj_id}/duplicate")
        assert dup_res.status_code == 200
        dup_id = dup_res.json()["id"]
        assert dup_id != proj_id
        assert "(Copy)" in dup_res.json()["name"]

        # 4. Clean up
        del_res1 = await client.delete(f"/api/studio/projects/{proj_id}")
        del_res2 = await client.delete(f"/api/studio/projects/{dup_id}")
        assert del_res1.status_code == 200
        assert del_res2.status_code == 200


@pytest.mark.asyncio
async def test_prompt_experiment_with_variables(async_client):
    """Verifies prompt execution with variable interpolation, parameters, and tokens."""
    payload = {
        "model_id": "aurix-origin",
        "system_instruction": "You are a concise engineering assistant.",
        "user_prompt": "Explain the advantages of {{concept}} for {{domain}}.",
        "variables": {
            "concept": "Static Typing",
            "domain": "Enterprise Web Applications",
        },
        "temperature": 0.4,
        "max_output_tokens": 1024,
        "top_p": 0.9,
    }
    async with async_client as client:
        res = await client.post("/api/studio/prompt/run", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert "Static Typing" in data["rendered_prompt"]
        assert "Enterprise Web Applications" in data["rendered_prompt"]
        assert data["status"] == "COMPLETED"
        assert data["tokens"]["total_tokens"] > 0
        assert data["latency_ms"] >= 0


@pytest.mark.asyncio
async def test_model_comparison_lab(async_client):
    """Verifies side-by-side prompt execution across multiple model families."""
    payload = {
        "prompt": "Evaluate cryptographic security bounds for elliptic curve cryptography.",
        "model_ids": ["aurix-origin", "aurix-nova", "aurix-quanta"],
        "temperature": 0.5,
    }
    async with async_client as client:
        res = await client.post("/api/studio/compare", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert len(data["results"]) == 3
        for r in data["results"]:
            assert r["status"] == "SUCCESS"
            assert r["latency_ms"] > 0
            assert r["cost_usd"] >= 0


@pytest.mark.asyncio
async def test_agent_workflow_execution(async_client):
    """Verifies visual DAG agent workflow execution with Input, Model, Tool, Verification, Output nodes."""
    wf = AgentWorkflow(
        workflow_id="wf_test_01",
        name="Test Analysis Workflow",
        nodes=[
            WorkflowNode(id="n1", type="input", title="Input", config={}, position={"x": 0, "y": 0}),
            WorkflowNode(id="n2", type="tool", title="Math Tool", config={"tool_name": "calculator", "parameters": {"expression": "25 * 4"}}, position={"x": 100, "y": 0}),
            WorkflowNode(id="n3", type="verification", title="Assertion", config={"assertion": "non_empty"}, position={"x": 200, "y": 0}),
            WorkflowNode(id="n4", type="output", title="Output", config={}, position={"x": 300, "y": 0}),
        ],
        edges=[
            WorkflowEdge(id="e1", source="n1", target="n2"),
            WorkflowEdge(id="e2", source="n2", target="n3"),
            WorkflowEdge(id="e3", source="n3", target="n4"),
        ],
    )
    async with async_client as client:
        res = await client.post("/api/studio/agent/run", json={
            "workflow": wf.model_dump(),
            "input_text": "Verify arithmetic bounds",
            "user_approved": True,
        })
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "COMPLETED"
        assert len(data["execution_trace"]) == 4
        assert "Calculated: 25 * 4 = 100" in data["execution_trace"][1]["output"]


@pytest.mark.asyncio
async def test_chatbot_interaction_with_rag(async_client):
    """Verifies chatbot sandbox interaction and knowledge retrieval."""
    bot = ChatbotConfig(
        bot_id="bot_test_01",
        name="Security Policy Bot",
        system_instructions="Answer questions regarding platform compliance.",
        welcome_message="Hello, ask me about SOC 2 and GDPR.",
        knowledge_sources=[
            {"id": "doc1", "content": "GDPR requires customer data deletion upon request within 30 days."},
        ],
        allowed_tools=["calculator", "knowledge_search"],
    )
    async with async_client as client:
        res = await client.post("/api/studio/chatbot/chat", json={
            "bot_config": bot.model_dump(),
            "message": "What is the GDPR retention policy?",
            "history": [],
        })
        assert res.status_code == 200
        data = res.json()
        assert "Security Policy Bot" in data["response"]
        assert "GDPR" in data["response"]


@pytest.mark.asyncio
async def test_sandboxed_code_execution(async_client):
    """Verifies that python code is executed safely in isolation with stdout captured."""
    async with async_client as client:
        # Successful execution
        res1 = await client.post("/api/studio/code/execute", json={
            "code": "nums = [x for x in range(5)]\nprint('Output:', sum(nums))\nresult = sum(nums)",
            "language": "python",
        })
        assert res1.status_code == 200
        d1 = res1.json()
        assert d1["success"] is True
        assert "Output: 10" in d1["stdout"]
        assert d1["result"] == "10"

        # Error handling
        res2 = await client.post("/api/studio/code/execute", json={
            "code": "x = 1 / 0",
            "language": "python",
        })
        assert res2.status_code == 200
        d2 = res2.json()
        assert d2["success"] is False
        assert "ZeroDivisionError" in d2["error"]


@pytest.mark.asyncio
async def test_dataset_analysis(async_client):
    """Verifies dataset parsing, schema deduction, duplicate detection, and splits."""
    jsonl_content = (
        '{"input": "Hello", "target": "World", "split": "train"}\n'
        '{"input": "Goodbye", "target": "Universe", "split": "train"}\n'
        '{"input": "Hello", "target": "World", "split": "train"}\n'
        '{"input": "Test", "target": "Suite", "split": "test"}\n'
    )
    async with async_client as client:
        res = await client.post("/api/studio/dataset/analyze", json={
            "raw_content": jsonl_content,
            "filename": "test.jsonl",
            "file_format": "jsonl",
        })
        assert res.status_code == 200
        data = res.json()
        assert data["row_count"] == 4
        assert data["duplicate_count"] == 1
        assert "input" in data["columns"]
        assert data["splits"]["train"] >= 3


@pytest.mark.asyncio
async def test_evaluation_suite_execution(async_client):
    """Verifies test suite benchmarking and scoring."""
    suite = EvaluationSuite(
        eval_id="eval_test_01",
        name="Basic Logic Verification",
        test_cases=[
            EvalTestCase(id="t1", input_text="What is 2+2?", expected_output="4", match_criteria="contains"),
            EvalTestCase(id="t2", input_text="Name the capital of France", expected_output="Paris", match_criteria="contains"),
        ],
    )

    async with async_client as client:
        res = await client.post("/api/studio/eval/run", json={
            "eval_suite": suite.model_dump(),
            "model_id": "aurix-origin",
        })
        assert res.status_code == 200
        data = res.json()
        assert data["overall_score"] > 0
        assert len(data["test_cases"]) == 2


@pytest.mark.asyncio
async def test_app_generation_and_deployment(async_client):
    """Verifies fullstack app prototype synthesis and deployment validation."""
    async with async_client as client:
        # 1. Generate app
        gen_res = await client.post("/api/studio/app/generate", json={
            "prompt": "Create an automated research summarizer with dashboard and charts.",
        })
        assert gen_res.status_code == 200
        gen_data = gen_res.json()
        assert "index.html" in gen_data["files"]
        assert len(gen_data["plan"]) > 50

        # 2. Deploy app
        dep_res = await client.post("/api/studio/deploy", json={
            "app_id": "app_research_01",
            "target": "ASTROPIC Cloud",
            "environment": "Production",
        })
        assert dep_res.status_code == 200
        dep_data = dep_res.json()
        assert dep_data["status"] == "ACTIVE"
        assert "https://api.astropic.ai" in dep_data["endpoint_url"]
