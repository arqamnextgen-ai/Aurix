# AURIX MILESTONE 1: AUTONOMOUS CODEBASE BUG REMEDIATION

> **The "Killer Workflow"**: Autonomous multi-agent defect diagnosis, empirical reproduction, regression test synthesis, surgical fix generation, empirical verification, and Git branch preparation.

---

## 1. Overview & Workflow Topology

Milestone 1 introduces Aurix's first end-to-end autonomous engineering capability. Given an authorized repository and a goal, Aurix orchestrates specialized agents across an explicit Directed Acyclic Graph (`TaskDAG`):

```
                       USER GOAL
                           │
                           ▼
                  [GOAL PLANNER (DAG)]
                           │
    ┌──────────────────────┴──────────────────────┐
    ▼                                             ▼
[Step 1: Repo Analysis]                  [Step 2: Baseline Tests]
(ResearchAgent + RepoAnalyzer)           (CodeAgent + TestVerifier)
    │                                             │
    └──────────────────────┬──────────────────────┘
                           ▼
               [Step 3: Defect Detection]
               (BugHunterAgent Investigation)
                           │
                           ▼
               [Step 4: Empirical Reproduction]
               (BugHunter runs reproduction script)
               * Must FAIL to confirm defect *
                           │
                           ▼
               [Step 5: Regression Test Gen]
               (CodeAgent writes permanent test)
                           │
                           ▼
               [Step 6: Surgical Fix Gen]
               (CodeAgent applies minimal patch)
                           │
                           ▼
               [Step 7: Empirical Verification]
               (TestSuiteVerifier runs tests in sandbox)
               * Retries with feedback if failed (max 3) *
                           │
                           ▼
               [Step 8: Git Branch & Commit]
               (GitTools creates branch + staged commit)
                           │
                           ▼
               [Step 9: PR-Ready Summary]
               (READY_FOR_HUMAN_REVIEW report)
```

---

## 2. Key Subsystem Specifications

### 2.1 Repository Analyzer (`aurix.core.repo_analyzer`)
- Inspects repository structure without hardcoding file paths.
- Detects languages (`Python`, `JavaScript/TypeScript`), frameworks (`FastAPI`, `Flask`, `pytest`), package managers (`pip`, `setuptools`, `npm`), configuration files, and test files.
- Recommends the optimal test execution command (e.g., `python -m pytest`).

### 2.2 Bug Hunter Agent & Empirical Reproduction (`aurix.agents.bug_hunter`)
- **Structured Schema**: Produces `BugReport` with:
  `bug_id`, `title`, `severity`, `confidence`, `affected_files`, `affected_functions`, `evidence`, `reproduction_strategy`, `probable_root_cause`, `suggested_fix`, and `status`.
- **Reproduction Principle**: A bug is never confirmed without empirical proof. The agent synthesizes reproduction code, executes it in the sandbox, and verifies that it **fails** due to the suspected defect. Only then is status transitioned to `CONFIRMED_BUG`. If it passes or crashes unrelatedly, it is marked `UNCONFIRMED`.

### 2.3 Code Agent & Surgical Fix Generation (`aurix.agents.code_agent`)
- Writes a permanent regression test into `tests/test_regression_defect.py`.
- Generates a surgical fix modifying only the defective code blocks, avoiding unnecessary file rewrites.

### 2.4 Empirical Verification & Bounded Retry Loop
- Executes `TestSuiteVerifier` inside the sandbox to verify that:
  1. The new regression test passes.
  2. All existing baseline tests pass.
- If verification fails, feeds the error output back into `CodeAgent` for a revised fix.
- Enforces `max_fix_retries = 3` to prevent infinite loops. If unverified, marks workflow as `FAILED_VERIFICATION`.

### 2.5 Git Subsystem & Security Gates (`aurix.tools.git_tools`)
- `GitStatusTool`: Inspects working tree.
- `GitBranchTool`: Creates dedicated branch `aurix/fix-<bug_id>`. Risk: `MEDIUM`.
- `GitDiffTool`: Emits unified diff.
- `GitCommitTool`: Stages and commits changes locally. Risk: `MEDIUM`.
- `GitPushTool`: Remote push is classified as `HIGH` risk and strictly blocked until human approval in `HumanApprovalQueue`.

---

## 3. Data Contracts

### 3.1 BugReport Contract
```json
{
  "bug_id": "bug-a2b7ac",
  "title": "RateLimiter Off-by-One Boundary Condition",
  "severity": "HIGH",
  "confidence": 0.9,
  "affected_files": ["rate_limiter.py"],
  "evidence": "4th request allowed when max_requests == 3",
  "reproduction_strategy": "Record 3 requests, assert 4th request returns False",
  "probable_root_cause": "Comparison operator '>' permits max_requests + 1 requests",
  "suggested_fix": "Replace '>' with '>=' in rate_limiter.py line 34",
  "status": "VERIFIED_FIX"
}
```

### 3.2 PRReadyReport Contract
```json
{
  "report_id": "pr-rev-d6d7e540",
  "status": "READY_FOR_HUMAN_REVIEW",
  "branch_name": "aurix/fix-bug-a2b7ac",
  "commit_message": "fix(bug-a2b7ac): RateLimiter Off-by-One Boundary Condition",
  "tests_executed": ["tests/test_regression_defect.py", "python -m pytest"],
  "verification_proof": {"passed": true, "returncode": 0},
  "risk_assessment": "MEDIUM"
}
```

---

## 4. Demo & Test Verification

### Running the Complete Test Suite (24 Tests)
```bash
python -m pytest -v
```
*(Tests Task DAG planning, Repo Analyzer, Bug Hunter reproduction, Git tools, bounded retry verification, and end-to-end multi-agent workflow.)*

### Running the Milestone 1 Live Offline Demo
```bash
python scripts/demo_milestone1.py
```
*(Executes all 11 phases on `demo_projects/buggy_python_app`, outputs live unified diff, verifies SHA-256 audit chain, and formats PR-ready markdown.)*
