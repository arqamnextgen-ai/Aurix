# AURIX Autonomous Agent & Task DAG Architecture

## 1. Architectural Philosophy
The AURIX agent runtime follows a deterministic, human-governed execution model:
> *"Maximum useful autonomy with minimum necessary permissions and continuous human control."*

No language model has raw shell execution privileges or permission bypass rights. Every agent action is decomposed through a directed acyclic graph (DAG), validated against granular risk tiers, and intercepted at human approval gates when consequential actions are detected.

```
[ User Request ]
       │
       ▼
[ PersonalAssistantAgent ] ──► [ Intent Classifier & DAG Planner ]
                                        │
                                        ▼
                                [ TaskStep DAG ]
                                ┌───────┴───────┐
                                ▼               ▼
                            [ LOW Risk ]    [ HIGH Risk ]
                                │               │
                                ▼               ▼
                          [ Auto Exec ]   [ Human Approval Gate ]
                                                │ (Approved)
                                                ▼
                                         [ Execution Pipeline ]
                                                │
                                                ▼
                                     [ Verifier & Audit Log ]
```

---

## 2. Agent Catalog & Specialization

| Agent Name | Module | Primary Responsibility | Allowed Tools | Risk Envelope |
| :--- | :--- | :--- | :--- | :--- |
| `PersonalAssistantAgent` | [`aurix/agents/personal_agent.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/agents/personal_agent.py) | Request decomposition, DAG execution, risk assessment | `universal_gateway` | LOW to HIGH (Gated) |
| `CodeAgent` | [`aurix/agents/code_agent.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/agents/code_agent.py) | Code synthesis, refactoring, patch generation | `git_diff_reader`, `sandbox_fs` | MEDIUM |
| `QAAgent` | [`aurix/agents/test_runner_agent.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/agents/test_runner_agent.py) | Test execution and regression verification | `sandbox_test_runner` | LOW |
| `VideoEditorAgent` | [`aurix/video/prompt_editor.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/video/prompt_editor.py) | Timeline manipulation, clip trimming, caption insertion | `timeline_builder`, `render_pipeline` | LOW |
| `FleetCoordinatorAgent` | [`aurix/devices/fleet_coordinator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/devices/fleet_coordinator.py) | Single & multi-device node dispatch | `device_action_bridge` | MEDIUM to HIGH |
| `GovernanceAgent` | [`aurix/security/policy_engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/security/policy_engine.py) | Human approval verification and signature checks | `human_approval_gate` | ENFORCEMENT |

---

## 3. Risk-Tier Classification Engine

1. **LOW RISK (Automated Execution Allowed):**
   * Read-only file inspection within authorized directory bounds.
   * Document summarization and draft text creation.
   * Local timeline scrubbing, trimming, and zoom adjustments.
   * System health queries and non-destructive diagnostic telemetry.

2. **MEDIUM RISK (Controlled Execution with Audit Trace):**
   * Workspace file edits, code patch application in test branches.
   * Media container generation and artifact compilation.
   * Non-destructive device configuration tweaks.

3. **HIGH RISK (Strict Human Approval Required):**
   * External communication dispatch (emails, WhatsApp, social posting).
   * Irreversible file deletions or system directory modifications.
   * Financial transactions, payment approvals, ticket booking execution.
   * Production server software deployments.

---

## 4. Lifecycle Task State Machine

A task transitions through explicit, non-simulated lifecycle states:
1. `Queued`: Initial submission and queue placement.
2. `Planning`: Intent decomposition into ordered DAG steps.
3. `Awaiting Approval`: Halted at human gate for user authorization token.
4. `Running`: Step execution by assigned specialist agents.
5. `Verifying`: Output existence, format, and checksum verification.
6. `Completed`: All steps successfully verified.
7. `Partially Completed`: Subset of steps completed before non-critical stoppage.
8. `Failed`: Error encountered during execution with honest failure explanation.
9. `Cancelled`: Explicitly halted by user request.
