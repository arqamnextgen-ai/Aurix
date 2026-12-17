"""AURIX Milestone 44: Autonomous Model & Agent Continuous Self-Training Pipeline Package."""

from aurix.training.self_play import (
    TaskDifficulty,
    SyntheticTask,
    SelfPlayTrajectory,
    SelfPlayEngine,
)
from aurix.training.verification_reward import (
    VerificationOutcome,
    VerificationRewardGate,
)
from aurix.training.dataset_curator import (
    TrainingPairType,
    SFTDataPoint,
    DPODataPoint,
    DatasetCurator,
)
from aurix.training.lora_engine import (
    ModelTargetFamily,
    LoRAAdapterProfile,
    AutonomousLoRAEngine,
)
from aurix.training.model_spawner import (
    TargetDeviceClass,
    DistilledStudentModel,
    TeacherStudentDistiller,
)
from aurix.training.evaluation_gatekeeper import (
    GatekeeperAuditReport,
    AntiForgettingGatekeeper,
)

__all__ = [
    "TaskDifficulty",
    "SyntheticTask",
    "SelfPlayTrajectory",
    "SelfPlayEngine",
    "VerificationOutcome",
    "VerificationRewardGate",
    "TrainingPairType",
    "SFTDataPoint",
    "DPODataPoint",
    "DatasetCurator",
    "ModelTargetFamily",
    "LoRAAdapterProfile",
    "AutonomousLoRAEngine",
    "TargetDeviceClass",
    "DistilledStudentModel",
    "TeacherStudentDistiller",
    "GatekeeperAuditReport",
    "AntiForgettingGatekeeper",
]
