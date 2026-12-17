# AURIX AGENT ARCHITECTURE & AGENT FACTORY

> Agent Runtime, Lifecycle State Machine, Agent Factory, and Isolation Boundaries.

---

## 1. The Core Agent Paradigm

In Aurix, an **Agent** is not an open-ended conversational persona. An agent is a **bounded, purpose-built autonomous worker** with:
1. **A Designated Role & Objective**: Clearly articulated scope and success criteria.
2. **A Scoped Permission Profile**: Minimum necessary tool capabilities and file system access.
3. **An Assigned Model Configuration**: Optimized foundation model pairing (reasoning, code, or speed).
4. **Isolated Memory Quota**: Private working memory that cannot be snooped by other agents.
5. **A Deterministic Execution Loop**: Bounded iteration count, timeout, and verification requirement.

---

## 2. Agent Taxonomy

Aurix categorizes agents across functional domains:

```
                          AURIX AGENT HIERARCHY
                                    │
       ┌────────────────────────────┼────────────────────────────┐
       ▼                            ▼                            ▼
[DEVELOPMENT AGENTS]         [RESEARCH & ANALYSIS]       [OPERATIONS & CONTROL]
- Code Agent                 - Research Agent            - DevOps Agent
- Bug Hunter Agent           - Doc Synthesis Agent       - Security Agent
- Verification Agent         - Technology Radar Agent    - Computer/OS Agent
- Refactoring Agent          - Evaluation Agent          - Monitoring Agent
```

### Initial MVP Agents
For the foundational MVP, Aurix implements three core agents:
- **`CodeAgent`**: Analyzes code structure, implements proposed diffs, writes unit tests.
- **`BugHunterAgent`**: Proactively inspects codebases, identifies syntax/runtime/security defects, isolates root causes, and designs reproducible test cases.
- **`ResearchAgent`**: Reads local documentation, parses specifications, summarizes libraries and dependencies.

---

## 3. The Agent Lifecycle State Machine

Every agent in Aurix transitions through a rigorous, observable state machine:

```
[CREATED]
    │
    ▼
[INITIALIZING] ─── (Allocates memory, loads tool schemas, sets permissions)
    │
    ▼
[THINKING] ◄─────────────────────────────────────────────┐
    │                                                    │
    ▼                                                    │
[PROPOSING_ACTION]                                       │
    │                                                    │
    ▼                                                    │
[SECURITY_GATE] ── (Policy check & risk evaluation)      │ (Iterative
    │                                                    │  Refinement)
    ├──► [WAITING_APPROVAL] ── (Human sign-off)          │
    │            │                                       │
    ▼            ▼ (Approved)                            │
[EXECUTING_TOOL]                                         │
    │                                                    │
    ▼                                                    │
[VERIFYING] ── (Empirical verification check)            │
    │                                                    │
    ├──► [PASS] ─────────────────────────────────────────┤
    │                                                    │
    └──► [FAIL] ──► [RETRY_PLAN] ────────────────────────┘
                    │ (Exceeded max attempts)
                    ▼
               [FAILED]
                    │
                    ▼
               [TERMINATED] ◄── [COMPLETED]
```

---

## 4. The Agent Factory

The **Agent Factory** is Aurix's meta-system for dynamically synthesizing specialized agents tailored to specific user goals without manual boilerplate.

### Factory Flow:
```
USER GOAL
    │
    ▼
GOAL PARSER & ANALYZER
    │
    ▼
TASK DECOMPOSITION (DAG)
    │
    ▼
CAPABILITY & SKILL RESOLVER
    │
    ▼
LEAST-PRIVILEGE PERMISSION SPECIFICATION
    │
    ▼
AGENT SPECIFICATION (AgentSpec)
    │
    ▼
DETERMINISTIC SECURITY APPROVAL (Factory Gate)
    │
    ▼
INSTANTIATION IN RUNTIME SANDBOX
```

### The `AgentSpec` Contract
```python
from pydantic import BaseModel, Field
from typing import List, Optional

class AgentSpec(BaseModel):
    agent_id: str
    role_name: str
    purpose: str
    model_capability: str = "CODE_GENERATION"  # REASONING, FAST, CODE
    allowed_tools: List[str] = Field(default_factory=list)
    max_iterations: int = 15
    timeout_seconds: int = 300
    working_directory: str
    read_only: bool = False
    requires_verification: bool = True
    memory_retention_policy: str = "EPHEMERAL"  # EPHEMERAL, SESSION, PERSISTENT
```

> **Factory Golden Rule**: The Agent Factory **never** grants blanket wildcard permissions (`*`). Every tool must be explicitly enumerated, and high-risk tools remain subject to human approval regardless of factory generation.

---

## 5. Agent Memory Isolation

To prevent prompt contamination, memory snooping, and cross-agent hallucination:
1. **Private Working Scratchpad**: Each agent instance receives an ephemeral in-memory state dictionary that is isolated and inaccessible to peer agents.
2. **Context Compaction**: When conversational history reaches 75% of the model's context window, Aurix executes an automated summarization step to preserve tokens while retaining critical task state.
3. **Shared Knowledge Bus**: Cross-agent communication occurs only via explicit, audited messages or structured outputs deposited into the central Task Graph.
