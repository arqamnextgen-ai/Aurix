"""Automated Verification Suite for the AURIX API Platform.

Validates:
- Cryptographic API Key Generation and SHA-256 Hashing at Rest
- Bearer Authentication and Zero-Trust Rejection
- Revoked Key Invalidation and Cross-Tenant Isolation
- OpenAI-compatible Model Catalog & Canonical Alias Resolution
- 12-Capability Matrix Status and Transparent Disclosure
- Chat Completions Inference & Telemetry Accounting
- Server-Sent Events (SSE) Streaming
- Sliding-window Rate Limiting Enforcement
- Python Client SDK Ergonomics & Error Handling
"""

import json
import time
import pytest
import httpx
from aurix.server import app
from aurix.api.key_manager import global_api_key_manager
from aurix.sdk.client import Aurix
from aurix.sdk.exceptions import AuthenticationError, InvalidRequestError, RateLimitError


@pytest.fixture
def test_keys():
    """Generates clean test keys for isolated verification."""
    # User 1 key
    user1_key, user1_meta = global_api_key_manager.create_api_key(
        user_id="user_alpha",
        name="Alpha CI Key",
        tier="pro",
        rate_limit_rpm=5,
    )
    # User 2 key
    user2_key, user2_meta = global_api_key_manager.create_api_key(
        user_id="user_beta",
        name="Beta CI Key",
        tier="developer_api",
        rate_limit_rpm=60,
    )
    return {
        "user1": {"key": user1_key, "meta": user1_meta},
        "user2": {"key": user2_key, "meta": user2_meta},
    }


@pytest.mark.asyncio
async def test_api_key_creation_and_hash_at_rest():
    """API-01: Verifies key prefix, secret generation, and SHA-256 hash at rest."""
    plaintext_key, record = global_api_key_manager.create_api_key(
        user_id="sec_tester",
        name="Security Test Key",
        tier="ultra",
    )
    assert plaintext_key.startswith("aurix_sk_live_")
    assert len(plaintext_key) > 40
    assert record["key_id"].startswith("key_")
    assert record["status"] == "active"
    assert "key_hash" in record
    assert record["key_hash"] != plaintext_key
    assert len(record["key_hash"]) == 64  # SHA-256 hex length
    assert record["key_prefix"].startswith("aurix_sk_live_")


@pytest.mark.asyncio
async def test_api_key_authentication_success(test_keys):
    """API-02: Valid API key grants access to protected endpoints."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            "/v1/usage",
            headers={"Authorization": f"Bearer {test_keys['user1']['key']}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["user_id"] == "user_alpha"
        assert data["tier"] == "pro"


@pytest.mark.asyncio
async def test_invalid_api_key_rejection():
    """API-03: Malformed or unauthenticated keys are rejected with HTTP 401."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # No header
        resp = await client.get("/v1/usage")
        assert resp.status_code == 401
        assert "Missing API key" in resp.json()["detail"]["error"]["message"]

        # Bogus key
        resp2 = await client.get(
            "/v1/usage",
            headers={"Authorization": "Bearer aurix_sk_live_fakefakefakefake1234"},
        )
        assert resp2.status_code == 401
        assert "Incorrect or revoked" in resp2.json()["detail"]["error"]["message"]


@pytest.mark.asyncio
async def test_revoked_api_key_rejection(test_keys):
    """API-04: Revoked keys are rejected immediately upon subsequent requests."""
    key = test_keys["user1"]["key"]
    key_id = test_keys["user1"]["meta"]["key_id"]

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Verify working
        resp1 = await client.get(
            "/v1/usage",
            headers={"Authorization": f"Bearer {key}"},
        )
        assert resp1.status_code == 200

        # 2. Revoke key
        revoked = global_api_key_manager.revoke_key(key_id=key_id, user_id="user_alpha")
        assert revoked is True

        # 3. Subsequent request must fail with 401
        resp2 = await client.get(
            "/v1/usage",
            headers={"Authorization": f"Bearer {key}"},
        )
        assert resp2.status_code == 401


@pytest.mark.asyncio
async def test_cross_tenant_isolation(test_keys):
    """API-05: User Alpha cannot revoke or tamper with User Beta's key."""
    beta_key_id = test_keys["user2"]["meta"]["key_id"]

    # Alpha tries to revoke Beta's key -> must fail
    revoked = global_api_key_manager.revoke_key(key_id=beta_key_id, user_id="user_alpha")
    assert revoked is False

    # Beta's key should remain active
    record = global_api_key_manager.validate_key(test_keys["user2"]["key"])
    assert record is not None
    assert record["status"] == "active"


@pytest.mark.asyncio
async def test_models_catalog_endpoint(test_keys):
    """API-06: GET /v1/models lists eligible models and aliases."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            "/v1/models",
            headers={"Authorization": f"Bearer {test_keys['user2']['key']}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["object"] == "list"
        model_ids = [m["id"] for m in data["data"]]
        assert "aurix-origin" in model_ids
        assert "aurix-apex" in model_ids
        assert "aurix-vector" in model_ids
        assert "aurix-quanta" in model_ids


@pytest.mark.asyncio
async def test_capabilities_catalog_transparent_statuses():
    """API-07: GET /v1/capabilities returns honest statuses without false marketing claims."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/v1/capabilities")
        assert resp.status_code == 200
        data = resp.json()
        assert data["object"] == "list"
        assert len(data["data"]) == 12

        cap_by_id = {c["id"]: c for c in data["data"]}
        # Verify genuine available features
        assert cap_by_id["conversational_ai"]["status"] == "AVAILABLE"
        assert cap_by_id["reasoning_problem_solving"]["status"] == "AVAILABLE"
        assert cap_by_id["coding_software_engineering"]["status"] == "AVAILABLE"
        assert cap_by_id["document_processing"]["status"] == "AVAILABLE"

        # Verify honest preview / unconfigured features
        assert cap_by_id["vision_image_understanding"]["status"] == "PREVIEW"
        assert cap_by_id["audio_voice"]["status"] == "PREVIEW"
        assert cap_by_id["image_generation"]["status"] == "NOT CONFIGURED"
        assert cap_by_id["video_generation"]["status"] == "NOT CONFIGURED"
        assert "Requires external video provider credentials" in cap_by_id["video_generation"]["provider_status"]


@pytest.mark.asyncio
async def test_chat_completions_execution(test_keys):
    """API-08: POST /v1/chat/completions produces valid OpenAI response."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "model": "aurix-origin",
            "messages": [
                {"role": "user", "content": "Explain artificial intelligence in simple terms."}
            ],
            "temperature": 0.7,
        }
        resp = await client.post(
            "/v1/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {test_keys['user2']['key']}"},
        )
        assert resp.status_code == 200
        res = resp.json()
        assert res["object"] == "chat.completion"
        assert res["model"] == "aurix-origin"
        assert len(res["choices"]) > 0
        assert len(res["choices"][0]["message"]["content"]) > 10
        assert res["usage"]["total_tokens"] > 0


@pytest.mark.asyncio
async def test_chat_completions_sse_streaming(test_keys):
    """API-09: POST /v1/chat/completions with stream=true yields SSE chunks."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "model": "aurix-origin",
            "messages": [
                {"role": "user", "content": "Write hello world in python"}
            ],
            "stream": True,
        }
        resp = await client.post(
            "/v1/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {test_keys['user2']['key']}"},
        )
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers["content-type"]
        body = resp.text
        assert "data: " in body
        assert "data: [DONE]" in body
        assert "chat.completion.chunk" in body


@pytest.mark.asyncio
async def test_rate_limiting_enforcement():
    """API-10: Sliding-window rate limiter returns HTTP 429 when cap is exceeded."""
    # Key with RPM limit = 2
    tight_key, _ = global_api_key_manager.create_api_key(
        user_id="tight_limiter",
        name="Rate Limit Test",
        rate_limit_rpm=2,
    )

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Req 1: OK
        r1 = await client.get("/v1/usage", headers={"Authorization": f"Bearer {tight_key}"})
        assert r1.status_code == 200

        # Req 2: OK
        r2 = await client.get("/v1/usage", headers={"Authorization": f"Bearer {tight_key}"})
        assert r2.status_code == 200

        # Req 3: Must trigger HTTP 429
        r3 = await client.get("/v1/usage", headers={"Authorization": f"Bearer {tight_key}"})
        assert r3.status_code == 429
        assert "Rate limit reached" in r3.json()["detail"]["error"]["message"]
        assert "Retry-After" in r3.headers


@pytest.mark.asyncio
async def test_usage_telemetry_recording(test_keys):
    """API-11: Token usage increments accurately upon completion."""
    key = test_keys["user2"]["key"]
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Check initial usage
        u1 = await client.get("/v1/usage", headers={"Authorization": f"Bearer {key}"})
        tokens_before = u1.json()["tokens_prompt"] + u1.json()["tokens_completion"]

        # Call completion
        await client.post(
            "/v1/chat/completions",
            json={"model": "aurix-origin", "messages": [{"role": "user", "content": "Test prompt"}]},
            headers={"Authorization": f"Bearer {key}"},
        )

        # Check subsequent usage
        u2 = await client.get("/v1/usage", headers={"Authorization": f"Bearer {key}"})
        tokens_after = u2.json()["tokens_prompt"] + u2.json()["tokens_completion"]
        assert tokens_after > tokens_before


def test_python_sdk_initialization_and_validation():
    """API-12: SDK rejects missing keys and initializes cleanly."""
    with pytest.raises(AuthenticationError):
        Aurix(api_key="")

    client = Aurix(api_key="aurix_sk_live_testclient123456789")
    assert client.api_key == "aurix_sk_live_testclient123456789"
    assert client.base_url == "http://localhost:8000/v1"


@pytest.mark.asyncio
async def test_unauthenticated_api_key_creation_rejected():
    """API-13: Unauthenticated visitors cannot list or create API keys (HTTP 401)."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # GET /v1/api-keys without credentials
        r_get = await client.get("/v1/api-keys")
        assert r_get.status_code == 401
        assert "Authentication required" in r_get.json()["detail"]["error"]["message"]

        # POST /v1/api-keys without credentials
        r_post = await client.post("/v1/api-keys", json={"name": "Attacker Key"})
        assert r_post.status_code == 401
        assert "Authentication required" in r_post.json()["detail"]["error"]["message"]


@pytest.mark.asyncio
async def test_developer_registration_login_and_authenticated_key_lifecycle():
    """API-14: Developer registers, logs in, manages keys with tenant isolation."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        test_email = f"dev_{int(time.time()*1000)}@aurix.ai"
        test_pass = "supersecurepass123"

        # 1. Register new account
        r_reg = await client.post(
            "/v1/auth/register",
            json={"email": test_email, "password": test_pass, "name": "Test Engineer"},
        )
        assert r_reg.status_code == 200
        reg_data = r_reg.json()
        assert reg_data["email"] == test_email
        sess_token = reg_data["session_token"]
        user_id = reg_data["user_id"]
        assert sess_token.startswith("aurix_sess_")

        # 2. Get profile with session token
        r_me = await client.get(
            "/v1/auth/me",
            headers={"Authorization": f"Bearer {sess_token}"},
        )
        assert r_me.status_code == 200
        assert r_me.json()["user_id"] == user_id

        # 3. Create API key with authenticated session
        r_key = await client.post(
            "/v1/api-keys",
            json={"name": "Production Service Key", "scopes": ["model:chat", "model:reasoning"]},
            headers={"Authorization": f"Bearer {sess_token}"},
        )
        assert r_key.status_code == 200
        key_data = r_key.json()
        raw_secret = key_data["api_key"]
        key_id = key_data["key_id"]
        assert raw_secret.startswith("aurix_sk_live_")

        # 4. List keys for this user
        r_list = await client.get(
            "/v1/api-keys",
            headers={"Authorization": f"Bearer {sess_token}"},
        )
        assert r_list.status_code == 200
        keys_list = r_list.json()
        assert len(keys_list) >= 1
        assert any(k["key_id"] == key_id for k in keys_list)
        # Verify raw secret is never returned in listing
        for k in keys_list:
            assert "api_key" not in k

        # 5. Revoke key
        r_rev = await client.delete(
            f"/v1/api-keys/{key_id}",
            headers={"Authorization": f"Bearer {sess_token}"},
        )
        assert r_rev.status_code == 200
        assert r_rev.json()["status"] == "revoked"

        # 6. Logout
        r_logout = await client.post(
            "/v1/auth/logout",
            headers={"Authorization": f"Bearer {sess_token}"},
        )
        assert r_logout.status_code == 200

        # 7. Post-logout attempt must be 401
        r_after = await client.get(
            "/v1/api-keys",
            headers={"Authorization": f"Bearer {sess_token}"},
        )
        assert r_after.status_code == 401
