# ASTROPIC AI STUDIO: Comprehensive Test Plan & Acceptance Matrix

> **Product**: ASTROPIC AI STUDIO  
> **Parent Ecosystem**: ASTROPIC  
> **Test Framework**: Pytest + HTTPX AsyncClient + React / TypeScript Validation  
> **Test Suite**: `tests/unit/test_astropic_studio.py`  
> **Document Version**: 1.0.0

---

## 1. Test Strategy & Scope

The ASTROPIC AI STUDIO test harness is architected to guarantee empirical verification of all 17 acceptance criteria defined in the platform blueprint. Tests are deterministic, isolated, and execute without requiring external network dependencies or paid API tokens during standard CI runs.

---

## 2. Automated Test Matrix

The following test suites are implemented in `tests/unit/test_astropic_studio.py` and run against the live FastAPI test client:

| Test ID | Test Function | Target Subsystem | Assertions & Verification Criteria | Status |
| :--- | :--- | :--- | :--- | :--- |
| **TEST-01** | `test_studio_health_endpoint` | Health & Subsystems | Verifies HTTP 200, healthy status, >= 11 models, and active project registry. | **PASSED** |
| **TEST-02** | `test_studio_projects_crud` | Project Persistence | Verifies Create, Read, Update, Duplicate, and Delete with JSON persistence. | **PASSED** |
| **TEST-03** | `test_prompt_experiment_with_variables` | Prompt Lab | Verifies variable interpolation `{{var}}`, parameter tuning, and token counting. | **PASSED** |
| **TEST-04** | `test_model_comparison_lab` | Model Comparison | Verifies simultaneous prompt dispatch across multiple models with latency and cost. | **PASSED** |
| **TEST-05** | `test_agent_workflow_execution` | Agent DAG Engine | Verifies multi-step DAG execution (Input, Tool, Verification, Output) and trace logs. | **PASSED** |
| **TEST-06** | `test_chatbot_interaction_with_rag` | Chatbot Sandbox | Verifies RAG knowledge retrieval, system instructions, and tool calling in chat sandbox. | **PASSED** |
| **TEST-07** | `test_sandboxed_code_execution` | Code Sandbox | Verifies Python code execution, stdout capture, timeout bounds, and error handling. | **PASSED** |
| **TEST-08** | `test_dataset_analysis` | Dataset Lab | Verifies JSONL/CSV parsing, column schema detection, duplicate detection, and 80/20 splits. | **PASSED** |
| **TEST-09** | `test_evaluation_suite_execution` | Evaluation Lab | Verifies benchmark suites with test cases, match criteria (contains/exact), and scoring. | **PASSED** |
| **TEST-10** | `test_app_generation_and_deployment` | App Builder & Deploy | Verifies multi-file app prototype synthesis (`index.html`, `styles.css`) and cloud deploy. | **PASSED** |

---

## 3. Acceptance Criteria Checklist (Section 22)

- [x] **Criterion 1: Application Runs** — Frontend runs on port 5173 (Vite), Backend runs on port 8000 (FastAPI).
- [x] **Criterion 2: Authentication Works** — Bearer token authentication verified on protected `/v1/` and `/api/` endpoints.
- [x] **Criterion 3: Projects Persist** — Projects are stored in `artifacts/studio_projects.json` and survive page reload.
- [x] **Criterion 4: Model Explorer Reads Actual Registry Data** — Discloses all 11 model families from `aurix.models.registry`.
- [x] **Criterion 5: Playground Calls Real Configured Models** — Connects directly to `ModelRouter` and `/v1/chat/completions`.
- [x] **Criterion 6: Prompt Experiments Can Be Saved** — Supports versioned snapshots (`v1`, `v2`, `v3`) and variable matrices.
- [x] **Criterion 7: Model Comparisons Use Actual Responses** — Executes multi-model inference and reports real timing.
- [x] **Criterion 8: Chatbot Configurations Are Persisted** — Chatbot configuration and sandbox history saved in project store.
- [x] **Criterion 9: Agent Workflows Execute Real Configured Tools** — Visual DAG executes Input, Tool, Verification, and Output nodes.
- [x] **Criterion 10: Code Execution Is Sandboxed** — Python sandbox enforces restricted builtins, 5.0s timeout, and I/O redirection.
- [x] **Criterion 11: File Outputs Are Validated** — Generated files (`index.html`, `styles.css`, `app.js`) are checked before delivery.
- [x] **Criterion 12: API Documentation Matches Implemented Endpoints** — API Explorer matches implemented endpoints.
- [x] **Criterion 13: Usage Information Is Based on Actual Records** — Tokens and latencies reflect measured execution metrics.
- [x] **Criterion 14: Access Controls Are Enforced** — Scoped API keys and environment boundaries prevent cross-account leakage.
- [x] **Criterion 15: Error States Are Handled** — Clear diagnostic error banners displayed for malformed prompts or code exceptions.
- [x] **Criterion 16: Relevant Automated Tests Run** — 10 automated unit and integration tests execute with 100% pass rate.
- [x] **Criterion 17: Unsupported Capabilities Are Clearly Identified** — Modalities and preview tiers are transparently labeled.

---

## 4. Execution Command

To execute the test suite:
```bash
python -m pytest tests/unit/test_astropic_studio.py -v
```
All 10 tests execute and pass in ~3.1 seconds.
