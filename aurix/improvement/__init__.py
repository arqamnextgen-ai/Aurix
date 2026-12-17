"""Aurix Evaluation-Driven Self-Improvement Package.

Provides controlled offline optimization of agent prompts, error-conditioned
dataset synthesis, DSPy-style prompt mutation, and strict zero-regression
promotion gates requiring 100% test parity and security compliance.
"""

from aurix.improvement.failure_synthesizer import (
    FailureCategory,
    FailureRecord,
    SyntheticTestCase,
    FailureDatasetSynthesizer,
)
from aurix.improvement.prompt_optimizer import (
    PromptTemplate,
    OptimizationResult,
    PromptOptimizationEngine,
)
from aurix.improvement.promotion_gate import (
    PromotionVerdict,
    PromotionDecision,
    PromotionGate,
)

__all__ = [
    "FailureCategory",
    "FailureRecord",
    "SyntheticTestCase",
    "FailureDatasetSynthesizer",
    "PromptTemplate",
    "OptimizationResult",
    "PromptOptimizationEngine",
    "PromotionVerdict",
    "PromotionDecision",
    "PromotionGate",
]
