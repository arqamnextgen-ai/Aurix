"""AURIX Live Tool Adapter for Universal Tool Gateway.

Exposes live multimodal session operations, frame analysis,
and live speech turn triggers to the agent runtime.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from aurix.live.session_manager import AurixLiveSessionManager
from aurix.tools.base import BaseTool

logger = logging.getLogger("aurix.tools.live")


class AurixLiveTool(BaseTool):
    """Tool adapter enabling agents to interact with real-time live sessions."""

    def __init__(self, session_manager: Optional[AurixLiveSessionManager] = None) -> None:
        self.session_manager = session_manager or AurixLiveSessionManager()

    @property
    def name(self) -> str:
        return "live_multimodal_core"

    @property
    def description(self) -> str:
        return (
            "Interacts with AURIX Live real-time voice, camera, and screen sessions. "
            "Supported actions: start_session, end_session, process_frame, send_spoken_turn, "
            "toggle_mic, toggle_camera, toggle_screen, get_status."
        )

    def execute(self, action: str, **kwargs: Any) -> Dict[str, Any]:
        """Executes live session commands with safety validation."""
        act = action.lower().strip()

        if act == "start_session":
            mode = kwargs.get("mode", "voice")
            language = kwargs.get("language", "en")
            consent = kwargs.get("consent_recording", False)
            return self.session_manager.start_session(mode=mode, language=language, consent_recording=consent)

        elif act == "end_session":
            session_id = kwargs.get("session_id", "")
            return self.session_manager.end_session(session_id)

        elif act == "process_frame":
            session_id = kwargs.get("session_id", "")
            base64_frame = kwargs.get("base64_frame", "")
            query = kwargs.get("query", "")
            source = kwargs.get("source", "CAMERA_FRONT")
            return self.session_manager.process_incoming_frame(
                session_id=session_id,
                base64_frame=base64_frame,
                query=query,
                source_name=source,
            )

        elif act == "send_spoken_turn":
            session_id = kwargs.get("session_id", "")
            transcript = kwargs.get("transcript", "")
            language = kwargs.get("language", "en")
            return self.session_manager.process_user_speech_turn(
                session_id=session_id,
                transcript=transcript,
                language=language,
            )

        elif act == "toggle_mic":
            session_id = kwargs.get("session_id", "")
            active = kwargs.get("active", True)
            return self.session_manager.toggle_mic(session_id, active)

        elif act == "toggle_camera":
            session_id = kwargs.get("session_id", "")
            active = kwargs.get("active", True)
            return self.session_manager.toggle_camera(session_id, active)

        elif act == "toggle_screen":
            session_id = kwargs.get("session_id", "")
            active = kwargs.get("active", True)
            return self.session_manager.toggle_screen_share(session_id, active)

        elif act == "get_status":
            session_id = kwargs.get("session_id", "")
            sess = self.session_manager.get_session(session_id)
            if not sess:
                return {"error": "Session not found", "active": False}
            return {
                "active": True,
                "session_id": sess.session_id,
                "mode": sess.mode,
                "state": sess.state.value,
                "language": sess.language,
                "camera_active": sess.camera_active,
                "mic_active": sess.mic_active,
                "screen_active": sess.screen_active,
                "history_length": len(sess.conversation_history),
            }

        return {"error": f"Unknown action '{action}' for live_multimodal_core tool"}
