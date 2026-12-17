"""AURIX Scientific Discovery Engine Subsystem.

Provides automated literature synthesis, hypothesis generation with falsifiability,
RCT computational experiment protocol design, Monte Carlo simulation testing,
and automated multi-perspective peer-review validation.
"""

from aurix.science.literature_synthesizer import (
    ScientificPaper,
    KnowledgeGap,
    LiteratureSynthesizer,
)
from aurix.science.hypothesis_engine import (
    ScientificHypothesis,
    HypothesisStatus,
    HypothesisEngine,
)
from aurix.science.experiment_designer import (
    ExperimentVariable,
    ExperimentProtocol,
    ExperimentDesigner,
)
from aurix.science.simulation_runner import (
    ExperimentOutcome,
    ScientificSimulationRunner,
)
from aurix.science.peer_review import (
    ReviewVerdict,
    ReviewEvaluation,
    PeerReviewReport,
    PeerReviewCommittee,
)

__all__ = [
    "ScientificPaper",
    "KnowledgeGap",
    "LiteratureSynthesizer",
    "ScientificHypothesis",
    "HypothesisStatus",
    "HypothesisEngine",
    "ExperimentVariable",
    "ExperimentProtocol",
    "ExperimentDesigner",
    "ExperimentOutcome",
    "ScientificSimulationRunner",
    "ReviewVerdict",
    "ReviewEvaluation",
    "PeerReviewReport",
    "PeerReviewCommittee",
]
