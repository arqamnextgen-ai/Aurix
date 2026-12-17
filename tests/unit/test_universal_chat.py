import os
import pytest
import httpx
from aurix.server import app
from aurix.models.cognitive_engine import CognitiveResponseEngine
from aurix.models.providers.local_assistant import LocalAssistantProvider
from aurix.artifacts.pipeline import UniversalArtifactPipeline, ArtifactSecurityError


def test_natural_greetings_no_diagnostics():
    # Test cognitive engine greeting
    resp, reasoning = CognitiveResponseEngine.generate_response("Hi")
    assert resp == "Hey! How can I help you today?"
    assert not any("Milestone" in r for r in reasoning)
    assert not any("telemetry" in r.lower() for r in reasoning)

    # Test local assistant greeting
    local_prov = LocalAssistantProvider()
    res = local_prov._handle_greetings("hello")
    assert res == "Hey! How can I help you today?"

    res_how = local_prov._handle_greetings("how are you")
    assert "doing well" in res_how.lower()


@pytest.mark.asyncio
async def test_chat_api_greeting_natural_response():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/chat", json={
            "prompt": "Hi",
            "model_id": "aurix-local-assistant",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "Hey! How can I help you today?" in data["response"]
        # Ensure no infrastructure diagnostic dump
        assert "diagnostic" not in data["response"].lower()
        assert "telemetry" not in data["response"].lower()


def test_artifact_pipeline_creation_and_containment(tmp_path):
    pipeline = UniversalArtifactPipeline(storage_root=str(tmp_path))

    # 1. Valid text creation
    res = pipeline.create_text_artifact("report.md", "# Executive Summary\nAll tests pass.")
    assert res["success"] is True
    assert res["verified"] is True
    assert res["size_bytes"] > 0
    assert res["sha256"] != ""
    assert "download_token" in res

    # 2. Token resolution
    resolved = pipeline.resolve_token(res["download_token"], "report.md")
    assert resolved is not None
    path, mime, fname = resolved
    assert os.path.exists(path)
    assert fname == "report.md"

    # 3. Path traversal attack rejection
    with pytest.raises(ArtifactSecurityError):
        pipeline.get_safe_path("../../etc/passwd")

    with pytest.raises(ArtifactSecurityError):
        pipeline.verify_and_register("C:\\Windows\\System32\\calc.exe")
