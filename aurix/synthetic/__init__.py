"""Aurix Synthetic Environment Builder & Autonomous Experiment Package (Milestone 29).

Provides schema-driven synthetic dataset generation, isolated mock APIs & databases,
autonomous hypothesis formulation & measurement loops, and capability evolution graphs.
"""

from aurix.synthetic.environment_builder import (
    SyntheticEnvironmentBuilder,
    SyntheticEnvironment,
    MockEndpoint,
    MockDatabase,
    SyntheticDataGenerator,
    EnvironmentStatus,
    MockServiceType,
)
from aurix.synthetic.experiment_designer import (
    AutonomousExperimentDesigner,
    ExperimentalHypothesis,
    ExperimentTreatment,
    ExperimentTrialResult,
    ExperimentLoopReport,
    HypothesisStatus,
    MetricObjective,
)
from aurix.synthetic.evolution_graph import (
    SkillEvolutionGraph,
    CapabilityDependency,
    EvolutionNode,
    EvolutionStatus,
    DependencyType,
)

__all__ = [
    # Synthetic Environment Builder
    "SyntheticEnvironmentBuilder",
    "SyntheticEnvironment",
    "MockEndpoint",
    "MockDatabase",
    "SyntheticDataGenerator",
    "EnvironmentStatus",
    "MockServiceType",
    # Autonomous Experiment Designer
    "AutonomousExperimentDesigner",
    "ExperimentalHypothesis",
    "ExperimentTreatment",
    "ExperimentTrialResult",
    "ExperimentLoopReport",
    "HypothesisStatus",
    "MetricObjective",
    # Skill Evolution Graph
    "SkillEvolutionGraph",
    "CapabilityDependency",
    "EvolutionNode",
    "EvolutionStatus",
    "DependencyType",
]
