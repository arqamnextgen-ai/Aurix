"""AURIX Time Machine for Historical State Reconstruction and Regression Bisection.

Records cryptographic system/repository snapshots over time, supports temporal
time travel to any point in the past, and conducts automated binary bisection
to pinpoint the exact commit and code mutation that injected a failure.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional
import uuid


@dataclass
class SystemStateSnapshot:
    """Immutable point-in-time state of the repository, configurations, and test suite."""
    snapshot_id: str
    commit_hash: str
    timestamp: str
    author: str
    commit_message: str
    file_checksums: Dict[str, str] = field(default_factory=dict)
    config_parameters: Dict[str, Any] = field(default_factory=dict)
    test_results: Dict[str, bool] = field(default_factory=dict)  # test_name -> passed (True/False)
    service_status: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "commit_hash": self.commit_hash,
            "timestamp": self.timestamp,
            "author": self.author,
            "commit_message": self.commit_message,
            "files_tracked_count": len(self.file_checksums),
            "configs_count": len(self.config_parameters),
            "tests_passing_count": sum(1 for v in self.test_results.values() if v),
            "tests_failing_count": sum(1 for v in self.test_results.values() if not v),
            "service_status": self.service_status,
        }


@dataclass
class BisectionResult:
    """Outcome of an automated binary search regression bisection."""
    bisection_id: str
    target_test_case: str
    first_bad_snapshot_id: str
    first_bad_commit: str
    culprit_author: str
    culprit_message: str
    steps_evaluated: int
    mutated_files: List[str]
    root_cause_diff_summary: str
    bisected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "bisection_id": self.bisection_id,
            "target_test_case": self.target_test_case,
            "first_bad_snapshot_id": self.first_bad_snapshot_id,
            "first_bad_commit": self.first_bad_commit,
            "culprit_author": self.culprit_author,
            "culprit_message": self.culprit_message,
            "steps_evaluated": self.steps_evaluated,
            "mutated_files": self.mutated_files,
            "root_cause_diff_summary": self.root_cause_diff_summary,
            "bisected_at": self.bisected_at,
        }


class AURIXTimeMachine:
    """Temporal navigation engine managing ordered system snapshots and regression bisection."""

    def __init__(self):
        self._snapshots: List[SystemStateSnapshot] = []
        self._by_id: Dict[str, SystemStateSnapshot] = {}
        self._by_commit: Dict[str, SystemStateSnapshot] = {}

    def record_snapshot(
        self,
        commit_hash: str,
        author: str = "aurix-system",
        commit_message: str = "State update",
        file_checksums: Optional[Dict[str, str]] = None,
        config_parameters: Optional[Dict[str, Any]] = None,
        test_results: Optional[Dict[str, bool]] = None,
        service_status: Optional[Dict[str, str]] = None,
        timestamp: Optional[str] = None,
    ) -> SystemStateSnapshot:
        """Appends an immutable state snapshot to the temporal sequence."""
        snapshot_id = f"snap-{uuid.uuid4().hex[:8]}"
        snap = SystemStateSnapshot(
            snapshot_id=snapshot_id,
            commit_hash=commit_hash,
            timestamp=timestamp or datetime.now(timezone.utc).isoformat(),
            author=author,
            commit_message=commit_message,
            file_checksums=file_checksums or {},
            config_parameters=config_parameters or {},
            test_results=test_results or {},
            service_status=service_status or {"gateway": "HEALTHY", "engine": "HEALTHY"},
        )

        self._snapshots.append(snap)
        self._by_id[snapshot_id] = snap
        self._by_commit[commit_hash] = snap
        return snap

    def get_snapshot(self, identifier: str) -> Optional[SystemStateSnapshot]:
        """Resolves a snapshot by either its snapshot ID or commit hash."""
        return self._by_id.get(identifier) or self._by_commit.get(identifier)

    def time_travel_to(self, identifier: str) -> Dict[str, Any]:
        """Reconstructs the precise historical reality at the designated point in time."""
        snap = self.get_snapshot(identifier)
        if not snap:
            raise KeyError(f"Target snapshot or commit not found in Time Machine: {identifier}")

        idx = self._snapshots.index(snap)
        return {
            "snapshot_id": snap.snapshot_id,
            "commit_hash": snap.commit_hash,
            "timestamp": snap.timestamp,
            "timeline_position": f"{idx + 1} of {len(self._snapshots)}",
            "author": snap.author,
            "message": snap.commit_message,
            "file_checksums": snap.file_checksums,
            "config_parameters": snap.config_parameters,
            "test_results": snap.test_results,
            "service_status": snap.service_status,
        }

    def bisect_failure_injection(
        self,
        good_identifier: str,
        bad_identifier: str,
        target_test_case: str,
    ) -> BisectionResult:
        """Executes a logarithmic binary search over snapshots to isolate the exact regression injection."""
        good_snap = self.get_snapshot(good_identifier)
        bad_snap = self.get_snapshot(bad_identifier)

        if not good_snap or not bad_snap:
            raise KeyError("Both good and bad identifiers must exist in the Time Machine timeline.")

        idx_good = self._snapshots.index(good_snap)
        idx_bad = self._snapshots.index(bad_snap)

        if idx_good >= idx_bad:
            raise ValueError("Good snapshot must precede bad snapshot in timeline.")

        # Window of snapshots to bisect
        window = self._snapshots[idx_good : idx_bad + 1]
        low = 0
        high = len(window) - 1
        steps = 0
        first_bad_idx = high

        # Binary search for the first snapshot where target_test_case == False
        while low <= high:
            steps += 1
            mid = (low + high) // 2
            candidate = window[mid]
            passed = candidate.test_results.get(target_test_case, True)

            if not passed:
                # Failure is present at mid; search left half to find if it failed earlier
                first_bad_idx = mid
                high = mid - 1
            else:
                # Still passing at mid; failure must have been introduced later
                low = mid + 1

        culprit_snap = window[first_bad_idx]
        prior_snap = window[first_bad_idx - 1] if first_bad_idx > 0 else window[0]

        # Calculate file diff mutations between prior (good) and culprit (bad)
        mutated_files: List[str] = []
        all_files = set(culprit_snap.file_checksums.keys()) | set(prior_snap.file_checksums.keys())
        for f in all_files:
            c_hash = culprit_snap.file_checksums.get(f)
            p_hash = prior_snap.file_checksums.get(f)
            if c_hash != p_hash:
                mutated_files.append(f)

        diff_summary = f"Mutated {len(mutated_files)} files: {', '.join(mutated_files[:3])}"
        if len(mutated_files) > 3:
            diff_summary += f" (+{len(mutated_files) - 3} more)"

        return BisectionResult(
            bisection_id=f"bisect-{uuid.uuid4().hex[:8]}",
            target_test_case=target_test_case,
            first_bad_snapshot_id=culprit_snap.snapshot_id,
            first_bad_commit=culprit_snap.commit_hash,
            culprit_author=culprit_snap.author,
            culprit_message=culprit_snap.commit_message,
            steps_evaluated=steps,
            mutated_files=mutated_files,
            root_cause_diff_summary=diff_summary,
        )

    def list_timeline(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns ordered timeline metadata for all recorded snapshots."""
        return [s.to_dict() for s in self._snapshots[-limit:]]
