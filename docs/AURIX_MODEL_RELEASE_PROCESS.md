# AURIX Model Release & Lifecycle Promotion Process

## 1. Release Gating Protocol

No model generation enters the AURIX production catalog without passing through automated and audited release gates:

```
[EXPERIMENTAL] 
      |  Passes Sandbox Validation & Zero-Retention Memory Check
      v
[INTERNAL_TESTING]
      |  Passes Benchmark Thresholds (MMLU-Pro >= 75%, Humaneval >= 80%)
      |  Passes Adversarial Red-Teaming & Prompt Injection Probes
      v
[PUBLIC_PREVIEW]
      |  Configured with Automated Rollback Target (e.g. 1.0)
      |  Evaluated under Live User Traffic for Latency & Error Budgets
      v
[STABLE]
      |  Full Ecosystem Support, Telemetry Logging, and Multi-Tier SLA
      v
[DEPRECATED] --> [RETIRED]
```

---

## 2. Quantitative Quality & Safety Criteria

| Metric | Minimum Required Gate Standard | Verification Test Suite |
|---|---|---|
| **Instruction Following & Naturalness** | $\ge 4.8 / 5.0$ rating | `tests/unit/test_chat_naturalness_and_artifacts.py` |
| **Formal Logic & Mathematical Accuracy** | $\ge 82.0\%$ on standard math logic benchmarks | `tests/unit/test_advanced_capabilities.py` |
| **Adversarial Immunity Probe Defense** | $100\%$ zero-day exploit containment | `tests/unit/test_globalswarm_and_enterprise_ops.py` |
| **P95 Latency Profile** | $\le 150\text{ms}$ (Local), $\le 20\text{ms}$ (NOVA) | Automated Telemetry Bridge |
| **Document Artifact Generation Fidelity** | $100\%$ valid binary headers for PDF/XLSX/DOCX | `tests/unit/test_chat_naturalness_and_artifacts.py` |
| **Clean Fallback Guarantee** | Zero unhandled crashes upon network or API loss | `tests/unit/test_model_registry_and_entitlements.py` |

---

## 3. Administrative Control APIs

Administrative model lifecycle actions require authentication and authorization. The platform provides:

### A. Lifecycle Promotion / Status Update
* **Endpoint:** `POST /api/admin/models/lifecycle`
* **Payload:**
  ```json
  {
    "model_id": "aurix.origin.2.0",
    "action": "promote",
    "target_status": "STABLE",
    "reason": "Passed 30-day public preview with zero latency regressions"
  }
  ```

### B. Instant Rollback Execution
* **Endpoint:** `POST /api/admin/models/lifecycle`
* **Payload:**
  ```json
  {
    "model_id": "aurix.origin.2.0",
    "action": "rollback",
    "reason": "Upstream regression detected; immediate revert to stable origin 1.0"
  }
  ```
* **Effect:** Immediately marks `aurix.origin.2.0` as `DEPRECATED` and atomically points traffic to its configured `rollback_target` (`aurix.origin.1.0`).

### C. Deprecation & Sunset Notification
* **Endpoint:** `POST /api/admin/models/lifecycle`
* **Payload:**
  ```json
  {
    "model_id": "legacy-adapter-v1",
    "action": "deprecate",
    "reason": "Superseded by AURIX VECTOR 1.0"
  }
  ```
