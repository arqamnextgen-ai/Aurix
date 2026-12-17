"""AURIX Audio Processing & Ducking Pipeline.

Provides intelligent background music attenuation (audio ducking) during speech,
fade in/out calculations, loudness normalization, and voiceover alignment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


@dataclass
class AudioKeyframe:
    time_offset: float
    volume_multiplier: float


class AudioDuckingEngine:
    """Calculates dynamic volume automation curves to lower music during dialogue."""

    def __init__(self, ducking_db: float = -14.0, attack_time: float = 0.3, release_time: float = 0.5):
        self.ducking_ratio = math.pow(10.0, ducking_db / 20.0)  # e.g., -14dB ~ 0.20 volume
        self.attack_time = attack_time
        self.release_time = release_time

    def generate_music_ducking_envelope(
        self,
        speech_intervals: List[Tuple[float, float]],
        total_duration: float,
        normal_volume: float = 0.8,
    ) -> List[AudioKeyframe]:
        """Produces volume automation keyframes for background music track."""
        keyframes: List[AudioKeyframe] = []
        # Initial point
        keyframes.append(AudioKeyframe(time_offset=0.0, volume_multiplier=normal_volume))

        for speech_start, speech_end in speech_intervals:
            # Point right before duck starts
            pre_duck = max(0.0, speech_start - self.attack_time)
            keyframes.append(AudioKeyframe(time_offset=pre_duck, volume_multiplier=normal_volume))
            
            # Ducked volume during speech
            duck_vol = normal_volume * self.ducking_ratio
            keyframes.append(AudioKeyframe(time_offset=speech_start, volume_multiplier=duck_vol))
            keyframes.append(AudioKeyframe(time_offset=speech_end, volume_multiplier=duck_vol))

            # Release back to normal
            post_duck = min(total_duration, speech_end + self.release_time)
            keyframes.append(AudioKeyframe(time_offset=post_duck, volume_multiplier=normal_volume))

        keyframes.append(AudioKeyframe(time_offset=total_duration, volume_multiplier=normal_volume))
        keyframes.sort(key=lambda k: k.time_offset)
        return keyframes

    def calculate_fade_envelope(
        self,
        duration: float,
        fade_in: float = 1.0,
        fade_out: float = 1.5,
    ) -> List[Dict[str, float]]:
        """Calculates volume fade curves."""
        return [
            {"time": 0.0, "volume": 0.0},
            {"time": min(fade_in, duration), "volume": 1.0},
            {"time": max(0.0, duration - fade_out), "volume": 1.0},
            {"time": duration, "volume": 0.0},
        ]


global_ducking_engine = AudioDuckingEngine()
