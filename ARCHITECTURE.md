# AURIX SYSTEM ARCHITECTURE

> High-Level Architecture, Subsystems, Interfaces, and Data Flow Contracts.

---

## 1. Architectural Blueprint

Aurix is designed around a decoupled, modular, event-driven kernel. It enforces a strict separation between **Reasoning (Probabilistic)** and **Control / Execution (Deterministic)**.

```
+-------------------------------------------------------------------------------+
|                                 AURIX GATEWAY                                 |
|                      (CLI / REST API / WebSocket / IPC)                       |
+---------------------------------------+---------------------------------------+
                                        |
+---------------------------------------v---------------------------------------+
|                               AURIX CORE ENGINE                               |
|   - Session & Context Coordinator                                             |
|   - Task DAG Planner & Dependency Graph                                       |
|   - Event Bus & Telemetry Dispatcher                                          |
+--------+------------------+-------------------+------------------+------------+
         |                  |                   |                  |
+--------v-------+  +-------v--------+  +-------v--------+  +------v------------+
|  MODEL ROUTER  |  | AGENT RUNTIME  |  | PERMISSION &   |  | MEMORY ENGINE     |
|   ABSTRACTION  |  |   & FACTORY    |  | POLICY ENGINE  |  |                   |
| - Provider     |  | - Agent State  |  | - Risk Gate    |  | - Ephemeral/Task  |
|   Adapters     |  |   Machine      |  | - Agent        |  | - Session/User    |
| - Capability   |  | - Factory Spec |  |   Firewall     |  | - Long-term       |
|   Routing      |  | - Context      |  | - Human-in-the |  |   Semantic        |
| - Cost/Latency |  |   Compactor    |  |   Loop Queue   |  | - Knowledge Base  |
+--------+-------+  +-------+--------+  +-------+--------+  +------+------------+
         |                  |                   |                  |
+--------+------------------+-------------------+------------------+------------+
|                             EXECUTION & VERIFICATION                          |
|                                                                               |
|  +---------------------------+             +-------------------------------+  |
|  |     TOOL REGISTRY         |             |      VERIFICATION ENGINE      |  |
|  |  - Standard Tools         |             |   - Unit/Integration Tests    |  |
|  |  - MCP Adapter            |             |   - System Health Checks      |  |
|  |  - OS / CLI Adapters      |             |   - Deterministic Assertions  |  |
|  +-------------+-------------+             +---------------+---------------+  |
|                |                                           |                  |
|  +-------------v-------------------------------------------v---------------+  |
|  |                          ISOLATED SANDBOX                               |  |
|  |  - Ephemeral Workspace      - Resource Limits       - FS Scoping        |  |
|  +-------------------------------------------------------------------------+  |
+---------------------------------------+---------------------------------------+
                                        |
+---------------------------------------v---------------------------------------+
|                        AUDIT & OBSERVABILITY SUBSYSTEM                        |
|  - Cryptographic Audit Trail    - OpenTelemetry / Structured Logs             |
|  - Emergency Containment Tap    - Cost & Token Accounting                     |
+-------------------------------------------------------------------------------+
```

---

## 2. Subsystem Definitions & Contracts

### 2.1 Aurix Core Engine
- **Purpose**: The central coordinator and event orchestrator.
- **Responsibilities**:
  - Ingests high-level human goals.
  - Maintains conversation and task sessions.
  - Spawns Task Graphs (DAGs) and tracks subtask states (`PENDING`, `RUNNING`, `WAITING_APPROVAL`, `VERIFYING`, `COMPLETED`, `FAILED`).
  - Dispatches events across internal pub/sub queues.

### 2.2 Model Abstraction & Router (`model_router`)
- **Purpose**: Decouples Aurix from any specific foundation model provider.
- **Key Features**:
  - Standardized interface (`BaseModelProvider`) supporting completions, tool calling, and streaming.
  - Capability-based routing:
    - `REASONING`: Deep analytical thinking and planning (e.g., Claude 3.7 Sonnet / o3-mini).
    - `CODE_GENERATION`: Syntax, refactoring, and test writing (e.g., Claude 3.5 Sonnet / DeepSeek-Coder).
    - `FAST_INFERENCE`: Triage, classification, and summarization (e.g., Gemini 2.5 Flash / GPT-4o-mini).
    - `OFFLINE_LOCAL`: Air-gapped fallback (Ollama, vLLM).
  - Built-in token, latency, and cost telemetry.

### 2.3 Agent Runtime & Agent Factory (`agent_runtime`, `agent_factory`)
- **Purpose**: Lifecycle manager and generator for autonomous workers.
- **Agent Lifecycle**:
  ```
  CREATED -> INITIALIZED -> PROPOSED_ACTION -> SECURITY_CHECK ->
  EXECUTING_TOOL -> VERIFYING_RESULT -> UPDATING_MEMORY -> TERMINATED
  ```
- **Agent Factory**: Reads task specifications, resolves needed tools/memory scopes, requests least-privilege permission grants, and instantiates configured specialized agents.

### 2.4 Tool Registry & Sandbox (`tools`, `sandbox`)
- **Purpose**: Safe, validated tool exposure.
- **Rules**:
  - Tools are registered as strongly-typed schemas (Pydantic models in Python).
  - Every tool call requires explicit arguments validation.
  - Tool execution occurs within a configured **Sandbox** (local scoped filesystem, virtualenv, or container).
  - Direct shell access is strictly isolated to approved working directories with process timeouts and resource limits.

### 2.5 Policy Engine & Agent Firewall (`permissions`, `security`)
- **Purpose**: Non-bypassable deterministic security interceptor.
- **Mechanisms**:
  - Intercepts every tool invocation *before* reaching the tool implementation.
  - Evaluates action risk tier: `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`.
  - Blocks forbidden actions outright.
  - Elevates `HIGH` and `CRITICAL` actions to the Human Approval Queue.
  - Enforces time-bound, scope-bound tokens for agents.

### 2.6 Verification Engine (`verification`)
- **Purpose**: Ensures empirical reality matches agent expectation.
- **Verification Primitives**:
  - `CodeVerification`: Runs linter, type-checker, and automated tests (`pytest`, `npm test`).
  - `FileVerification`: Validates existence, permissions, hash, and non-empty size.
  - `NetworkVerification`: Verifies HTTP status codes, latency thresholds, and API response contracts.
  - `ProcessVerification`: Verifies clean exit codes (`0`) and stderr silence.

### 2.7 Multi-Tier Memory Engine (`memory`)
- **Memory Scopes**:
  - **Ephemeral (Task)**: In-memory working scratchpad; discarded upon task completion.
  - **Session**: Retains conversational context across task steps.
  - **Agent Private**: Scoped solely to a specific agent's episodic knowledge.
  - **Semantic / Knowledge**: Vector-indexed project documentation, schemas, and historical solutions.
  - **Audit Memory**: Immutable record of actions, decisions, and system logs.

### 2.8 Observability & Emergency Containment (`observability`)
- **Structured Logs**: JSON logs with trace ID, session ID, agent ID, and risk level.
- **Telemetry**: Token usage, cost per goal, tool failure rates, latency per step.
- **Emergency Containment**: Real-time interrupt vector allowing instant shutdown, tool blacklisting, and agent quarantine.

---

## 3. Standard Data Contracts (JSON / Pydantic Schemas)

### 3.1 Goal & Task Contract
```json
{
  "goal_id": "goal-982f1b4a",
  "user_id": "user-founder-01",
  "intent": "Analyze bug in user auth and create verified PR",
  "created_at": "2026-09-20T22:45:00Z",
  "tasks": [
    {
      "task_id": "task-01",
      "parent_task_id": null,
      "title": "Inspect repository and reproduce failing test",
      "assigned_agent": "BugHunterAgent",
      "status": "RUNNING",
      "risk_tier": "LOW",
      "dependencies": []
    }
  ]
}
```

### 3.2 Tool Invocation & Security Interception Contract
```json
{
  "invocation_id": "inv-0012f4",
  "agent_id": "agent-code-01",
  "tool_name": "git_commit_and_push",
  "parameters": {
    "branch": "fix/auth-leak",
    "message": "fix: prevent token leak in headers"
  },
  "risk_classification": "HIGH",
  "requires_approval": true,
  "approval_status": "PENDING_USER_CONFIRMATION"
}
```

### 3.3 Verification Result Contract
```json
{
  "verification_id": "ver-77a8b",
  "task_id": "task-01",
  "verifier": "pytest_test_runner",
  "status": "PASSED",
  "details": {
    "tests_run": 14,
    "tests_passed": 14,
    "failures": 0,
    "coverage_pct": 94.2
  },
  "timestamp": "2026-09-20T22:46:12Z"
}
```
