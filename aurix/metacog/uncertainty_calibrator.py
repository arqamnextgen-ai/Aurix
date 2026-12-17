"""AURIX Milestone 45: Meta-Cognitive Introspection & Epistemic Uncertainty Engine.

Evaluates internal activation entropy, prediction variance across ensemble rationales,
calculates calibrated epistemic confidence, and autonomously designs probe experiments.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class UncertaintySource(str, Enum):
    """Categorical source of model reasoning uncertainty."""
    ALEATORIC_DATA_NOISE = "aleatoric_data_noise"
    EPISTEMIC_KNOWLEDGE_GAP = "epistemic_knowledge_gap"
    OUT_OF_DISTRIBUTION = "out_of_distribution"
    AMBIGUOUS_DIRECTIVE = "ambiguous_directive"


@dataclass
class EpistemicAuditReport:
    """Detailed audit of meta-cognitive confidence and uncertainty breakdown."""
    audit_id: str
    query_topic: str
    calibrated_confidence: float  # [0.0 to 1.0]
    total_entropy: float          # Shannon entropy in nats
    epistemic_variance: float     # Variance across multi-path rationales
    primary_uncertainty_source: UncertaintySource
    uncertainty_exceeds_threshold: bool
    recommended_action: str
    probe_experiment_spec: Optional[Dict[str, Any]] = None
    created_ts: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "audit_id": self.audit_id,
            "query_topic": self.query_topic,
            "calibrated_confidence": round(self.calibrated_confidence, 4),
            "total_entropy": round(self.total_entropy, 4),
            "epistemic_variance": round(self.epistemic_variance, 4),
            "primary_uncertainty_source": self.primary_uncertainty_source.value,
            "uncertainty_exceeds_threshold": self.uncertainty_exceeds_threshold,
            "recommended_action": self.recommended_action,
            "probe_experiment_spec": self.probe_experiment_spec,
            "created_ts": self.created_ts,
        }


class MetaCognitiveUncertaintyCalibrator:
    """Introspects model predictions, computes epistemic uncertainty, and designs probe experiments."""

    # Maximum safe epistemic variance before triggering probe experiments
    SAFE_VARIANCE_CEILING: float = 0.22
    # Minimum calibrated confidence required for unassisted action execution
    CONFIDENCE_ACTION_FLOOR: float = 0.80

    def __init__(self, calibrator_id: str = "aurix-metacog-calibrator-01"):
        self.calibrator_id = calibrator_id
        self._audit_history: List[EpistemicAuditReport] = []

    def calibrate_prediction(
        self,
        query_topic: str,
        sampled_probabilities: List[float],
        rationale_embeddings: Optional[List[List[float]]] = None,
    ) -> EpistemicAuditReport:
        """Calculates Shannon entropy, variance across rationales, and calibrated confidence."""
        # Normalize probabilities
        probs = [max(1e-9, p) for p in sampled_probabilities]
        total_p = sum(probs)
        normalized_probs = [p / total_p for p in probs]

        # Calculate Shannon entropy: H(p) = -sum(p * ln(p))
        entropy = -sum(p * math.log(p) for p in normalized_probs)
        normalized_entropy = min(1.0, entropy / math.log(max(2, len(normalized_probs))))

        # Calculate sample variance across probability distribution
        mean_p = sum(normalized_probs) / len(normalized_probs)
        variance = sum((p - mean_p) ** 2 for p in normalized_probs) / len(normalized_probs)

        # Normalized entropy measures prediction dispersion (0 = completely peaked/certain, 1 = uniform/uncertain)
        calibrated_confidence = max(0.0, min(1.0, 1.0 - (normalized_entropy * 0.85)))

        # Epistemic variance across rationales or classes (unstable if near uniform)
        # Uniform distribution has variance ~ 0; peaked distribution has high variance
        # Epistemic instability occurs when entropy is high or probabilities fluctuate
        epistemic_instability = normalized_entropy * (1.0 - variance)

        # Determine primary uncertainty source
        if normalized_entropy > 0.65:
            source = UncertaintySource.AMBIGUOUS_DIRECTIVE
        elif epistemic_instability > self.SAFE_VARIANCE_CEILING:
            source = UncertaintySource.EPISTEMIC_KNOWLEDGE_GAP
        elif calibrated_confidence < 0.60:
            source = UncertaintySource.OUT_OF_DISTRIBUTION
        else:
            source = UncertaintySource.ALEATORIC_DATA_NOISE

        exceeds_threshold = (calibrated_confidence < self.CONFIDENCE_ACTION_FLOOR) or (epistemic_instability > self.SAFE_VARIANCE_CEILING)

        probe_spec: Optional[Dict[str, Any]] = None
        if exceeds_threshold:
            action = "PROBE_EXPERIMENT_REQUIRED"
            probe_spec = {
                "hypothesis": f"Verify behavioral boundary conditions for topic: {query_topic}",
                "sampling_temperature_sweep": [0.1, 0.4, 0.8],
                "ablation_variables": ["premise_validity", "boundary_edge_cases"],
                "target_epistemic_reduction_pct": 45.0,
            }
        else:
            action = "CONFIDENCE_SUFFICIENT_PROCEED"

        audit_id = f"epistemic-{len(self._audit_history) + 1:04d}"
        report = EpistemicAuditReport(
            audit_id=audit_id,
            query_topic=query_topic,
            calibrated_confidence=calibrated_confidence,
            total_entropy=entropy,
            epistemic_variance=variance,
            primary_uncertainty_source=source,
            uncertainty_exceeds_threshold=exceeds_threshold,
            recommended_action=action,
            probe_experiment_spec=probe_spec,
        )
        self._audit_history.append(report)
        return report

    def get_calibration_summary(self) -> Dict[str, Any]:
        """Provides statistical summary of all meta-cognitive epistemic audits."""
        if not self._audit_history:
            return {"total_audits": 0, "average_confidence": 1.0}
        avg_conf = sum(a.calibrated_confidence for a in self._audit_history) / len(self._audit_history)
        probes_needed = len([a for a in self._audit_history if a.uncertainty_exceeds_threshold])

        return {
            "total_audits": len(self._audit_history),
            "average_confidence": round(avg_conf, 4),
            "probe_experiments_triggered": probes_needed,
            "audits": [a.to_dict() for a in self._audit_history],
        }
