"""AURIX AGI Core: General Problem Solving Subsystem (Milestone 37).

Provides domain-agnostic hierarchical problem decomposition, cross-domain
structural analogy reasoning, and Bayesian uncertainty calibration.
"""

from aurix.agicore.problem_decomposer import (
    DomainAgnosticDecomposer,
    ProblemDimension,
    SubGoalNode,
    HierarchicalProblemDAG,
)
from aurix.agicore.analogy_reasoner import (
    CrossDomainAnalogyReasoner,
    AnalogySourceDomain,
    StructuralMapping,
    AnalogyInferenceResult,
)
from aurix.agicore.uncertainty_calibrator import (
    UncertaintyCalibrator,
    UncertaintyType,
    HypothesisNode,
    CalibratedBeliefState,
)

__all__ = [
    "DomainAgnosticDecomposer",
    "ProblemDimension",
    "SubGoalNode",
    "HierarchicalProblemDAG",
    "CrossDomainAnalogyReasoner",
    "AnalogySourceDomain",
    "StructuralMapping",
    "AnalogyInferenceResult",
    "UncertaintyCalibrator",
    "UncertaintyType",
    "HypothesisNode",
    "CalibratedBeliefState",
]
