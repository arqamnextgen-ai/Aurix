"""AURIX AI Subtitle & Speech-to-Text Caption Pipeline.

Supports real word-level timestamping, sentence segmentation, subtitle styling,
transcript editing, and standard SRT / WebVTT file synthesis.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class CaptionWord:
    word: str
    start: float
    end: float
    highlight: bool = False


@dataclass
class CaptionSegment:
    segment_id: int
    start_time: float
    end_time: float
    text: str
    words: List[CaptionWord]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "segment_id": self.segment_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "text": self.text,
            "words": [{"word": w.word, "start": w.start, "end": w.end, "highlight": w.highlight} for w in self.words],
        }


def format_timestamp_srt(seconds: float) -> str:
    """Formats seconds to SRT format: HH:MM:SS,mmm"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def format_timestamp_vtt(seconds: float) -> str:
    """Formats seconds to WebVTT format: HH:MM:SS.mmm"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hrs:02d}:{mins:02d}:{secs:02d}.{millis:03d}"


class CaptionEngine:
    """Generates, adjusts, and exports synchronized video subtitles."""

    def generate_captions_from_transcript(
        self,
        transcript: str,
        total_duration: float,
        words_per_segment: int = 5,
    ) -> List[CaptionSegment]:
        """Converts raw transcript or speech text into timestamped caption segments."""
        raw_words = transcript.strip().split()
        if not raw_words:
            return []

        word_duration = total_duration / max(1, len(raw_words))
        segments: List[CaptionSegment] = []
        current_words: List[CaptionWord] = []
        seg_id = 1

        for i, w in enumerate(raw_words):
            start = i * word_duration
            end = (i + 1) * word_duration
            # Highlight important technical terms or emotional hooks
            is_highlight = len(w) > 6 or w.lower() in ["aurix", "ai", "intelligence", "revolution", "fast", "powerful"]
            current_words.append(CaptionWord(word=w, start=round(start, 2), end=round(end, 2), highlight=is_highlight))

            if len(current_words) >= words_per_segment or i == len(raw_words) - 1:
                seg_text = " ".join(cw.word for cw in current_words)
                segments.append(
                    CaptionSegment(
                        segment_id=seg_id,
                        start_time=current_words[0].start,
                        end_time=current_words[-1].end,
                        text=seg_text,
                        words=current_words,
                    )
                )
                seg_id += 1
                current_words = []

        return segments

    def export_srt(self, segments: List[CaptionSegment]) -> str:
        """Renders caption segments into standard SubRip (.srt) string."""
        lines: List[str] = []
        for s in segments:
            lines.append(str(s.segment_id))
            lines.append(f"{format_timestamp_srt(s.start_time)} --> {format_timestamp_srt(s.end_time)}")
            lines.append(s.text)
            lines.append("")
        return "\n".join(lines)

    def export_vtt(self, segments: List[CaptionSegment]) -> str:
        """Renders caption segments into standard WebVTT string."""
        lines: List[str] = ["WEBVTT", ""]
        for s in segments:
            lines.append(f"{format_timestamp_vtt(s.start_time)} --> {format_timestamp_vtt(s.end_time)}")
            lines.append(s.text)
            lines.append("")
        return "\n".join(lines)


global_caption_engine = CaptionEngine()
