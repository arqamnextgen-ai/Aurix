"""Autonomous Experiment Designer for AURIX.

Automates hypothesis formulation, experimental variable control, controlled
A/B/multivariate trials, measurement loops, statistical significance evaluation,
and closed-loop next hypothesis formulation.
"""

from enum import Enum
import math
import random
import time
import uuid
from typing import Any, Callable, Dict, List, Optional
from pydantic import BaseModel, Field


class HypothesisStatus(str, Enum):
    """Evaluation status of an experimental hypothesis."""
    FORMULATED = "FORMULATED"
    TESTING = "TESTING"
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    INCONCLUSIVE = "INCONCLUSIVE"


class MetricObjective(str, Enum):
    """Directional optimization target for the experiment."""
    MINIMIZE_LATENCY = "MINIMIZE_LATENCY"
    MAXIMIZE_THROUGHPUT = "MAXIMIZE_THROUGHPUT"
    MAXIMIZE_ACCURACY = "MAXIMIZE_ACCURACY"
    MINIMIZE_ERROR_RATE = "MINIMIZE_ERROR_RATE"
    MINIMIZE_TOKEN_COST = "MINIMIZE_TOKEN_COST"


class ExperimentalHypothesis(BaseModel):
    """A formal testable statement with expected metric deltas."""
    hypothesis_id: str
    statement: str
    target_metric: str
    objective: MetricObjective
    baseline_threshold: float
    expected_delta_percent: float
    status: HypothesisStatus = HypothesisStatus.FORMULATED
    confidence_score: float = 0.0
    p_value: Optional[float] = None
    effect_size: Optional[float] = None
    created_at: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hypothesis_id": self.hypothesis_id,
            "statement": self.statement,
            "target_metric": self.target_metric,
            "objective": self.objective.value,
            "baseline_threshold": self.baseline_threshold,
            "expected_delta_percent": self.expected_delta_percent,
            "status": self.status.value,
            "confidence_score": self.confidence_score,
            "p_value": self.p_value,
            "effect_size": self.effect_size,
            "created_at": self.created_at,
        }


class ExperimentTreatment(BaseModel):
    """A specific parameter variant being evaluated against control."""
    treatment_id: str
    name: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    is_control: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "treatment_id": self.treatment_id,
            "name": self.name,
            "parameters": self.parameters,
            "is_control": self.is_control,
        }


class ExperimentTrialResult(BaseModel):
    """Empirical measurement from a single trial execution."""
    trial_id: str
    treatment_id: str
    iteration: int
    metrics: Dict[str, float]
    timestamp: float = Field(default_factory=time.time)


class ExperimentLoopReport(BaseModel):
    """Final empirical synthesis report after all experiment iterations."""
    experiment_id: str
    hypothesis: ExperimentalHypothesis
    total_trials: int
    control_metrics: Dict[str, float]
    treatment_metrics: Dict[str, Dict[str, float]]
    winner_treatment_id: Optional[str]
    improvement_percent: float
    statistical_significance: bool
    verdict: str
    recommendations: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "hypothesis": self.hypothesis.to_dict(),
            "total_trials": self.total_trials,
            "control_metrics": self.control_metrics,
            "treatment_metrics": self.treatment_metrics,
            "winner_treatment_id": self.winner_treatment_id,
            "improvement_percent": self.improvement_percent,
            "statistical_significance": self.statistical_significance,
            "verdict": self.verdict,
            "recommendations": self.recommendations,
        }


class AutonomousExperimentDesigner:
    """Designs experiments, controls variables, runs measurement loops, and evaluates significance."""

    def __init__(self) -> None:
        self.hypotheses: Dict[str, ExperimentalHypothesis] = {}
        self.experiments: Dict[str, Dict[str, Any]] = {}
        self.reports: Dict[str, ExperimentLoopReport] = {}

    def formulate_hypothesis(
        self,
        statement: str,
        target_metric: str = "latency_ms",
        objective: MetricObjective = MetricObjective.MINIMIZE_LATENCY,
        baseline_threshold: float = 100.0,
        expected_delta_percent: float = 20.0,
        hypothesis_id: Optional[str] = None,
    ) -> ExperimentalHypothesis:
        """Formulates an empirical hypothesis for optimization."""
        hid = hypothesis_id or f"hypo-{uuid.uuid4().hex[:8]}"
        hypo = ExperimentalHypothesis(
            hypothesis_id=hid,
            statement=statement,
            target_metric=target_metric,
            objective=objective,
            baseline_threshold=baseline_threshold,
            expected_delta_percent=expected_delta_percent,
            status=HypothesisStatus.FORMULATED,
        )
        self.hypotheses[hid] = hypo
        return hypo

    def design_experiment(
        self,
        hypothesis_id: str,
        treatments: List[ExperimentTreatment],
        sample_size_per_variant: int = 20,
        experiment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Designs the experimental setup with control and treatment variants."""
        if hypothesis_id not in self.hypotheses:
            raise KeyError(f"Hypothesis '{hypothesis_id}' not found.")

        eid = experiment_id or f"exp-{uuid.uuid4().hex[:8]}"
        exp = {
            "experiment_id": eid,
            "hypothesis_id": hypothesis_id,
            "treatments": treatments,
            "sample_size": sample_size_per_variant,
            "created_at": time.time(),
        }
        self.experiments[eid] = exp
        return exp

    def _calculate_stats(self, values: List[float]) -> Dict[str, float]:
        """Calculates mean, variance, standard deviation, and p95."""
        if not values:
            return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0, "p95": 0.0}

        n = len(values)
        mean = sum(values) / n
        variance = sum((x - mean) ** 2 for x in values) / max(1, n - 1)
        std = math.sqrt(variance)
        sorted_vals = sorted(values)
        p95_idx = int(0.95 * n)

        return {
            "mean": round(mean, 3),
            "std": round(std, 3),
            "min": round(sorted_vals[0], 3),
            "max": round(sorted_vals[-1], 3),
            "p95": round(sorted_vals[min(p95_idx, n - 1)], 3),
        }

    def _welch_t_test(
        self,
        control_vals: List[float],
        treatment_vals: List[float],
    ) -> Dict[str, float]:
        """Performs two-sample Welch's t-test approximation."""
        n1, n2 = len(control_vals), len(treatment_vals)
        if n1 < 2 or n2 < 2:
            return {"t_stat": 0.0, "p_value": 1.0, "effect_size": 0.0}

        mean1 = sum(control_vals) / n1
        mean2 = sum(treatment_vals) / n2
        var1 = sum((x - mean1) ** 2 for x in control_vals) / (n1 - 1)
        var2 = sum((x - mean2) ** 2 for x in treatment_vals) / (n2 - 1)

        denom = math.sqrt((var1 / n1) + (var2 / n2)) if ((var1 / n1) + (var2 / n2)) > 0 else 0.0001
        t_stat = (mean1 - mean2) / denom

        # Pooled standard deviation for Cohen's d effect size
        pooled_std = math.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / max(1, n1 + n2 - 2))
        effect_size = (mean1 - mean2) / pooled_std if pooled_std > 0 else 0.0

        # Approximate p-value from t-statistic using logistic approximation
        z = abs(t_stat)
        if z >= 8.0:
            p_val = 0.00001
        else:
            p_val = round(2.0 * (1.0 / (1.0 + math.exp(0.07056 * (z**3) + 1.5976 * z))), 5)

        return {
            "t_stat": round(t_stat, 3),
            "p_value": p_val,
            "effect_size": round(abs(effect_size), 3),
        }

    def execute_experiment_loop(
        self,
        experiment_id: str,
        execution_target_fn: Callable[[Dict[str, Any]], Dict[str, float]],
        max_iterations: Optional[int] = None,
    ) -> ExperimentLoopReport:
        """Executes randomized measurement trials and synthesizes empirical conclusions."""
        if experiment_id not in self.experiments:
            raise KeyError(f"Experiment '{experiment_id}' not found.")

        exp = self.experiments[experiment_id]
        hypo = self.hypotheses[exp["hypothesis_id"]]
        hypo.status = HypothesisStatus.TESTING
        treatments: List[ExperimentTreatment] = exp["treatments"]
        sample_size = max_iterations or exp["sample_size"]

        trial_results: Dict[str, List[float]] = {t.treatment_id: [] for t in treatments}
        control_id = next((t.treatment_id for t in treatments if t.is_control), treatments[0].treatment_id)

        # 1. Run randomized trials
        for i in range(sample_size):
            # Shuffle order to prevent temporal bias
            order = list(treatments)
            random.shuffle(order)
            for t in order:
                measured = execution_target_fn(t.parameters)
                metric_val = measured.get(hypo.target_metric, 0.0)
                trial_results[t.treatment_id].append(metric_val)

        # 2. Compute statistics
        control_vals = trial_results[control_id]
        control_stats = self._calculate_stats(control_vals)

        treatment_stats: Dict[str, Dict[str, float]] = {}
        winner_id: Optional[str] = None
        best_delta = 0.0
        best_p_val = 1.0
        best_effect = 0.0

        for t in treatments:
            t_stats = self._calculate_stats(trial_results[t.treatment_id])
            treatment_stats[t.treatment_id] = t_stats

            if not t.is_control:
                # Calculate improvement vs control
                c_mean = control_stats["mean"]
                t_mean = t_stats["mean"]

                if hypo.objective in [MetricObjective.MINIMIZE_LATENCY, MetricObjective.MINIMIZE_ERROR_RATE, MetricObjective.MINIMIZE_TOKEN_COST]:
                    delta_pct = ((c_mean - t_mean) / c_mean) * 100.0 if c_mean > 0 else 0.0
                else:
                    delta_pct = ((t_mean - c_mean) / c_mean) * 100.0 if c_mean > 0 else 0.0

                test_res = self._welch_t_test(control_vals, trial_results[t.treatment_id])
                p_val = test_res["p_value"]

                if delta_pct > best_delta:
                    best_delta = delta_pct
                    winner_id = t.treatment_id
                    best_p_val = p_val
                    best_effect = test_res["effect_size"]

        # 3. Formulate empirical conclusion
        is_significant = best_p_val < 0.05
        meets_threshold = best_delta >= hypo.expected_delta_percent

        if is_significant and meets_threshold and best_delta > 0:
            verdict = "HYPOTHESIS_SUPPORTED"
            hypo.status = HypothesisStatus.SUPPORTED
            confidence = min(0.99, round(1.0 - best_p_val, 3))
        elif is_significant and best_delta <= 0:
            verdict = "HYPOTHESIS_REFUTED"
            hypo.status = HypothesisStatus.REFUTED
            confidence = min(0.99, round(1.0 - best_p_val, 3))
        elif not is_significant:
            verdict = "INCONCLUSIVE_NO_SIGNIFICANCE"
            hypo.status = HypothesisStatus.INCONCLUSIVE
            confidence = 0.50
        else:
            verdict = "HYPOTHESIS_PARTIAL_IMPROVEMENT"
            hypo.status = HypothesisStatus.INCONCLUSIVE
            confidence = 0.70

        hypo.confidence_score = confidence
        hypo.p_value = best_p_val
        hypo.effect_size = best_effect

        recommendations = [
            f"Observed improvement of {best_delta:.2f}% on '{hypo.target_metric}' with p-value {best_p_val}.",
            f"Statistical significance achieved: {is_significant} (Effect size Cohen's d: {best_effect}).",
        ]
        if winner_id:
            recommendations.append(f"Recommended treatment for promotion: '{winner_id}'.")

        report = ExperimentLoopReport(
            experiment_id=experiment_id,
            hypothesis=hypo,
            total_trials=sample_size * len(treatments),
            control_metrics=control_stats,
            treatment_metrics=treatment_stats,
            winner_treatment_id=winner_id,
            improvement_percent=round(best_delta, 2),
            statistical_significance=is_significant,
            verdict=verdict,
            recommendations=recommendations,
        )
        self.reports[experiment_id] = report
        return report

    def generate_closed_loop_next_hypothesis(
        self,
        report: ExperimentLoopReport,
    ) -> ExperimentalHypothesis:
        """Formulates the next iterative hypothesis based on previous experiment results."""
        prev = report.hypothesis
        if report.verdict == "HYPOTHESIS_SUPPORTED":
            # Push further in winning direction
            new_statement = (
                f"Further optimizing parameters of '{report.winner_treatment_id}' "
                f"will yield an additional {prev.expected_delta_percent * 0.75:.1f}% improvement on '{prev.target_metric}'."
            )
            return self.formulate_hypothesis(
                statement=new_statement,
                target_metric=prev.target_metric,
                objective=prev.objective,
                baseline_threshold=report.treatment_metrics.get(report.winner_treatment_id or "", {}).get("mean", prev.baseline_threshold),
                expected_delta_percent=round(prev.expected_delta_percent * 0.75, 1),
            )
        else:
            # Pivot strategy
            new_statement = (
                f"Alternative concurrency scaling strategy will overcome regression "
                f"and achieve {prev.expected_delta_percent:.1f}% reduction in '{prev.target_metric}'."
            )
            return self.formulate_hypothesis(
                statement=new_statement,
                target_metric=prev.target_metric,
                objective=prev.objective,
                baseline_threshold=prev.baseline_threshold,
                expected_delta_percent=prev.expected_delta_percent,
            )
