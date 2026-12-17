"""AURIX Milestone 45: Meta-Cognitive Introspection & Quantum/Neuromorphic Bridge Package."""

from aurix.metacog.uncertainty_calibrator import (
    UncertaintySource,
    EpistemicAuditReport,
    MetaCognitiveUncertaintyCalibrator,
)
from aurix.metacog.quantum_neuromorphic import (
    ComputeBackendType,
    SNNSpikeTrainResult,
    QuantumOptimizationResult,
    SpikingNeuralNetworkBridge,
    QuantumOptimizationBridge,
    HeterogeneousComputeRouter,
)

__all__ = [
    "UncertaintySource",
    "EpistemicAuditReport",
    "MetaCognitiveUncertaintyCalibrator",
    "ComputeBackendType",
    "SNNSpikeTrainResult",
    "QuantumOptimizationResult",
    "SpikingNeuralNetworkBridge",
    "QuantumOptimizationBridge",
    "HeterogeneousComputeRouter",
]
