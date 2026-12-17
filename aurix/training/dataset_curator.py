"""AURIX Milestone 44: Autonomous Dataset Curator & DPO/SFT Synthesizer.

Filters high-entropy, verified solutions into structured Direct Preference Optimization (DPO)
and Supervised Fine-Tuning (SFT) training datasets without human intervention.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

from aurix.training.self_play import SelfPlayTrajectory, SyntheticTask
from aurix.training.verification_reward import VerificationOutcome


class TrainingPairType(str, Enum):
    """Dataset sample format type."""
    SFT_INSTRUCTION = "sft_instruction"
    DPO_PREFERENCE = "dpo_preference"


@dataclass
class SFTDataPoint:
    """Supervised fine-tuning instruction and verified output pair."""
    sample_id: str
    prompt: str
    solution: str
    domain: str
    quality_score: float
    checksum: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sample_id": self.sample_id,
            "type": TrainingPairType.SFT_INSTRUCTION.value,
            "prompt": self.prompt,
            "solution": self.solution,
            "domain": self.domain,
            "quality_score": self.quality_score,
            "checksum": self.checksum,
        }


@dataclass
class DPODataPoint:
    """Direct Preference Optimization pair comparing chosen vs rejected trajectories."""
    pair_id: str
    prompt: str
    chosen: str
    rejected: str
    reward_margin: float
    domain: str
    checksum: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "pair_id": self.pair_id,
            "type": TrainingPairType.DPO_PREFERENCE.value,
            "prompt": self.prompt,
            "chosen": self.chosen,
            "rejected": self.rejected,
            "reward_margin": self.reward_margin,
            "domain": self.domain,
            "checksum": self.checksum,
        }


class DatasetCurator:
    """Filters verified execution trajectories and curates DPO and SFT training sets."""

    def __init__(self, curator_id: str = "aurix-dataset-curator-01"):
        self.curator_id = curator_id
        self._sft_records: List[SFTDataPoint] = []
        self._dpo_records: List[DPODataPoint] = []
        self._seen_hashes: set[str] = set()

    def curate_datasets_from_evaluations(
        self,
        task: SyntheticTask,
        trajectories: List[SelfPlayTrajectory],
        outcomes: List[VerificationOutcome],
    ) -> Dict[str, Any]:
        """Ingests task, trajectories, and outcomes to synthesize high-quality SFT & DPO training data."""
        traj_map = {t.trajectory_id: t for t in trajectories}
        passed_outcomes = [o for o in outcomes if o.passed]
        failed_outcomes = [o for o in outcomes if not o.passed]

        new_sft = 0
        new_dpo = 0

        # Curate SFT data from successful executions
        for p_out in passed_outcomes:
            traj = traj_map.get(p_out.trajectory_id)
            if not traj:
                continue

            content = f"{task.prompt}::{traj.proposed_solution}"
            chash = hashlib.sha256(content.encode("utf-8")).hexdigest()
            if chash in self._seen_hashes:
                continue

            self._seen_hashes.add(chash)
            sft_pt = SFTDataPoint(
                sample_id=f"sft-{len(self._sft_records) + 1:04d}",
                prompt=task.prompt,
                solution=traj.proposed_solution,
                domain=task.domain,
                quality_score=p_out.reward_score,
                checksum=chash[:16],
            )
            self._sft_records.append(sft_pt)
            new_sft += 1

        # Curate DPO pairs by matching chosen (passed) vs rejected (failed)
        if passed_outcomes and failed_outcomes:
            best_pass = max(passed_outcomes, key=lambda o: o.reward_score)
            best_traj = traj_map.get(best_pass.trajectory_id)

            for f_out in failed_outcomes:
                f_traj = traj_map.get(f_out.trajectory_id)
                if not f_traj or not best_traj:
                    continue

                margin = round(best_pass.reward_score - f_out.reward_score, 2)
                pair_content = f"{task.prompt}::{best_traj.proposed_solution}::{f_traj.proposed_solution}"
                dhash = hashlib.sha256(pair_content.encode("utf-8")).hexdigest()
                if dhash in self._seen_hashes:
                    continue

                self._seen_hashes.add(dhash)
                dpo_pt = DPODataPoint(
                    pair_id=f"dpo-{len(self._dpo_records) + 1:04d}",
                    prompt=task.prompt,
                    chosen=best_traj.proposed_solution,
                    rejected=f_traj.proposed_solution,
                    reward_margin=margin,
                    domain=task.domain,
                    checksum=dhash[:16],
                )
                self._dpo_records.append(dpo_pt)
                new_dpo += 1

        return {
            "curator_id": self.curator_id,
            "new_sft_samples": new_sft,
            "new_dpo_pairs": new_dpo,
            "total_sft_catalog": len(self._sft_records),
            "total_dpo_catalog": len(self._dpo_records),
            "curation_status": "DATASET_EXPANDED_VERIFIED",
        }

    def export_dataset_manifest(self) -> Dict[str, Any]:
        """Provides a statistical summary of curated training data."""
        return {
            "total_samples": len(self._sft_records) + len(self._dpo_records),
            "sft_samples_count": len(self._sft_records),
            "dpo_pairs_count": len(self._dpo_records),
            "domains": list({s.domain for s in self._sft_records} | {d.domain for d in self._dpo_records}),
            "sft_samples": [s.to_dict() for s in self._sft_records],
            "dpo_pairs": [d.to_dict() for d in self._dpo_records],
        }
