"""Statistical Anomaly Detection Engine for Aurix Proactive Vigilance.

Detects Z-score threshold breaches, sudden spikes, and trend shifts across
time-series metric streams using lightweight statistical methods (no ML deps).
"""

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class AnomalyType(str, Enum):
    """Classification of detected anomaly."""
    THRESHOLD_BREACH = "THRESHOLD_BREACH"
    SPIKE = "SPIKE"
    TREND_SHIFT = "TREND_SHIFT"
    FLATLINE = "FLATLINE"


@dataclass
class MetricSample:
    """A single time-series metric observation."""
    metric_name: str
    value: float
    source: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class DetectedAnomaly:
    """Record of a statistically detected anomaly."""
    anomaly_id: str
    anomaly_type: AnomalyType
    metric_name: str
    source: str
    current_value: float
    baseline_mean: float
    baseline_stddev: float
    z_score: float
    description: str
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "anomaly_id": self.anomaly_id,
            "anomaly_type": self.anomaly_type.value,
            "metric_name": self.metric_name,
            "source": self.source,
            "current_value": self.current_value,
            "baseline_mean": round(self.baseline_mean, 4),
            "baseline_stddev": round(self.baseline_stddev, 4),
            "z_score": round(self.z_score, 2),
            "description": self.description,
            "detected_at": self.detected_at,
        }


class AnomalyDetector:
    """Lightweight statistical anomaly detector over rolling metric windows."""

    def __init__(self, z_threshold: float = 2.5, window_size: int = 20):
        self.z_threshold = z_threshold
        self.window_size = window_size
        # metric_name:source -> list of recent values
        self._windows: Dict[str, List[float]] = {}
        self._detected: List[DetectedAnomaly] = []

    def ingest_sample(self, sample: MetricSample) -> Optional[DetectedAnomaly]:
        """Ingests a metric sample and checks for anomalies against the rolling window."""
        key = f"{sample.metric_name}:{sample.source}"
        window = self._windows.setdefault(key, [])
        window.append(sample.value)

        # Need minimum 5 observations to establish a baseline
        if len(window) < 5:
            return None

        # Use all but the latest value as the baseline
        baseline = window[:-1]
        if len(baseline) > self.window_size:
            baseline = baseline[-self.window_size:]

        mean = sum(baseline) / len(baseline)
        variance = sum((x - mean) ** 2 for x in baseline) / len(baseline)
        stddev = math.sqrt(variance) if variance > 0 else 0.0

        # Flatline detection: zero variance across window
        if stddev == 0.0 and len(baseline) >= 5:
            if sample.value != mean:
                anomaly = DetectedAnomaly(
                    anomaly_id=f"anom-{uuid.uuid4().hex[:8]}",
                    anomaly_type=AnomalyType.TREND_SHIFT,
                    metric_name=sample.metric_name,
                    source=sample.source,
                    current_value=sample.value,
                    baseline_mean=mean,
                    baseline_stddev=stddev,
                    z_score=float("inf"),
                    description=f"Anomaly: '{sample.metric_name}' deviated from constant baseline {mean} to {sample.value}.",
                )
                self._detected.append(anomaly)
                return anomaly
            return None

        if stddev == 0.0:
            return None

        z_score = abs(sample.value - mean) / stddev

        if z_score >= self.z_threshold:
            # Determine type: spike if positive deviation, breach otherwise
            if sample.value > mean:
                atype = AnomalyType.SPIKE
                desc = f"Spike detected: '{sample.metric_name}' spiked to {sample.value} (mean={mean:.2f}, z={z_score:.2f})."
            else:
                atype = AnomalyType.THRESHOLD_BREACH
                desc = f"Threshold breach: '{sample.metric_name}' dropped to {sample.value} (mean={mean:.2f}, z={z_score:.2f})."

            anomaly = DetectedAnomaly(
                anomaly_id=f"anom-{uuid.uuid4().hex[:8]}",
                anomaly_type=atype,
                metric_name=sample.metric_name,
                source=sample.source,
                current_value=sample.value,
                baseline_mean=mean,
                baseline_stddev=stddev,
                z_score=z_score,
                description=desc,
            )
            self._detected.append(anomaly)
            return anomaly

        # Trim window to max size
        if len(window) > self.window_size + 5:
            self._windows[key] = window[-(self.window_size + 5):]

        return None

    def get_anomalies(self) -> List[DetectedAnomaly]:
        """Returns all detected anomalies."""
        return list(self._detected)
