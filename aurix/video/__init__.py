"""AURIX AI Video Studio Suite."""

from aurix.video.timeline import VideoProject, TimelineTrack, TimelineClip, TrackType, TransitionType
from aurix.video.captions import CaptionEngine, CaptionSegment, CaptionWord, global_caption_engine
from aurix.video.audio_processor import AudioDuckingEngine, AudioKeyframe, global_ducking_engine
from aurix.video.prompt_editor import PromptVideoEditor, global_prompt_video_editor
from aurix.video.engine import VideoRenderEngine, global_video_engine

__all__ = [
    "VideoProject",
    "TimelineTrack",
    "TimelineClip",
    "TrackType",
    "TransitionType",
    "CaptionEngine",
    "CaptionSegment",
    "CaptionWord",
    "global_caption_engine",
    "AudioDuckingEngine",
    "AudioKeyframe",
    "global_ducking_engine",
    "PromptVideoEditor",
    "global_prompt_video_editor",
    "VideoRenderEngine",
    "global_video_engine",
]
