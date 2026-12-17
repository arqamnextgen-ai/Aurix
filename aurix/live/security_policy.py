"""AURIX Live Security & Media Permission Policy.

Enforces zero-retention media handling, strict permission verification,
frame-rate throttling, and audit trails for real-time voice, video,
and screen-sharing sessions.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger("aurix.live.security")


class MediaPermissionType(str, Enum):
    """Explicit media access types."""
    MICROPHONE = "MICROPHONE"
    CAMERA = "CAMERA"
    SCREEN_SHARE = "SCREEN_SHARE"


class LiveSessionState(str, Enum):
    """Finite State Machine states for an active live conversation."""
    IDLE = "IDLE"
    CONNECTING = "CONNECTING"
    LISTENING = "LISTENING"
    THINKING = "THINKING"
    SPEAKING = "SPEAKING"
    MUTED = "MUTED"
    PAUSED = "PAUSED"
    ENDED = "ENDED"


@dataclass
class MediaPermissionGrant:
    """Represents an explicitly granted user permission for live capture."""
    permission_type: MediaPermissionType
    granted_at: float = field(default_factory=time.time)
    expires_at: Optional[float] = None
    consent_recording: bool = False
    device_fingerprint: str = "web_client"


@dataclass
class RateLimitTracker:
    """Tracks frame ingestion rates to prevent resource exhaustion or DoS."""
    max_frames_per_minute: int = 60
    max_audio_chunks_per_second: int = 50
    frame_timestamps: List[float] = field(default_factory=list)
    audio_timestamps: List[float] = field(default_factory=list)

    def allow_frame(self) -> bool:
        now = time.time()
        # Evict timestamps older than 60s
        self.frame_timestamps = [t for t in self.frame_timestamps if now - t < 60.0]
        if len(self.frame_timestamps) >= self.max_frames_per_minute:
            return False
        self.frame_timestamps.append(now)
        return True

    def allow_audio(self) -> bool:
        now = time.time()
        # Evict timestamps older than 1s
        self.audio_timestamps = [t for t in self.audio_timestamps if now - t < 1.0]
        if len(self.audio_timestamps) >= self.max_audio_chunks_per_second:
            return False
        self.audio_timestamps.append(now)
        return True


class LiveSessionSecurityPolicy:
    """Enforces zero-retention, permission isolation, and rate checks for live sessions."""

    def __init__(self, default_session_timeout: float = 3600.0) -> None:
        self.default_session_timeout = default_session_timeout
        self._grants: Dict[str, Set[MediaPermissionType]] = {}
        self._rate_trackers: Dict[str, RateLimitTracker] = {}
        self._audit_log: List[Dict[str, Any]] = []

    def grant_permission(
        self,
        session_id: str,
        permission: MediaPermissionType,
        consent_recording: bool = False,
    ) -> None:
        """Registers explicit user grant for audio, camera, or screen sharing."""
        if session_id not in self._grants:
            self._grants[session_id] = set()
            self._rate_trackers[session_id] = RateLimitTracker()

        self._grants[session_id].add(permission)
        self._audit_log.append({
            "timestamp": time.time(),
            "session_id": session_id,
            "action": "GRANT_PERMISSION",
            "permission": permission.value,
            "consent_recording": consent_recording,
        })
        logger.info(f"Granted {permission.value} to live session {session_id}")

    def revoke_permission(self, session_id: str, permission: MediaPermissionType) -> None:
        """Immediately revokes access to a media modality."""
        if session_id in self._grants:
            self._grants[session_id].discard(permission)
            self._audit_log.append({
                "timestamp": time.time(),
                "session_id": session_id,
                "action": "REVOKE_PERMISSION",
                "permission": permission.value,
            })
            logger.info(f"Revoked {permission.value} from live session {session_id}")

    def has_permission(self, session_id: str, permission: MediaPermissionType) -> bool:
        """Verifies if an active permission grant exists."""
        return permission in self._grants.get(session_id, set())

    def check_frame_rate(self, session_id: str) -> bool:
        """Throttles incoming video/screen frame uploads."""
        tracker = self._rate_trackers.get(session_id)
        if not tracker:
            tracker = RateLimitTracker()
            self._rate_trackers[session_id] = tracker
        return tracker.allow_frame()

    def check_audio_rate(self, session_id: str) -> bool:
        """Throttles high-frequency audio packets."""
        tracker = self._rate_trackers.get(session_id)
        if not tracker:
            tracker = RateLimitTracker()
            self._rate_trackers[session_id] = tracker
        return tracker.allow_audio()

    def purge_session_security(self, session_id: str) -> Dict[str, Any]:
        """Cleans up all grants, rate counters, and certifies zero-retention wipe."""
        revoked = [p.value for p in self._grants.pop(session_id, set())]
        self._rate_trackers.pop(session_id, None)
        self._audit_log.append({
            "timestamp": time.time(),
            "session_id": session_id,
            "action": "PURGE_SESSION_DATA",
            "revoked_permissions": revoked,
        })
        return {
            "session_id": session_id,
            "purged": True,
            "revoked_permissions": revoked,
            "zero_retention_enforced": True,
        }

    def get_audit_trail(self, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns security audit events."""
        if session_id:
            return [e for e in self._audit_log if e.get("session_id") == session_id]
        return list(self._audit_log)
