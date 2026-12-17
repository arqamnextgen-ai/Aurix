"""Aurix Simulation & Digital Environments Package.

Provides high-fidelity digital twin environments, counterfactual "What-If" branching
simulators, chaos failure laboratories, and synthetic data generators for safe
pre-execution testing.
"""

from aurix.simulation.digital_twin import (
    DigitalTwinEnvironment,
    TwinService,
    ServiceHealth,
)
from aurix.simulation.counterfactual import (
    CounterfactualSimulator,
    ProposedActionType,
    CounterfactualOutcome,
)
from aurix.simulation.failure_laboratory import (
    FailureLaboratory,
    FaultType,
    FaultInjectionSpec,
    ChaosExperimentResult,
)
from aurix.simulation.synthetic_data import SyntheticDataGenerator

__all__ = [
    "DigitalTwinEnvironment",
    "TwinService",
    "ServiceHealth",
    "CounterfactualSimulator",
    "ProposedActionType",
    "CounterfactualOutcome",
    "FailureLaboratory",
    "FaultType",
    "FaultInjectionSpec",
    "ChaosExperimentResult",
    "SyntheticDataGenerator",
]
