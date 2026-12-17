"""AURIX AGI Core: General World & Tool Intelligence (Milestone 38).

Provides unified multimodal perception across code, desktop GUI, and physical
robotics, predictive latent forward world modeling, and cross-domain action direction.
"""

from aurix.agiworld.multimodal_perceiver import (
    MultimodalSensoryPerceiver,
    SensoryModality,
    SensoryFrame,
    FusedWorldState,
)
from aurix.agiworld.world_model_engine import (
    LatentWorldModel,
    PredictedStateTransition,
    CounterfactualTrajectory,
)
from aurix.agiworld.universal_action_director import (
    UniversalActionDirector,
    ActionDomain,
    UniversalActionDirective,
    ActionPlan,
)

__all__ = [
    "MultimodalSensoryPerceiver",
    "SensoryModality",
    "SensoryFrame",
    "FusedWorldState",
    "LatentWorldModel",
    "PredictedStateTransition",
    "CounterfactualTrajectory",
    "UniversalActionDirector",
    "ActionDomain",
    "UniversalActionDirective",
    "ActionPlan",
]
