"""Test Parity & Semantic Equivalence Verifier for Milestone 31.

Synthesizes differential test suites across legacy and resurrected implementations,
evaluating output equivalence, latency deltas, and issuing verifiable Parity Certificates.
"""

from dataclasses import dataclass, field
import hashlib
import json
import time
import uuid
from typing import Any, Callable, Dict, List, Optional


@dataclass
class ParityComparisonResult:
    test_id: str
    input_payload: Dict[str, Any]
    legacy_output: Any
    modern_output: Any
    is_equivalent: bool
    latency_legacy_ms: float
    latency_modern_ms: float
    discrepancy_details: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "test_id": self.test_id,
            "input_payload": self.input_payload,
            "legacy_output": self.legacy_output,
            "modern_output": self.modern_output,
            "is_equivalent": self.is_equivalent,
            "latency_legacy_ms": round(self.latency_legacy_ms, 3),
            "latency_modern_ms": round(self.latency_modern_ms, 3),
            "latency_improvement_pct": round(
                ((self.latency_legacy_ms - self.latency_modern_ms) / max(0.001, self.latency_legacy_ms)) * 100, 1
            ) if self.latency_legacy_ms > 0 else 0.0,
            "discrepancy_details": self.discrepancy_details,
        }


@dataclass
class ParityCertificate:
    certificate_id: str
    target_system: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    equivalence_rate: float  # 0.0 to 1.0
    certified: bool
    sha256_hash: str
    results: List[ParityComparisonResult] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "certificate_id": self.certificate_id,
            "target_system": self.target_system,
            "total_tests": self.total_tests,
            "passed_tests": self.passed_tests,
            "failed_tests": self.failed_tests,
            "equivalence_rate": round(self.equivalence_rate, 4),
            "certified": self.certified,
            "sha256_hash": self.sha256_hash,
            "results": [r.to_dict() for r in self.results],
        }


class TestParityVerifier:
    """Executes differential test suites comparing legacy and modernized function executions."""

    __test__ = False

    def __init__(self, tolerance: float = 1e-6) -> None:
        self.tolerance = tolerance

    def _compare_values(self, val_a: Any, val_b: Any) -> bool:
        """Deep comparison handling numeric floats and nested dicts."""
        if isinstance(val_a, float) and isinstance(val_b, (float, int)):
            return abs(val_a - float(val_b)) <= self.tolerance
        if isinstance(val_b, float) and isinstance(val_a, (float, int)):
            return abs(float(val_a) - val_b) <= self.tolerance

        if isinstance(val_a, dict) and isinstance(val_b, dict):
            if set(val_a.keys()) != set(val_b.keys()):
                return False
            return all(self._compare_values(val_a[k], val_b[k]) for k in val_a)

        if isinstance(val_a, list) and isinstance(val_b, list):
            if len(val_a) != len(val_b):
                return False
            return all(self._compare_values(a, b) for a, b in zip(val_a, val_b))

        return val_a == val_b

    def verify_differential(
        self,
        target_name: str,
        legacy_fn: Callable[[Dict[str, Any]], Any],
        modern_fn: Callable[[Dict[str, Any]], Any],
        test_inputs: List[Dict[str, Any]],
        pass_threshold: float = 1.0,
    ) -> ParityCertificate:
        """Runs test inputs through legacy and modern implementations, verifying semantic equivalence."""
        cert_id = f"cert-{uuid.uuid4().hex[:12]}"
        results: List[ParityComparisonResult] = []
        passed = 0

        for idx, payload in enumerate(test_inputs, start=1):
            t_id = f"test-case-{idx:03d}"

            # Execute legacy
            t0 = time.perf_counter()
            try:
                legacy_res = legacy_fn(payload)
                legacy_err = None
            except Exception as e:
                legacy_res = None
                legacy_err = f"Legacy Error: {str(e)}"
            t_legacy = (time.perf_counter() - t0) * 1000

            # Execute modern
            t1 = time.perf_counter()
            try:
                modern_res = modern_fn(payload)
                modern_err = None
            except Exception as e:
                modern_res = None
                modern_err = f"Modern Error: {str(e)}"
            t_modern = (time.perf_counter() - t1) * 1000

            discrepancy = None
            if legacy_err or modern_err:
                equivalent = legacy_err == modern_err
                if not equivalent:
                    discrepancy = f"Error mismatch: {legacy_err} vs {modern_err}"
            else:
                equivalent = self._compare_values(legacy_res, modern_res)
                if not equivalent:
                    discrepancy = f"Output mismatch: Legacy={legacy_res} != Modern={modern_res}"

            if equivalent:
                passed += 1

            results.append(
                ParityComparisonResult(
                    test_id=t_id,
                    input_payload=payload,
                    legacy_output=legacy_res if not legacy_err else legacy_err,
                    modern_output=modern_res if not modern_err else modern_err,
                    is_equivalent=equivalent,
                    latency_legacy_ms=t_legacy,
                    latency_modern_ms=t_modern,
                    discrepancy_details=discrepancy,
                )
            )

        total = len(test_inputs)
        eq_rate = passed / max(1, total)
        certified = eq_rate >= pass_threshold

        # Cryptographic certificate hash
        cert_payload = {
            "cert_id": cert_id,
            "target_system": target_name,
            "total": total,
            "passed": passed,
            "rate": eq_rate,
            "certified": certified,
        }
        cert_hash = hashlib.sha256(json.dumps(cert_payload, sort_keys=True).encode("utf-8")).hexdigest()

        return ParityCertificate(
            certificate_id=cert_id,
            target_system=target_name,
            total_tests=total,
            passed_tests=passed,
            failed_tests=total - passed,
            equivalence_rate=eq_rate,
            certified=certified,
            sha256_hash=cert_hash,
            results=results,
        )
