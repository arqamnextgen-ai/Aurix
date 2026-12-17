# AURIX MILESTONE 5: DYNAMIC AGENT FACTORY & SKILL FACTORY

> **Dynamic Agent & Skill Synthesis**: Declarative YAML Skill compilation with parameter schemas, end-to-end dynamic agent synthesis, pre-deployment sandboxed evaluation benchmarking, versioned agent catalog with promotional gating, and instant rollback.

---

## 1. Overview & Dynamic Architecture

Milestone 5 enables Aurix to **generate, benchmark, version, and deploy customized specialized agents and skills at runtime**:

```
                       ┌─────────────────────────┐
                       │   Tailored Role Demand  │
                       └────────────┬────────────┘
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │                     SKILL FACTORY                      │
       │  • Declarative YAML / JSON Skill Manifests             │
       │  • Input Parameter Schemas & Pre-Execution Validators   │
       │  • Composable Tool & Instruction Bindings              │
       └────────────────────────────┬───────────────────────────┘
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │                DYNAMIC AGENT GENERATOR                 │
       │  • AgentSpec Formulation & Least-Privilege Tools       │
       │  • Prompt & Skill Instruction Synthesis                │
       └────────────────────────────┬───────────────────────────┘
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │             SANDBOXED AGENT EVALUATOR                  │
       │  • Benchmark Test Cases & Goal Completion Rates        │
       │  • Security Invariant Checks (Zero Forbidden Tokens)   │
       │  • Promotion Gating (Threshold >= 80%, 0 Violations)   │
       └────────────────────────────┬───────────────────────────┘
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │               VERSIONED AGENT REGISTRY                 │
       │  • Lifecycle: EXPERIMENTAL -> TESTED -> PROMOTED       │
       │  • Active Version Indexing                             │
       │  • Instant Emergency Rollback to Prior Versions        │
       └────────────────────────────────────────────────────────┘
```

---

## 2. Key Subsystems Implemented

### 2.1 Skill Factory & Compiler (`aurix.agent_factory.skill_factory`)
- **`SkillDefinition`**: Declarative manifest containing `name`, `version`, `required_tools`, typed `parameters`, `instructions`, and `validation_criteria`.
- **`ExecutableSkill`**: Validates input arguments against schemas and formats instructions into runtime prompt contexts.
- **`SkillFactory`**: Parses and compiles skills from YAML strings or dictionaries, maintaining a searchable registry.

### 2.2 Versioned Agent Registry (`aurix.agent_factory.registry`)
- **`VersionedAgentRecord`**: Tracks each role, version string, `AgentSpec`, attached skills, evaluation score, and creation timestamp.
- **`AgentLifecycleStatus`**: `EXPERIMENTAL`, `TESTED`, `PROMOTED`, `DEPRECATED`.
- **Zero-Downtime Rollback**: `rollback(role_name, target_version)` instantly points active traffic back to prior verified versions if regressions emerge.

### 2.3 Sandboxed Agent Evaluator (`aurix.agent_factory.evaluator`)
- **`BenchmarkTestCase`**: Standardized evaluation scenarios testing prompt responsiveness, required keywords, and forbidden execution tokens (`eval`, `exec`, `rm -rf`).
- **`AgentEvaluator`**: Gates promotion: candidate agents must achieve $\ge 80\%$ pass rate and strictly 0 security violations to be marked `PROMOTED`.

### 2.4 Dynamic Agent Generator (`aurix.agent_factory.generator`)
- **`DynamicAgentGenerator`**: Automated end-to-end synthesizer taking a role name, purpose, least-privilege tools, and skills, generating the agent, evaluating it in the sandbox harness, and cataloging it into the registry.

---

## 3. Automated Verification

- **75 Automated Tests Passing** (`pytest -v`):
  - `tests/unit/test_skill_factory.py` (YAML compilation, parameter validation, registry retrieval)
  - `tests/unit/test_agent_registry.py` (Version cataloging, promotions, rollbacks)
  - `tests/unit/test_agent_evaluator.py` (Approval of compliant agents, rejection of rogue/unsafe code)
  - `tests/unit/test_dynamic_agent_generator.py` (End-to-end synthesis, evaluation, and registration)
  - `tests/integration/test_m5_dynamic_agent_and_skills.py` (Full lifecycle: YAML skill compilation $\rightarrow$ agent synthesis $\rightarrow$ sandbox evaluation $\rightarrow$ goal execution $\rightarrow$ v2 upgrade $\rightarrow$ rollback)
  - All 68 previous tests for M0, M1, M2, M3, and M4 remain 100% green.

- **Live End-to-End Demo**:
  ```bash
  python scripts/demo_milestone5.py
  ```
