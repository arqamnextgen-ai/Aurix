"""Computational Experiment Protocol Designer.

Designs randomized controlled trial (RCT) protocol specifications,
sample size calculations, and counterfactual control groups.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import math
import uuid

from aurix.science.hypothesis_engine import ScientificHypothesis


@dataclass
class ExperimentVariable:
    """A parameter varied or controlled during experimentation."""
    name: str
    variable_type: str  # "INDEPENDENT", "DEPENDENT", "CONTROL"
    control_value: Any
    treatment_value: Any
    unit: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "variable_type": self.variable_type,
            "control_value": self.control_value,
            "treatment_value": self.treatment_value,
            "unit": self.unit,
        }


@dataclass
class ExperimentProtocol:
    """Complete specification for a reproducible scientific experiment."""
    protocol_id: str
    hypothesis_id: str
    title: str
    variables: List[ExperimentVariable]
    sample_size_per_group: int = 50
    alpha_significance: float = 0.05
    target_statistical_power: float = 0.80
    random_seed: int = 42
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "protocol_id": self.protocol_id,
            "hypothesis_id": self.hypothesis_id,
            "title": self.title,
            "sample_size_per_group": self.sample_size_per_group,
            "alpha_significance": self.alpha_significance,
            "target_statistical_power": self.target_statistical_power,
            "random_seed": self.random_seed,
            "variables": [v.to_dict() for v in self.variables],
            "metadata": self.metadata,
            "created_at": self.created_at,
        }


class ExperimentDesigner:
    """Generates rigorous statistical experiment protocols testing scientific hypotheses."""

    def __init__(self):
        self._protocols: Dict[str, ExperimentProtocol] = {}

    def design_protocol(
        self,
        hypothesis: ScientificHypothesis,
        effect_size: float = 0.5,
        alpha: float = 0.05,
        power: float = 0.80,
    ) -> ExperimentProtocol:
        """Designs a controlled RCT protocol with sample size sizing for given effect size."""
        protocol_id = f"exp-{uuid.uuid4().hex[:8]}"

        # Standard two-sample t-test sample size estimate:
        # n = 2 * ((z_alpha/2 + z_beta) / effect_size)^2
        # For alpha=0.05 (z=1.96) and power=0.80 (z=0.842), numerator ~ 7.85
        z_alpha = 1.96
        z_beta = 0.842
        recommended_n = max(30, math.ceil(2 * ((z_alpha + z_beta) / effect_size) ** 2))

        variables = [
            ExperimentVariable(
                name="gossip_batch_size_kb",
                variable_type="INDEPENDENT",
                control_value=0.0,      # baseline: unbatched
                treatment_value=64.0,   # treatment: batched 64KB
                unit="KB",
            ),
            ExperimentVariable(
                name="packet_loss_rate",
                variable_type="CONTROL",
                control_value=0.05,
                treatment_value=0.05,
                unit="fraction",
            ),
            ExperimentVariable(
                name="consensus_p99_latency_ms",
                variable_type="DEPENDENT",
                control_value=120.0,
                treatment_value=65.0,
                unit="ms",
            ),
        ]

        protocol = ExperimentProtocol(
            protocol_id=protocol_id,
            hypothesis_id=hypothesis.hypothesis_id,
            title=f"Empirical Evaluation: {hypothesis.statement[:60]}...",
            variables=variables,
            sample_size_per_group=recommended_n,
            alpha_significance=alpha,
            target_statistical_power=power,
        )
        self._protocols[protocol_id] = protocol
        return protocol

    def get_protocol(self, protocol_id: str) -> Optional[ExperimentProtocol]:
        """Retrieves an experiment protocol."""
        return self._protocols.get(protocol_id)
