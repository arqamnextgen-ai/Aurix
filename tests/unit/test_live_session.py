"""Unit & Integration Tests for AURIX Live (Milestone 57).

Verifies real-time voice, video, screen sharing, barge-in detection,
security policy, session lifecycle, tool adapter, and FastAPI REST/WebSocket endpoints.
"""

import base64
import io
import pytest
from PIL import Image
import httpx

from aurix.server import app, _live_session_manager
from aurix.live.security_policy import (
    LiveSessionSecurityPolicy,
    LiveSessionState,
    MediaPermissionType,
)
from aurix.live.audio_pipeline import RealTimeAudioPipeline
from aurix.live.vision_adapter import FrameSource, LiveVisionAdapter, VideoFrameProcessor
from aurix.live.session_manager import AurixLiveSessionManager
from aurix.tools.live_tool import AurixLiveTool


def create_dummy_base64_image(width: int = 100, height: int = 100, color: str = "blue") -> str:
    """Generates a small valid base64-encoded JPEG image."""
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"


def test_security_policy_permissions_and_purge():
    policy = LiveSessionSecurityPolicy()
    sess_id = "test_sess_001"

    # Initially no permissions
    assert not policy.has_permission(sess_id, MediaPermissionType.MICROPHONE)

    # Grant mic and camera
    policy.grant_permission(sess_id, MediaPermissionType.MICROPHONE)
    policy.grant_permission(sess_id, MediaPermissionType.CAMERA)
    assert policy.has_permission(sess_id, MediaPermissionType.MICROPHONE)
    assert policy.has_permission(sess_id, MediaPermissionType.CAMERA)
    assert not policy.has_permission(sess_id, MediaPermissionType.SCREEN_SHARE)

    # Revoke camera
    policy.revoke_permission(sess_id, MediaPermissionType.CAMERA)
    assert not policy.has_permission(sess_id, MediaPermissionType.CAMERA)

    # Purge
    purge_res = policy.purge_session_security(sess_id)
    assert purge_res["purged"] is True
    assert purge_res["zero_retention_enforced"] is True
    assert not policy.has_permission(sess_id, MediaPermissionType.MICROPHONE)


def test_audio_pipeline_vad_and_barge_in():
    pipeline = RealTimeAudioPipeline(sample_rate=16000, vad_energy_threshold=0.01)

    # 1. Silence chunk: 1600 bytes of zeros (800 int16 samples)
    silence = b"\x00" * 1600
    meta, barge_in = pipeline.process_chunk(silence, agent_is_speaking=False)
    assert meta.energy_rms == 0.0
    assert not meta.is_speech
    assert not barge_in

    # 2. Loud sine / square wave tone
    import struct
    loud_samples = [15000 if i % 2 == 0 else -15000 for i in range(800)]
    loud_bytes = struct.pack(f"<{len(loud_samples)}h", *loud_samples)

    # First loud chunk while agent speaking (consecutive chunk = 1)
    meta1, barge1 = pipeline.process_chunk(loud_bytes, agent_is_speaking=True)
    assert meta1.is_speech
    assert not barge1  # Requires 2 consecutive chunks

    # Second loud chunk while agent speaking (consecutive chunk = 2 -> barge-in triggered!)
    meta2, barge2 = pipeline.process_chunk(loud_bytes, agent_is_speaking=True)
    assert meta2.is_speech
    assert barge2 is True


def test_vision_adapter_frame_processing_and_cognitive_fallback():
    adapter = LiveVisionAdapter(api_key=None)  # Forces deterministic cognitive analysis
    b64 = create_dummy_base64_image(120, 80, color="green")

    frame = adapter.frame_processor.decode_base64_frame(b64, source=FrameSource.CAMERA_FRONT)
    assert frame.width == 120
    assert frame.height == 80
    assert frame.format == "jpeg"

    # Multimodal analysis query
    analysis = adapter.analyze_frame(
        frame=frame,
        user_query="Can you read this document?",
    )
    assert "text" in analysis
    assert analysis["provider"] == "aurix-cognitive-vision-engine"
    assert "document" in analysis["text"].lower() or "frame" in analysis["text"].lower()


def test_live_session_manager_lifecycle():
    manager = AurixLiveSessionManager(api_key=None)

    # Start video session
    start_info = manager.start_session(mode="video", language="en")
    sess_id = start_info["session_id"]
    token = start_info["token"]
    assert start_info["mode"] == "video"
    assert start_info["camera_active"] is True
    assert start_info["mic_active"] is True

    # Validate token
    assert manager.validate_session_token(sess_id, token) is True
    assert manager.validate_session_token(sess_id, "invalid_token") is False

    # Process frame
    b64 = create_dummy_base64_image(64, 64)
    frame_res = manager.process_incoming_frame(sess_id, b64, query="Identify this object")
    assert frame_res["success"] is True
    assert frame_res["state"] == LiveSessionState.SPEAKING.value

    # Process speech turn
    turn_res = manager.process_user_speech_turn(sess_id, "Hello AURIX!", language="en")
    assert turn_res["success"] is True
    assert "Hello" in turn_res["response_text"] or "listening" in turn_res["response_text"]

    # Toggle mic
    mic_res = manager.toggle_mic(sess_id, False)
    assert mic_res["mic_active"] is False
    assert mic_res["state"] == LiveSessionState.MUTED.value

    # End session
    end_res = manager.end_session(sess_id)
    assert end_res["success"] is True
    assert end_res["state"] == LiveSessionState.ENDED.value
    assert manager.get_session(sess_id) is None


def test_live_tool_adapter():
    tool = AurixLiveTool()
    assert tool.name == "live_multimodal_core"

    # Start session via tool
    res = tool.execute("start_session", mode="voice", language="hi")
    sess_id = res["session_id"]
    assert sess_id.startswith("live_")

    # Status check
    status = tool.execute("get_status", session_id=sess_id)
    assert status["active"] is True
    assert status["language"] == "hi"

    # Send spoken turn in Hindi
    turn = tool.execute("send_spoken_turn", session_id=sess_id, transcript="Namaste AURIX", language="hi")
    assert turn["success"] is True
    assert "नमस्ते" in turn["response_text"]

    # End session
    end = tool.execute("end_session", session_id=sess_id)
    assert end["success"] is True


@pytest.mark.asyncio
async def test_live_rest_api_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Start session
        start_resp = await client.post(
            "/api/live/session/start",
            json={"mode": "video", "language": "en", "consent_recording": False},
        )
        assert start_resp.status_code == 200
        start_data = start_resp.json()
        sess_id = start_data["session_id"]
        assert sess_id.startswith("live_")

        # 2. Get status
        status_resp = await client.get(f"/api/live/session/{sess_id}/status")
        assert status_resp.status_code == 200
        assert status_resp.json()["active"] is True

        # 3. Post speech message
        msg_resp = await client.post(
            "/api/live/message",
            json={"session_id": sess_id, "transcript": "What can you see?"},
        )
        assert msg_resp.status_code == 200
        msg_data = msg_resp.json()
        assert msg_data["success"] is True
        assert len(msg_data["response_text"]) > 0

        # 4. Post camera frame
        b64 = create_dummy_base64_image(50, 50)
        frame_resp = await client.post(
            "/api/live/frame",
            json={"session_id": sess_id, "base64_frame": b64, "query": "Inspect screen"},
        )
        assert frame_resp.status_code == 200
        assert frame_resp.json()["success"] is True

        # 5. Media control
        ctrl_resp = await client.post(
            "/api/live/session/control",
            json={"session_id": sess_id, "action": "toggle_mic", "active": False},
        )
        assert ctrl_resp.status_code == 200
        assert ctrl_resp.json()["mic_active"] is False

        # 6. End session
        end_resp = await client.post(
            "/api/live/session/end",
            json={"session_id": sess_id},
        )
        assert end_resp.status_code == 200
        assert end_resp.json()["success"] is True


import json
import asyncio


class MockWebSocket:
    """Mock WebSocket for testing FastAPI websocket handler directly."""

    def __init__(self, incoming_messages: list):
        self.incoming = list(incoming_messages)
        self.sent_messages: list = []
        self.accepted = False
        self.closed = False

    async def accept(self):
        self.accepted = True

    async def close(self):
        self.closed = True

    async def receive_text(self) -> str:
        if not self.incoming:
            # Emulate clean disconnect when done
            from fastapi import WebSocketDisconnect
            raise WebSocketDisconnect()
        return self.incoming.pop(0)

    async def send_json(self, data: dict):
        self.sent_messages.append(data)


@pytest.mark.asyncio
async def test_live_websocket_connection_and_barge_in():
    from aurix.server import websocket_live_endpoint

    start_info = _live_session_manager.start_session(mode="voice", language="en")
    sess_id = start_info["session_id"]

    # Queue incoming messages: ping, barge_in, user_speech_final
    mock_ws = MockWebSocket([
        json.dumps({"type": "ping"}),
        json.dumps({"type": "barge_in"}),
        json.dumps({"type": "user_speech_final", "transcript": "Hello Aurix Live!"}),
    ])

    await websocket_live_endpoint(mock_ws, sess_id)

    assert mock_ws.accepted is True
    # Verify sent responses
    msg_types = [m["type"] for m in mock_ws.sent_messages]
    assert "connected" in msg_types
    assert "pong" in msg_types
    assert "barge_in_ack" in msg_types
    assert "state_change" in msg_types
    assert "agent_speech" in msg_types

    agent_speech_msg = next(m for m in mock_ws.sent_messages if m["type"] == "agent_speech")
    assert "response_text" in agent_speech_msg
    assert len(agent_speech_msg["response_text"]) > 0

    _live_session_manager.end_session(sess_id)
