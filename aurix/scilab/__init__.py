"""AURIX Milestone 46: Open-Ended Scientific Discovery & Autonomous Laboratory Simulator Package."""

from aurix.scilab.hypothesis_generator import (
    ScientificDomain,
    ScientificHypothesis,
    AutonomousHypothesisGenerator,
)
from aurix.scilab.lab_simulator import (
    LabActionType,
    RoboticLabStep,
    RoboticProtocolSpecification,
    SimulatedExperimentResult,
    DigitalWetLabSimulator,
)

__all__ = [
    "ScientificDomain",
    "ScientificHypothesis",
    "AutonomousHypothesisGenerator",
    "LabActionType",
    "RoboticLabStep",
    "RoboticProtocolSpecification",
    "SimulatedExperimentResult",
    "DigitalWetLabSimulator",
]
