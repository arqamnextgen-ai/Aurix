"""Bayesian uncertainty calibration and hypothesis induction engine for AURIX AGI Core.

Quantifies aleatoric and epistemic uncertainty, calculates Shannon information entropy,
applies Bayesian updates over hypothesis belief distributions, and gates decisions
under high ambiguity to prevent hallucinated convictions.
"""

from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Any, Dict, List, Optional


class UncertaintyType(str, Enum):
    """Classification of uncertainty source."""
    ALEATORIC = "ALEATORIC"        # Inherent stochastic noise in environment
    EPISTEMIC = "EPISTEMIC"        # Reducible lack of knowledge / insufficient samples
    ONTOLOGICAL = "ONTOLOGICAL"    # Novel concept outside hypothesis space


@dataclass
class HypothesisNode:
    """Individual candidate solution or belief hypothesis."""
    hypothesis_id: str
    statement: str
    prior_prob: float
    posterior_prob: float
    calibrated_confidence: float
    evidence_count: int = 0
    epistemic_discount: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hypothesis_id": self.hypothesis_id,
            "statement": self.statement,
            "prior_prob": round(self.prior_prob, 4),
            "posterior_prob": round(self.posterior_prob, 4),
            "calibrated_confidence": round(self.calibrated_confidence, 4),
            "evidence_count": self.evidence_count,
            "epistemic_discount": round(self.epistemic_discount, 4),
        }


@dataclass
class CalibratedBeliefState:
    """Global probability distribution and uncertainty profile across hypotheses."""
    hypotheses: List[HypothesisNode]
    dominant_hypothesis: HypothesisNode
    shannon_entropy_bits: float
    max_entropy_bits: float
    relative_entropy_ratio: float  # H / H_max in [0.0, 1.0]
    epistemic_uncertainty_score: float
    is_confidence_gated: bool
    decision_recommendation: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hypothesis_count": len(self.hypotheses),
            "dominant_hypothesis": self.dominant_hypothesis.to_dict(),
            "shannon_entropy_bits": round(self.shannon_entropy_bits, 3),
            "relative_entropy_ratio": round(self.relative_entropy_ratio, 3),
            "epistemic_uncertainty_score": round(self.epistemic_uncertainty_score, 3),
            "is_confidence_gated": self.is_confidence_gated,
            "decision_recommendation": self.decision_recommendation,
            "hypotheses": [h.to_dict() for h in self.hypotheses],
        }


class UncertaintyCalibrator:
    """Evaluates Bayesian evidence and calibrates decision confidence under uncertainty."""

    def __init__(self, confidence_threshold: float = 0.65, max_entropy_ratio_threshold: float = 0.85) -> None:
        self.confidence_threshold = confidence_threshold
        self.max_entropy_ratio_threshold = max_entropy_ratio_threshold

    def calculate_shannon_entropy(self, probabilities: List[float]) -> float:
        """Computes Shannon entropy H = -sum(p * log2(p))."""
        entropy = 0.0
        for p in probabilities:
            if p > 1e-12:
                entropy -= p * math.log2(p)
        return entropy

    def calibrate_hypotheses(
        self,
        statements: List[str],
        observed_evidence: List[Dict[str, Any]],
        prior_weights: Optional[List[float]] = None,
    ) -> CalibratedBeliefState:
        """Applies Bayesian updates, epistemic discounts, and entropy calibration."""
        k = len(statements)
        if k == 0:
            raise ValueError("Must provide at least one hypothesis statement.")

        # Initialize priors
        if prior_weights and len(prior_weights) == k:
            s = sum(prior_weights)
            priors = [w / s for w in prior_weights]
        else:
            priors = [1.0 / k] * k

        # Compute likelihood multipliers from evidence
        # Evidence format: {"hypothesis_idx": int, "weight": float, "is_supporting": bool}
        unnormalized_posteriors = list(priors)
        total_evidence_counts = [0] * k

        for ev in observed_evidence:
            idx = ev.get("hypothesis_idx", 0)
            weight = ev.get("weight", 1.0)
            is_supporting = ev.get("is_supporting", True)
            if 0 <= idx < k:
                total_evidence_counts[idx] += 1
                multiplier = 1.0 + (weight * 0.8) if is_supporting else max(0.05, 1.0 - (weight * 0.5))
                unnormalized_posteriors[idx] *= multiplier

        # Normalize posteriors
        post_sum = sum(unnormalized_posteriors)
        posteriors = [p / post_sum for p in unnormalized_posteriors] if post_sum > 0 else priors

        # Epistemic discount: lower sample counts shrink confidence toward uniform prior
        # epistemic uncertainty decreases as total evidence grows
        total_obs = sum(total_evidence_counts)
        epistemic_discount_factor = 1.0 / (1.0 + float(total_obs))

        calibrated_probs: List[float] = []
        nodes: List[HypothesisNode] = []

        for i, stmt in enumerate(statements):
            raw_post = posteriors[i]
            # Shrink toward uniform prior 1/k proportionally to epistemic uncertainty
            calibrated_p = (1.0 - epistemic_discount_factor) * raw_post + epistemic_discount_factor * (1.0 / k)
            calibrated_probs.append(calibrated_p)

            nodes.append(
                HypothesisNode(
                    hypothesis_id=f"hyp_{i+1}",
                    statement=stmt,
                    prior_prob=priors[i],
                    posterior_prob=raw_post,
                    calibrated_confidence=calibrated_p,
                    evidence_count=total_evidence_counts[i],
                    epistemic_discount=epistemic_discount_factor,
                )
            )

        # Re-normalize calibrated probabilities
        c_sum = sum(calibrated_probs)
        for i in range(k):
            nodes[i].calibrated_confidence = nodes[i].calibrated_confidence / c_sum if c_sum > 0 else (1.0 / k)

        final_probs = [n.calibrated_confidence for n in nodes]
        entropy_bits = self.calculate_shannon_entropy(final_probs)
        max_entropy_bits = math.log2(k) if k > 1 else 1.0
        rel_entropy = entropy_bits / max_entropy_bits if max_entropy_bits > 0 else 0.0

        dominant = max(nodes, key=lambda n: n.calibrated_confidence)
        
        # Gating condition: dominant confidence below threshold OR entropy excessively high
        is_gated = (dominant.calibrated_confidence < self.confidence_threshold) or (rel_entropy > self.max_entropy_ratio_threshold)

        if is_gated:
            rec = "UNCERTAINTY_GATE_ACTIVE: High entropy or epistemic ambiguity. Defer commitment; acquire additional observations."
        else:
            rec = f"DECISION_CONFIRMED: Converged on dominant hypothesis '{dominant.hypothesis_id}' with calibrated confidence {dominant.calibrated_confidence:.1%}."

        return CalibratedBeliefState(
            hypotheses=nodes,
            dominant_hypothesis=dominant,
            shannon_entropy_bits=entropy_bits,
            max_entropy_bits=max_entropy_bits,
            relative_entropy_ratio=rel_entropy,
            epistemic_uncertainty_score=epistemic_discount_factor,
            is_confidence_gated=is_gated,
            decision_recommendation=rec,
        )
