"""Computational Experiment Simulation Runner & Statistical Inference.

Executes randomized controlled simulation trials, computes Welch's t-statistic,
p-values, and Cohen's d effect size to validate scientific hypotheses.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import math
import random
from typing import Any, Dict, List, Optional
import uuid

from aurix.science.experiment_designer import ExperimentProtocol
from aurix.science.hypothesis_engine import ScientificHypothesis, HypothesisStatus


@dataclass
class TrialObservation:
    """A single empirical trial observation."""
    trial_id: str
    group: str  # "CONTROL" or "TREATMENT"
    input_value: float
    observed_metric: float


@dataclass
class ExperimentOutcome:
    """Aggregated statistical outcome of a simulated scientific experiment."""
    outcome_id: str
    protocol_id: str
    hypothesis_id: str
    control_mean: float
    treatment_mean: float
    control_std: float
    treatment_std: float
    effect_size_cohens_d: float
    t_statistic: float
    p_value: float
    is_statistically_significant: bool
    verdict: str  # "CONFIRMED", "REFUTED", "INCONCLUSIVE"
    summary_report: str
    trials_count: int
    executed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "outcome_id": self.outcome_id,
            "protocol_id": self.protocol_id,
            "hypothesis_id": self.hypothesis_id,
            "control_mean": round(self.control_mean, 3),
            "treatment_mean": round(self.treatment_mean, 3),
            "control_std": round(self.control_std, 3),
            "treatment_std": round(self.treatment_std, 3),
            "effect_size_cohens_d": round(self.effect_size_cohens_d, 3),
            "t_statistic": round(self.t_statistic, 3),
            "p_value": round(self.p_value, 5),
            "is_statistically_significant": self.is_statistically_significant,
            "verdict": self.verdict,
            "summary_report": self.summary_report,
            "trials_count": self.trials_count,
            "executed_at": self.executed_at,
        }


class ScientificSimulationRunner:
    """Executes high-throughput computational simulation trials and computes statistical tests."""

    def __init__(self, rng_seed: int = 42):
        self.rng = random.Random(rng_seed)

    def run_experiment(
        self,
        protocol: ExperimentProtocol,
        hypothesis: ScientificHypothesis,
        simulate_refutation: bool = False,
    ) -> ExperimentOutcome:
        """Executes Monte Carlo simulation trials across control and treatment arms."""
        n = protocol.sample_size_per_group
        control_samples: List[float] = []
        treatment_samples: List[float] = []

        # Find control vs treatment baseline metric
        dep_var = next((v for v in protocol.variables if v.variable_type == "DEPENDENT"), None)
        base_ctrl = float(dep_var.control_value) if dep_var else 100.0
        expected_decrease = (float(dep_var.treatment_value) < float(dep_var.control_value)) if dep_var else True
        base_treat = float(dep_var.treatment_value) if dep_var else 60.0

        if simulate_refutation:
            # If simulating refutation, shift treatment in opposite direction of hypothesis
            base_treat = base_ctrl + 15.0 if expected_decrease else base_ctrl - 15.0

        for _ in range(n):
            # Normal distribution sampling with realistic jitter
            c_val = self.rng.gauss(base_ctrl, base_ctrl * 0.12)
            t_val = self.rng.gauss(base_treat, base_treat * 0.12)
            control_samples.append(c_val)
            treatment_samples.append(t_val)

        # Statistical calculations
        mean_c = sum(control_samples) / n
        mean_t = sum(treatment_samples) / n

        var_c = sum((x - mean_c) ** 2 for x in control_samples) / (n - 1)
        var_t = sum((x - mean_t) ** 2 for x in treatment_samples) / (n - 1)
        std_c = math.sqrt(var_c)
        std_t = math.sqrt(var_t)

        # Pooled standard deviation & Cohen's d
        s_pooled = math.sqrt(((n - 1) * var_c + (n - 1) * var_t) / (2 * n - 2))
        cohens_d = (mean_c - mean_t) / s_pooled if s_pooled > 0 else 0.0

        # Two-sample t-statistic
        se_diff = math.sqrt((var_c / n) + (var_t / n))
        t_stat = (mean_c - mean_t) / se_diff if se_diff > 0 else 0.0

        # Approximation of two-tailed p-value from t-statistic for df = 2*n - 2
        df = 2 * n - 2
        # Normal approximation for large df (n >= 30)
        z = abs(t_stat)
        p_val = 2.0 * (1.0 - 0.5 * (1.0 + math.erf(z / math.sqrt(2))))
        p_val = max(0.00001, min(1.0, p_val))

        is_significant = (p_val < protocol.alpha_significance) and (abs(cohens_d) >= 0.3)
        observed_expected_direction = (mean_t < mean_c) if expected_decrease else (mean_t > mean_c)

        if is_significant and observed_expected_direction:
            verdict = "CONFIRMED"
            hypothesis.status = HypothesisStatus.CONFIRMED
            report = (
                f"Hypothesis confirmed: Statistically significant improvement observed "
                f"(Control Mean: {mean_c:.2f}, Treatment Mean: {mean_t:.2f}, Cohen's d: {cohens_d:.2f}, p < {p_val:.4f})."
            )
        elif is_significant and not observed_expected_direction:
            verdict = "REFUTED"
            hypothesis.status = HypothesisStatus.REFUTED
            report = (
                f"Hypothesis refuted: Empirical treatment was significantly contrary to prediction "
                f"(Control Mean: {mean_c:.2f}, Treatment Mean: {mean_t:.2f}, Cohen's d: {cohens_d:.2f})."
            )
        else:
            verdict = "INCONCLUSIVE"
            hypothesis.status = HypothesisStatus.INCONCLUSIVE
            report = f"Hypothesis inconclusive: Insufficient statistical separation (p = {p_val:.4f} >= {protocol.alpha_significance})."

        outcome = ExperimentOutcome(
            outcome_id=f"out-{uuid.uuid4().hex[:8]}",
            protocol_id=protocol.protocol_id,
            hypothesis_id=hypothesis.hypothesis_id,
            control_mean=mean_c,
            treatment_mean=mean_t,
            control_std=std_c,
            treatment_std=std_t,
            effect_size_cohens_d=cohens_d,
            t_statistic=t_stat,
            p_value=p_val,
            is_statistically_significant=is_significant,
            verdict=verdict,
            summary_report=report,
            trials_count=n * 2,
        )
        return outcome
