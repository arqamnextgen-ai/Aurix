"""AURIX Multitrack Timeline Data Architecture.

Provides real, editable, non-destructive multitrack timeline representations for video,
audio, text, captions, and effects with clip splitting, trimming, and serialization.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class TrackType(str, Enum):
    VIDEO = "VIDEO"
    AUDIO = "AUDIO"
    TEXT = "TEXT"
    CAPTION = "CAPTION"
    EFFECT = "EFFECT"


class TransitionType(str, Enum):
    NONE = "none"
    CROSSFADE = "crossfade"
    DISSOLVE = "dissolve"
    FADE_TO_BLACK = "fade_black"
    WIPE_LEFT = "wipe_left"
    WIPE_RIGHT = "wipe_right"
    ZOOM_IN = "zoom_in"


@dataclass
class TimelineClip:
    """A single editable media asset or overlay positioned on a track."""
    clip_id: str
    track_id: str
    track_type: str
    start_time: float  # In seconds from beginning of timeline
    duration: float    # In seconds
    source_path: str = ""
    source_offset: float = 0.0  # Where within the source file this clip starts
    name: str = "Clip"
    volume: float = 1.0        # 0.0 to 2.0
    speed: float = 1.0         # 0.25x to 4.0x
    opacity: float = 1.0       # 0.0 to 1.0
    position_x: float = 0.5    # Normalized 0.0 to 1.0 (center = 0.5)
    position_y: float = 0.5    # Normalized 0.0 to 1.0 (center = 0.5)
    scale: float = 1.0         # 1.0 = 100%
    text_content: Optional[str] = None
    text_style: Dict[str, Any] = field(default_factory=lambda: {
        "font_size": 36,
        "font_color": "#ffffff",
        "font_family": "Inter, sans-serif",
        "background_color": "rgba(0,0,0,0.6)",
        "animation": "fade_in",
    })
    transition_in: str = "none"
    transition_out: str = "none"
    filters: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TimelineClip:
        return cls(**data)


@dataclass
class TimelineTrack:
    """A track lane containing sequential or layered clips."""
    track_id: str
    name: str
    track_type: str
    is_muted: bool = False
    is_locked: bool = False
    is_solo: bool = False
    clips: List[TimelineClip] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "track_id": self.track_id,
            "name": self.name,
            "track_type": self.track_type,
            "is_muted": self.is_muted,
            "is_locked": self.is_locked,
            "is_solo": self.is_solo,
            "clips": [c.to_dict() for c in self.clips],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TimelineTrack:
        clips = [TimelineClip.from_dict(c) for c in data.get("clips", [])]
        return cls(
            track_id=data["track_id"],
            name=data["name"],
            track_type=data["track_type"],
            is_muted=data.get("is_muted", False),
            is_locked=data.get("is_locked", False),
            is_solo=data.get("is_solo", False),
            clips=clips,
        )


class VideoProject:
    """Complete video editing project state with multitrack timeline."""

    def __init__(
        self,
        project_id: Optional[str] = None,
        title: str = "Untitled Project",
        aspect_ratio: str = "16:9",
        resolution: str = "1920x1080",
        fps: int = 30,
    ) -> None:
        self.project_id = project_id or f"proj_{uuid.uuid4().hex[:10]}"
        self.title = title
        self.aspect_ratio = aspect_ratio
        self.resolution = resolution
        self.fps = fps
        self.created_at = time.time()
        self.updated_at = time.time()
        self.tracks: List[TimelineTrack] = []
        self._init_default_tracks()

    def _init_default_tracks(self) -> None:
        """Sets up industry-standard default video, audio, text, and caption tracks."""
        self.tracks = [
            TimelineTrack(track_id="track_v1", name="Video 1 (Primary)", track_type=TrackType.VIDEO.value),
            TimelineTrack(track_id="track_v2", name="Video 2 (Overlays / B-Roll)", track_type=TrackType.VIDEO.value),
            TimelineTrack(track_id="track_a1", name="Audio 1 (Voice / Dialogue)", track_type=TrackType.AUDIO.value),
            TimelineTrack(track_id="track_a2", name="Audio 2 (Background Music)", track_type=TrackType.AUDIO.value),
            TimelineTrack(track_id="track_a3", name="Audio 3 (Sound FX)", track_type=TrackType.AUDIO.value),
            TimelineTrack(track_id="track_t1", name="Text 1 (Titles / Graphics)", track_type=TrackType.TEXT.value),
            TimelineTrack(track_id="track_c1", name="Captions (AI Subtitles)", track_type=TrackType.CAPTION.value),
        ]

    def get_track(self, track_id: str) -> Optional[TimelineTrack]:
        for t in self.tracks:
            if t.track_id == track_id:
                return t
        return None

    def add_clip(self, track_id: str, clip: TimelineClip) -> bool:
        track = self.get_track(track_id)
        if not track:
            return False
        track.clips.append(clip)
        # Sort clips chronologically
        track.clips.sort(key=lambda c: c.start_time)
        self.updated_at = time.time()
        return True

    def remove_clip(self, clip_id: str) -> bool:
        for t in self.tracks:
            initial_len = len(t.clips)
            t.clips = [c for c in t.clips if c.clip_id != clip_id]
            if len(t.clips) < initial_len:
                self.updated_at = time.time()
                return True
        return False

    def split_clip(self, clip_id: str, split_time: float) -> Tuple[Optional[TimelineClip], Optional[TimelineClip]]:
        """Splits a clip at split_time into two non-destructive halves."""
        for t in self.tracks:
            for i, c in enumerate(t.clips):
                if c.clip_id == clip_id:
                    if split_time <= c.start_time or split_time >= (c.start_time + c.duration):
                        return None, None
                    left_dur = split_time - c.start_time
                    right_dur = c.duration - left_dur
                    
                    # Left clip keeps original ID
                    c.duration = left_dur

                    # Right clip gets new ID and updated start offset
                    right_clip = TimelineClip(
                        clip_id=f"{c.clip_id}_split_{int(split_time)}",
                        track_id=t.track_id,
                        track_type=t.track_type,
                        start_time=split_time,
                        duration=right_dur,
                        source_path=c.source_path,
                        source_offset=c.source_offset + (left_dur * c.speed),
                        name=f"{c.name} (Part 2)",
                        volume=c.volume,
                        speed=c.speed,
                        opacity=c.opacity,
                        text_content=c.text_content,
                    )
                    t.clips.insert(i + 1, right_clip)
                    self.updated_at = time.time()
                    return c, right_clip
        return None, None

    def trim_clip(self, clip_id: str, new_start: float, new_duration: float) -> bool:
        """Trims a clip's timeline in/out boundaries."""
        for t in self.tracks:
            for c in t.clips:
                if c.clip_id == clip_id:
                    c.start_time = max(0.0, new_start)
                    c.duration = max(0.1, new_duration)
                    t.clips.sort(key=lambda x: x.start_time)
                    self.updated_at = time.time()
                    return True
        return False

    def get_total_duration(self) -> float:
        """Calculates total project runtime based on latest clip end time."""
        max_time = 0.0
        for t in self.tracks:
            for c in t.clips:
                end_time = c.start_time + c.duration
                if end_time > max_time:
                    max_time = end_time
        return max_time

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "title": self.title,
            "aspect_ratio": self.aspect_ratio,
            "resolution": self.resolution,
            "fps": self.fps,
            "total_duration": self.get_total_duration(),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "tracks": [t.to_dict() for t in self.tracks],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> VideoProject:
        proj = cls(
            project_id=data.get("project_id"),
            title=data.get("title", "Untitled Project"),
            aspect_ratio=data.get("aspect_ratio", "16:9"),
            resolution=data.get("resolution", "1920x1080"),
            fps=data.get("fps", 30),
        )
        proj.created_at = data.get("created_at", time.time())
        proj.updated_at = data.get("updated_at", time.time())
        if "tracks" in data:
            proj.tracks = [TimelineTrack.from_dict(t) for t in data["tracks"]]
        return proj
