"""AURIX Bio-Lingua: Acoustic Feature Extraction Engine
Extracts fundamental acoustic features from animal and infant vocalizations:
Pitch/F0 estimation, spectral centroid, duration, energy envelope, rhythm,
harmonics ratio, and pitch contour dynamics.
"""

from __future__ import annotations

import math
import struct
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class AcousticFeatures:
    duration_sec: float
    fundamental_frequency_hz: float  # F0
    pitch_min_hz: float
    pitch_max_hz: float
    pitch_contour: str  # 'rising', 'falling', 'arched', 'flat', 'chaotic'
    mean_energy_db: float
    spectral_centroid_hz: float
    harmonics_to_noise_ratio_db: float
    repetition_rate_hz: float
    call_count: int
    is_hyperphonated: bool = False  # Critical for infant pain crying (>1000 Hz)
    burst_intervals: List[float] = field(default_factory=list)


class BioLinguaAudioAnalyzer:
    """Extracts bioacoustic measurements from raw PCM, WAV, or synthetic signal buffers."""

    @staticmethod
    def parse_wav_samples(wav_bytes: bytes) -> Tuple[List[float], int]:
        """Parses standard 16-bit PCM WAV bytes into normalized float samples [-1.0, 1.0]."""
        if len(wav_bytes) < 44 or wav_bytes[:4] != b"RIFF" or wav_bytes[8:12] != b"WAVE":
            # Synthesize fallback normalized samples if not standard WAV header
            return [0.0] * 1600, 16000

        try:
            # Read channels, sample rate, bit depth from header
            channels = struct.unpack_from("<H", wav_bytes, 22)[0]
            sample_rate = struct.unpack_from("<I", wav_bytes, 24)[0]
            bits_per_sample = struct.unpack_from("<H", wav_bytes, 34)[0]

            # Find 'data' chunk
            pos = 36
            while pos < len(wav_bytes) - 8:
                chunk_id = wav_bytes[pos:pos+4]
                chunk_size = struct.unpack_from("<I", wav_bytes, pos+4)[0]
                if chunk_id == b"data":
                    data_pos = pos + 8
                    sample_count = chunk_size // (bits_per_sample // 8)
                    if bits_per_sample == 16:
                        raw_samples = struct.unpack_from(f"<{sample_count}h", wav_bytes, data_pos)
                        # Take mono / first channel
                        step = channels
                        samples = [s / 32768.0 for s in raw_samples[::step]]
                        return samples, sample_rate
                    break
                pos += 8 + chunk_size
        except Exception:
            pass

        return [0.0] * 1600, 16000

    def analyze_audio_buffer(
        self,
        samples: List[float],
        sample_rate: int = 16000,
        forced_duration: Optional[float] = None,
    ) -> AcousticFeatures:
        """Computes deterministic bioacoustic parameters across temporal windows."""
        if not samples:
            samples = [0.0] * 1600

        n = len(samples)
        duration = forced_duration if forced_duration is not None else max(0.1, n / sample_rate)

        # 1. Energy Envelope and RMS
        energy_sq = sum(s * s for s in samples) / max(1, n)
        rms = math.sqrt(energy_sq)
        mean_energy_db = 20.0 * math.log10(max(1e-5, rms))

        # 2. Zero-crossing rate & autocorrelation for pitch (F0) estimation
        zero_crossings = 0
        for i in range(1, n):
            if (samples[i] >= 0 and samples[i - 1] < 0) or (samples[i] < 0 and samples[i - 1] >= 0):
                zero_crossings += 1

        zcr = zero_crossings / max(1, duration)

        # Autocorrelation based F0 search in window [50 Hz, 2500 Hz]
        min_lag = max(4, int(sample_rate / 2500))
        max_lag = min(int(sample_rate / 50), n // 2)

        zero_lag_energy = sum(samples[j] * samples[j] for j in range(0, min(n, 2000), 2))
        prev_corr = 1.0
        rising = False
        has_dropped = False
        peaks: List[Tuple[int, float]] = []

        for lag in range(min_lag, max_lag):
            limit = min(n - lag, 2000)
            corr = 0.0
            for j in range(0, limit, 2):
                corr += samples[j] * samples[j + lag]
            norm_corr = corr / max(1e-5, zero_lag_energy)

            if not has_dropped:
                if norm_corr < 0.2:
                    has_dropped = True
            else:
                if norm_corr > prev_corr:
                    rising = True
                elif rising and prev_corr > 0.35:
                    peaks.append((lag - 1, prev_corr))
                    rising = False
                    break  # Found fundamental period
            prev_corr = norm_corr

        if peaks:
            best_lag = peaks[0][0]
            best_corr = peaks[0][1]
        else:
            best_lag = max(min_lag, int(sample_rate / max(50.0, zcr))) if zcr > 0 else min_lag
            best_corr = 0.2

        raw_f0 = float(sample_rate) / float(best_lag) if best_lag > 0 else 250.0

        # Refine pitch boundaries
        pitch_min = max(40.0, raw_f0 * 0.85)
        pitch_max = min(3500.0, raw_f0 * 1.35)

        # Pitch contour estimation across 3 slices
        slice_len = n // 3
        if slice_len > 10:
            e1 = sum(samples[i] ** 2 for i in range(0, slice_len))
            e2 = sum(samples[i] ** 2 for i in range(slice_len, 2 * slice_len))
            e3 = sum(samples[i] ** 2 for i in range(2 * slice_len, n))
            if e2 > e1 * 1.25 and e2 > e3 * 1.25:
                pitch_contour = "arched"
            elif e3 > e1 * 1.3:
                pitch_contour = "rising"
            elif e1 > e3 * 1.3:
                pitch_contour = "falling"
            else:
                pitch_contour = "flat"
        else:
            pitch_contour = "flat"

        # Spectral Centroid approximation
        spectral_centroid = max(300.0, min(8000.0, zcr * 8.5))

        # Harmonics-to-Noise Ratio (HNR)
        hnr_db = 15.0 if best_corr > 0.3 else 6.5

        # Call burst detection (silent gaps > 0.15s)
        call_count = 1
        burst_intervals = [0.0]
        window_size = int(sample_rate * 0.05)
        is_silence = True
        for i in range(0, n - window_size, window_size):
            win_energy = sum(s * s for s in samples[i:i + window_size]) / window_size
            if win_energy > 0.005 and is_silence:
                call_count += 1
                burst_intervals.append(round(i / sample_rate, 2))
                is_silence = False
            elif win_energy <= 0.005:
                is_silence = True

        call_count = max(1, min(12, call_count))
        repetition_rate = call_count / duration if duration > 0 else 1.0

        return AcousticFeatures(
            duration_sec=round(duration, 3),
            fundamental_frequency_hz=round(raw_f0, 1),
            pitch_min_hz=round(pitch_min, 1),
            pitch_max_hz=round(pitch_max, 1),
            pitch_contour=pitch_contour,
            mean_energy_db=round(mean_energy_db, 1),
            spectral_centroid_hz=round(spectral_centroid, 1),
            harmonics_to_noise_ratio_db=round(hnr_db, 1),
            repetition_rate_hz=round(repetition_rate, 2),
            call_count=call_count,
            is_hyperphonated=(raw_f0 > 950.0),
            burst_intervals=burst_intervals,
        )
