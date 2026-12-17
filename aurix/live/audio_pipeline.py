"""AURIX Real-Time Audio Pipeline & Barge-In Processor.

Handles streaming speech chunk ingestion, Voice Activity Detection (VAD),
interruption / barge-in detection while the agent is speaking, and multi-language
speech synthesis coordination.
"""

from __future__ import annotations

import logging
import math
import struct
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("aurix.live.audio")


@dataclass
class AudioChunkMetadata:
    """Metadata describing a PCM / WebM / Opus audio chunk."""
    sample_rate: int = 16000
    channels: int = 1
    duration_ms: float = 20.0
    energy_rms: float = 0.0
    is_speech: bool = False
    timestamp: float = field(default_factory=time.time)


@dataclass
class SpeechSegment:
    """Accumulated user speech segment."""
    start_time: float
    end_time: float
    transcript: str
    language: str = "en"
    confidence: float = 0.95
    interrupted_previous_turn: bool = False


class RealTimeAudioPipeline:
    """Processes real-time audio streams, detects speech boundaries, and enables barge-in."""

    def __init__(
        self,
        sample_rate: int = 16000,
        vad_energy_threshold: float = 0.02,
        barge_in_consecutive_chunks: int = 2,
    ) -> None:
        self.sample_rate = sample_rate
        self.vad_energy_threshold = vad_energy_threshold
        self.barge_in_consecutive_chunks = barge_in_consecutive_chunks
        self._consecutive_speech_chunks: int = 0
        self._active_segments: List[SpeechSegment] = []

    def compute_rms(self, pcm_bytes: bytes) -> float:
        """Computes Root Mean Square (RMS) energy of 16-bit PCM audio samples."""
        if not pcm_bytes:
            return 0.0
        # If byte length is odd, drop trailing byte
        sample_count = len(pcm_bytes) // 2
        if sample_count == 0:
            return 0.0
        
        try:
            shorts = struct.unpack(f"<{sample_count}h", pcm_bytes[: sample_count * 2])
            sum_squares = sum(float(s) * float(s) for s in shorts)
            mean_square = sum_squares / sample_count
            # Normalize to 0.0 .. 1.0 (max int16 is 32767)
            normalized_rms = math.sqrt(mean_square) / 32768.0
            return normalized_rms
        except Exception as e:
            logger.debug(f"Error computing RMS: {e}")
            return 0.0

    def process_chunk(
        self,
        pcm_bytes: bytes,
        agent_is_speaking: bool = False,
    ) -> Tuple[AudioChunkMetadata, bool]:
        """Ingests an audio buffer and returns metadata and whether a barge-in was detected.
        
        Returns:
            (metadata, barge_in_triggered)
        """
        rms = self.compute_rms(pcm_bytes)
        is_speech = rms >= self.vad_energy_threshold
        now = time.time()
        duration_ms = (len(pcm_bytes) / 2.0 / self.sample_rate) * 1000.0 if self.sample_rate > 0 else 20.0

        barge_in = False
        if is_speech:
            self._consecutive_speech_chunks += 1
            if agent_is_speaking and self._consecutive_speech_chunks >= self.barge_in_consecutive_chunks:
                barge_in = True
                logger.info(f"Barge-in detected: user speech energy RMS={rms:.4f} while agent speaking.")
        else:
            self._consecutive_speech_chunks = 0

        meta = AudioChunkMetadata(
            sample_rate=self.sample_rate,
            channels=1,
            duration_ms=duration_ms,
            energy_rms=rms,
            is_speech=is_speech,
            timestamp=now,
        )
        return meta, barge_in

    def register_user_transcript(
        self,
        transcript: str,
        language: str = "en",
        barge_in: bool = False,
    ) -> SpeechSegment:
        """Registers a completed user speech turn."""
        now = time.time()
        segment = SpeechSegment(
            start_time=now - 1.0,
            end_time=now,
            transcript=transcript.strip(),
            language=language,
            confidence=0.98 if transcript else 0.5,
            interrupted_previous_turn=barge_in,
        )
        self._active_segments.append(segment)
        return segment

    def get_supported_languages(self) -> List[Dict[str, str]]:
        """Returns standard supported live speech languages."""
        return [
            {"code": "en", "name": "English", "voice_default": "en-US-Standard"},
            {"code": "hi", "name": "Hindi (हिंदी)", "voice_default": "hi-IN-Standard"},
            {"code": "es", "name": "Spanish (Español)", "voice_default": "es-ES-Standard"},
            {"code": "fr", "name": "French (Français)", "voice_default": "fr-FR-Standard"},
            {"code": "de", "name": "German (Deutsch)", "voice_default": "de-DE-Standard"},
            {"code": "ja", "name": "Japanese (日本語)", "voice_default": "ja-JP-Standard"},
        ]

    def reset(self) -> None:
        """Resets active speech tracking state."""
        self._consecutive_speech_chunks = 0
        self._active_segments.clear()
