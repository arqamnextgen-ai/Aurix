"""AURIX Live Real-Time Voice, Video & Multimodal Intelligence.

Provides real-time conversational intelligence with streaming audio,
barge-in interruption detection, live camera/screen vision understanding,
zero-retention security guarantees, and multi-language support.
"""

from aurix.live.audio_pipeline import AudioChunkMetadata, RealTimeAudioPipeline, SpeechSegment
from aurix.live.security_policy import (
    LiveSessionSecurityPolicy,
    LiveSessionState,
    MediaPermissionGrant,
    MediaPermissionType,
)
from aurix.live.session_manager import AurixLiveSessionManager, LiveSession
from aurix.live.vision_adapter import FrameSource, LiveVisionAdapter, ProcessedFrame, VideoFrameProcessor

__all__ = [
    "AurixLiveSessionManager",
    "LiveSession",
    "LiveSessionState",
    "LiveSessionSecurityPolicy",
    "MediaPermissionType",
    "MediaPermissionGrant",
    "RealTimeAudioPipeline",
    "SpeechSegment",
    "AudioChunkMetadata",
    "LiveVisionAdapter",
    "VideoFrameProcessor",
    "FrameSource",
    "ProcessedFrame",
]
