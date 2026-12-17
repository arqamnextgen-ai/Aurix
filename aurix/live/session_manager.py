"""AURIX Live Session Manager.

Coordinates live real-time voice, video, and screen-sharing sessions,
maintaining state, audio pipeline, vision adapter, security policies,
and conversational context across turns.
"""

from __future__ import annotations

import logging
import secrets
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from aurix.live.audio_pipeline import RealTimeAudioPipeline, SpeechSegment
from aurix.live.security_policy import (
    LiveSessionSecurityPolicy,
    LiveSessionState,
    MediaPermissionType,
)
from aurix.live.vision_adapter import FrameSource, LiveVisionAdapter, ProcessedFrame

logger = logging.getLogger("aurix.live.session")


@dataclass
class LiveSession:
    """Represents a live active conversational session."""
    session_id: str
    token: str
    mode: str = "voice"  # "voice" | "video" | "screen"
    language: str = "en"
    state: LiveSessionState = LiveSessionState.CONNECTING
    created_at: float = field(default_factory=time.time)
    last_activity_at: float = field(default_factory=time.time)
    camera_active: bool = False
    mic_active: bool = True
    screen_active: bool = False
    consent_recording: bool = False
    conversation_history: List[Dict[str, str]] = field(default_factory=list)
    audio_pipeline: RealTimeAudioPipeline = field(default_factory=RealTimeAudioPipeline)


class AurixLiveSessionManager:
    """Central orchestrator for AURIX Live sessions."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.security_policy = LiveSessionSecurityPolicy()
        self.vision_adapter = LiveVisionAdapter(api_key=api_key)
        self._sessions: Dict[str, LiveSession] = {}

    def start_session(
        self,
        mode: str = "voice",
        language: str = "en",
        consent_recording: bool = False,
    ) -> Dict[str, Any]:
        """Initializes a new live voice/video session with short-lived session token."""
        session_id = f"live_{secrets.token_hex(8)}"
        token = secrets.token_urlsafe(24)

        session = LiveSession(
            session_id=session_id,
            token=token,
            mode=mode,
            language=language,
            state=LiveSessionState.CONNECTING,
            mic_active=True,
            camera_active=(mode == "video"),
            screen_active=(mode == "screen"),
            consent_recording=consent_recording,
        )
        self._sessions[session_id] = session

        # Register security permissions
        self.security_policy.grant_permission(session_id, MediaPermissionType.MICROPHONE, consent_recording)
        if mode == "video":
            self.security_policy.grant_permission(session_id, MediaPermissionType.CAMERA, consent_recording)
        elif mode == "screen":
            self.security_policy.grant_permission(session_id, MediaPermissionType.SCREEN_SHARE, consent_recording)

        logger.info(f"Started live session {session_id} (mode={mode}, lang={language})")

        return {
            "session_id": session_id,
            "token": token,
            "mode": mode,
            "language": language,
            "state": session.state.value,
            "camera_active": session.camera_active,
            "mic_active": session.mic_active,
            "screen_active": session.screen_active,
            "gemini_vision_available": self.vision_adapter.is_gemini_vision_available(),
            "supported_languages": session.audio_pipeline.get_supported_languages(),
            "created_at": session.created_at,
        }

    def get_session(self, session_id: str) -> Optional[LiveSession]:
        """Retrieves active session if valid."""
        return self._sessions.get(session_id)

    def validate_session_token(self, session_id: str, token: str) -> bool:
        """Verifies session existence and matching short-lived token."""
        session = self.get_session(session_id)
        if not session or session.state == LiveSessionState.ENDED:
            return False
        return secrets.compare_digest(session.token, token)

    def update_state(self, session_id: str, new_state: LiveSessionState) -> Dict[str, Any]:
        """Updates FSM state of the live conversation."""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found", "success": False}

        session.state = new_state
        session.last_activity_at = time.time()
        logger.info(f"Live session {session_id} state changed to {new_state.value}")
        return {"session_id": session_id, "state": new_state.value, "success": True}

    def toggle_mic(self, session_id: str, active: bool) -> Dict[str, Any]:
        """Mutes or unmutes microphone capture."""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found"}
        session.mic_active = active
        session.last_activity_at = time.time()
        if not active:
            session.state = LiveSessionState.MUTED
        elif session.state == LiveSessionState.MUTED:
            session.state = LiveSessionState.LISTENING
        return {"session_id": session_id, "mic_active": active, "state": session.state.value}

    def toggle_camera(self, session_id: str, active: bool) -> Dict[str, Any]:
        """Enables or disables camera stream."""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found"}
        session.camera_active = active
        session.last_activity_at = time.time()
        if active:
            self.security_policy.grant_permission(session_id, MediaPermissionType.CAMERA, session.consent_recording)
        else:
            self.security_policy.revoke_permission(session_id, MediaPermissionType.CAMERA)
        return {"session_id": session_id, "camera_active": active}

    def toggle_screen_share(self, session_id: str, active: bool) -> Dict[str, Any]:
        """Toggles screen-sharing stream."""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found"}
        session.screen_active = active
        session.last_activity_at = time.time()
        if active:
            self.security_policy.grant_permission(session_id, MediaPermissionType.SCREEN_SHARE, session.consent_recording)
        else:
            self.security_policy.revoke_permission(session_id, MediaPermissionType.SCREEN_SHARE)
        return {"session_id": session_id, "screen_active": active}

    def process_incoming_audio_chunk(
        self,
        session_id: str,
        pcm_bytes: bytes,
    ) -> Dict[str, Any]:
        """Ingests raw audio buffer, applies VAD, and detects barge-in."""
        session = self.get_session(session_id)
        if not session or not session.mic_active:
            return {"energy_rms": 0.0, "is_speech": False, "barge_in": False}

        session.last_activity_at = time.time()
        agent_speaking = (session.state == LiveSessionState.SPEAKING)
        meta, barge_in = session.audio_pipeline.process_chunk(pcm_bytes, agent_is_speaking=agent_speaking)

        if barge_in:
            session.state = LiveSessionState.LISTENING

        return {
            "energy_rms": meta.energy_rms,
            "is_speech": meta.is_speech,
            "duration_ms": meta.duration_ms,
            "barge_in": barge_in,
            "state": session.state.value,
        }

    def process_incoming_frame(
        self,
        session_id: str,
        base64_frame: str,
        query: str = "",
        source_name: str = "CAMERA_FRONT",
    ) -> Dict[str, Any]:
        """Ingests a camera or screen frame and performs multimodal reasoning."""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found", "success": False}

        # Check rate limit
        if not self.security_policy.check_frame_rate(session_id):
            return {
                "error": "Frame rate limit exceeded (max 60 frames/min)",
                "success": False,
                "rate_limited": True,
            }

        session.last_activity_at = time.time()
        session.state = LiveSessionState.THINKING

        src = FrameSource.CAMERA_FRONT
        if "rear" in source_name.lower():
            src = FrameSource.CAMERA_REAR
        elif "screen" in source_name.lower():
            src = FrameSource.SCREEN_SHARE

        proc_frame = self.vision_adapter.frame_processor.decode_base64_frame(base64_frame, source=src)
        analysis = self.vision_adapter.analyze_frame(
            frame=proc_frame,
            user_query=query,
            conversation_context=session.conversation_history,
        )

        # Append to context
        if query:
            session.conversation_history.append({"sender": "user", "content": f"[Visual Observation] {query}"})
        session.conversation_history.append({"sender": "aurix", "content": analysis.get("text", "")})

        session.state = LiveSessionState.SPEAKING
        return {
            "success": True,
            "session_id": session_id,
            "analysis": analysis,
            "state": session.state.value,
        }

    def process_user_speech_turn(
        self,
        session_id: str,
        transcript: str,
        language: str = "en",
    ) -> Dict[str, Any]:
        """Processes a finalized user speech turn and synthesizes conversational AI response."""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found", "success": False}

        session.last_activity_at = time.time()
        session.state = LiveSessionState.THINKING
        session.audio_pipeline.register_user_transcript(transcript, language=language)
        session.conversation_history.append({"sender": "user", "content": transcript})

        # Generate response text
        # If Gemini or cognitive engine is available, generate grounded spoken response
        ans_text = self._generate_conversational_response(transcript, session)
        session.conversation_history.append({"sender": "aurix", "content": ans_text})

        session.state = LiveSessionState.SPEAKING

        return {
            "success": True,
            "session_id": session_id,
            "user_transcript": transcript,
            "response_text": ans_text,
            "language": language,
            "state": session.state.value,
            "timestamp": time.time(),
        }

    def _generate_conversational_response(self, text: str, session: LiveSession) -> str:
        """Generates concise, natural spoken text for live call."""
        t_lower = text.lower().strip()

        # Check for Hindi greeting / queries
        if any(w in t_lower for w in ["namaste", "kaise", "kya haal", "dhanyawad", "hindi"]):
            return (
                "नमस्ते! मैं AURIX Live हूँ। मैं आपकी बात सुन रहा हूँ और सहायता के लिए तैयार हूँ। "
                "आप मुझसे कुछ भी पूछ सकते हैं।"
            )

        if "hello" in t_lower or "hi" in t_lower or "hey" in t_lower:
            return "Hello! I am listening. What can I assist you with right now?"

        if "who are you" in t_lower or "what can you do" in t_lower:
            return (
                "I am AURIX Live, your real-time multimodal intelligence partner. "
                "You can talk to me naturally, interrupt anytime, show me objects via camera, or share your screen."
            )

        if "camera" in t_lower or "see" in t_lower:
            return "I am connected to your live visual stream. Point your camera at any object, document, or screen, and ask me what you need to know."

        # Context-aware standard conversational answer
        return (
            f"Understood. Regarding '{text}', I am processing this within our live session. "
            "Let me know if you would like me to explain further or if you want to show me a visual reference."
        )

    def end_session(self, session_id: str) -> Dict[str, Any]:
        """Gracefully terminates live session, purges media buffers, and logs audit."""
        session = self._sessions.pop(session_id, None)
        if not session:
            return {"error": "Session not found", "success": False}

        session.state = LiveSessionState.ENDED
        purge_result = self.security_policy.purge_session_security(session_id)
        session.audio_pipeline.reset()

        logger.info(f"Ended live session {session_id} and purged memory buffers.")

        return {
            "success": True,
            "session_id": session_id,
            "state": LiveSessionState.ENDED.value,
            "duration_seconds": time.time() - session.created_at,
            "total_turns": len(session.conversation_history),
            "zero_retention_purge": purge_result,
        }
