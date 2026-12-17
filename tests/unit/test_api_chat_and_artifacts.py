"""Unit and integration test for AURIX API Chat, Artifacts, and Session Endpoints."""

import asyncio
import pytest
import httpx
from aurix.server import app


@pytest.mark.asyncio
async def test_api_models_endpoint():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/models")
        assert resp.status_code == 200
        data = resp.json()
        assert "models" in data
        assert len(data["models"]) >= 6
        model_ids = [m["id"] for m in data["models"]]
        assert "gemini-1.5-flash" in model_ids
        assert "aurix-local-assistant" in model_ids


@pytest.mark.asyncio
async def test_api_chat_local_assistant():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/chat",
            json={"prompt": "Explain the architecture of AURIX", "model_id": "aurix-local-assistant"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["model_id"] == "aurix-local-assistant"
        assert "AURIX" in data["response"]
        assert len(data["reasoning_steps"]) > 0


@pytest.mark.asyncio
async def test_api_chat_document_generation_artifact():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/chat",
            json={"prompt": "Create an executive PDF report on cybersecurity metrics", "model_id": "aurix-local-assistant"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "artifacts" in data
        assert len(data["artifacts"]) > 0
        artifact = data["artifacts"][0]
        assert artifact["doc_type"] == "PDF"
        assert artifact["filename"].endswith(".pdf")

        # Test artifact download endpoint
        dl_resp = await client.get(artifact["download_url"])
        assert dl_resp.status_code == 200
        assert len(dl_resp.content) > 0


@pytest.mark.asyncio
async def test_api_chat_sessions_persistence():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        session_payload = {
            "title": "Automated Test Session",
            "messages": [
                {"sender": "user", "content": "How do I scaffold a project?"},
                {"sender": "assistant", "content": "Use the App Development Engine."},
            ],
        }
        create_resp = await client.post("/api/chat/sessions", json=session_payload)
        assert create_resp.status_code == 200
        session_id = create_resp.json()["session"]["id"]

        # Fetch sessions
        list_resp = await client.get("/api/chat/sessions")
        assert list_resp.status_code == 200
        sessions = list_resp.json()["sessions"]
        assert any(s["id"] == session_id for s in sessions)

        # Delete session
        del_resp = await client.delete(f"/api/chat/sessions/{session_id}")
        assert del_resp.status_code == 200
