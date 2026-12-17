"""Unified multimodal sensory perception engine for AURIX AGI Core (Milestone 38).

Aggregates heterogeneous sensory streams (code AST, desktop GUI/DOM, physical
robotics telemetry, and environmental text) into a coherent, cross-modally aligned
world state representation with consistency validation.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Dict, List, Optional


class SensoryModality(str, Enum):
    """Categorized sensory modality."""
    CODE_AST = "CODE_AST"
    DESKTOP_DOM_IMAGE = "DESKTOP_DOM_IMAGE"
    PHYSICAL_TELEMETRY = "PHYSICAL_TELEMETRY"
    AUDIO_SPECTRAL = "AUDIO_SPECTRAL"
    TEXT_SEMANTIC = "TEXT_SEMANTIC"


@dataclass
class SensoryFrame:
    """Individual observation frame from an ingestion channel."""
    frame_id: str
    modality: SensoryModality
    payload: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    confidence: float = 0.95

    def to_dict(self) -> Dict[str, Any]:
        return {
            "frame_id": self.frame_id,
            "modality": self.modality.value,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "confidence": round(self.confidence, 3),
        }


@dataclass
class FusedWorldState:
    """Unified cross-modal latent world state."""
    state_id: str
    timestamp: str
    active_modalities: List[str]
    detected_entities: List[Dict[str, Any]]
    cross_modal_consistency_score: float  # In [0.0, 1.0]
    anomaly_flags: List[str]
    latent_state_hash: str
    context_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "state_id": self.state_id,
            "timestamp": self.timestamp,
            "active_modalities": self.active_modalities,
            "detected_entities": self.detected_entities,
            "cross_modal_consistency_score": round(self.cross_modal_consistency_score, 3),
            "anomaly_flags": self.anomaly_flags,
            "latent_state_hash": self.latent_state_hash,
            "context_metadata": self.context_metadata,
        }


class MultimodalSensoryPerceiver:
    """Perceives and aligns multi-stream inputs into a coherent world model state."""

    def __init__(self, consistency_threshold: float = 0.70) -> None:
        self.consistency_threshold = consistency_threshold
        self._frame_buffer: List[SensoryFrame] = []

    def ingest_frame(
        self,
        frame_id: str,
        modality: SensoryModality,
        payload: Dict[str, Any],
        confidence: float = 0.95,
    ) -> SensoryFrame:
        """Buffers a single raw sensory frame."""
        frame = SensoryFrame(
            frame_id=frame_id,
            modality=modality,
            payload=payload,
            confidence=confidence,
        )
        self._frame_buffer.append(frame)
        return frame

    def fuse_perceptions(self, clear_buffer: bool = True) -> FusedWorldState:
        """Aligns buffered frames across modalities and computes cross-modal consistency."""
        if not self._frame_buffer:
            ts = datetime.now(timezone.utc).isoformat()
            return FusedWorldState(
                state_id="ws-empty",
                timestamp=ts,
                active_modalities=[],
                detected_entities=[],
                cross_modal_consistency_score=1.0,
                anomaly_flags=[],
                latent_state_hash=hashlib.sha256(b"empty").hexdigest()[:16],
            )

        modalities_present = sorted(list({f.modality.value for f in self._frame_buffer}))
        detected_entities: List[Dict[str, Any]] = []
        anomalies: List[str] = []

        code_frames = [f for f in self._frame_buffer if f.modality == SensoryModality.CODE_AST]
        gui_frames = [f for f in self._frame_buffer if f.modality == SensoryModality.DESKTOP_DOM_IMAGE]
        phys_frames = [f for f in self._frame_buffer if f.modality == SensoryModality.PHYSICAL_TELEMETRY]

        # Extract code entities
        for cf in code_frames:
            funcs = cf.payload.get("functions", [])
            for fn in funcs:
                detected_entities.append({
                    "entity_type": "CODE_SYMBOL",
                    "name": fn,
                    "source_modality": SensoryModality.CODE_AST.value,
                })

        # Extract GUI entities
        for gf in gui_frames:
            elements = gf.payload.get("interactive_elements", [])
            for el in elements:
                detected_entities.append({
                    "entity_type": "UI_ELEMENT",
                    "name": el,
                    "source_modality": SensoryModality.DESKTOP_DOM_IMAGE.value,
                })

        # Extract Physical entities
        for pf in phys_frames:
            dev_id = pf.payload.get("device_id", "unknown-device")
            telemetry = pf.payload.get("telemetry", {})
            detected_entities.append({
                "entity_type": "PHYSICAL_ACTUATOR",
                "name": dev_id,
                "telemetry": telemetry,
                "source_modality": SensoryModality.PHYSICAL_TELEMETRY.value,
            })
            # Safety check: e.g. velocity breach
            if telemetry.get("linear_velocity", 0.0) > 2.5:
                anomalies.append(f"PHYSICAL_VELOCITY_BREACH: Device {dev_id} exceeded safe limit.")

        # Compute Cross-Modal Consistency Score
        # Checks if code changes correlate with expected GUI/physical states
        consistency = 0.95
        if code_frames and gui_frames:
            # If code modifies an endpoint/button that doesn't exist in GUI
            expected_button = code_frames[0].payload.get("expected_ui_trigger")
            actual_buttons = gui_frames[0].payload.get("interactive_elements", [])
            if expected_button and expected_button not in actual_buttons:
                consistency -= 0.25
                anomalies.append(f"CROSS_MODAL_MISMATCH: Expected UI trigger '{expected_button}' missing in GUI DOM.")

        if phys_frames and code_frames:
            # If code commands motion but physics shows E-STOP active
            if code_frames[0].payload.get("commands_motion") and phys_frames[0].payload.get("e_stop_active"):
                consistency -= 0.35
                anomalies.append("CROSS_MODAL_CONFLICT: Code commands kinetic motion while physical E-STOP is active.")

        consistency = max(0.0, min(1.0, consistency))

        # Hash representation
        state_repr = json.dumps({
            "modalities": modalities_present,
            "entities": len(detected_entities),
            "anomalies": anomalies,
        }, sort_keys=True)
        state_hash = hashlib.sha256(state_repr.encode("utf-8")).hexdigest()[:16]

        ts = datetime.now(timezone.utc).isoformat()
        world_state = FusedWorldState(
            state_id=f"ws-{state_hash}",
            timestamp=ts,
            active_modalities=modalities_present,
            detected_entities=detected_entities,
            cross_modal_consistency_score=consistency,
            anomaly_flags=anomalies,
            latent_state_hash=state_hash,
            context_metadata={"total_frames_fused": len(self._frame_buffer)},
        )

        if clear_buffer:
            self._frame_buffer.clear()

        return world_state
