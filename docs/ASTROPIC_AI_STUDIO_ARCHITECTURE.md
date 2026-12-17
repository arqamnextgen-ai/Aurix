# ASTROPIC AI STUDIO: System Architecture Specification

> **Product**: ASTROPIC AI STUDIO  
> **Parent Ecosystem**: ASTROPIC (integrated within the AURIX foundation infrastructure)  
> **Positioning**: Your Complete AI Development Workspace — From AI Experiments to Real Applications  
> **Document Version**: 1.0.0 (Production Blueprint)

---

## 1. Executive Summary & Product Vision

ASTROPIC AI STUDIO is an enterprise-grade AI development workspace engineered for developers, researchers, startups, and engineering teams to design, evaluate, and operationalize intelligence workflows. Rather than functioning as a disparate assembly of prompt tools, ASTROPIC AI STUDIO unifies foundation model exploration, prompt template engineering, side-by-side comparison, autonomous agent DAG synthesis, multimodal generation, dataset quality auditing, automated test evaluation, and sandboxed full-stack application prototyping into a single cohesive development environment.

```
+-----------------------------------------------------------------------------------------+
|                                  ASTROPIC AI STUDIO                                    |
|                       "From AI Experiments to Real Applications"                        |
+-----------------------------------------------------------------------------------------+
|  Editorial Luxury UX | Bodoni Moda / Tenor Sans | Soft Warm Ivory (#fbfbf9)            |
+-----------------------------------------------------------------------------------------+
|                                    STUDIO WORKFLOWS                                     |
|  [Playground]   [Prompt Lab]   [Model Comparison]   [Chatbot Builder]   [Agent DAGs]   |
|  [Multimodal]   [App Builder]  [Dataset Lab]        [Evaluation Lab]    [API Explorer] |
+-----------------------------------------------------------------------------------------+
|                              PERSISTENCE & RUNTIME LAYERS                               |
|  - Unified Model Router (Capability-based routing, auto-sampling, token accounting)     |
|  - Sandboxed Code Executor (Python, JavaScript, strict timeout, stdout/stderr capture)  |
|  - Visual DAG Execution Engine (Input, Model, Tool, Condition, Approval, Verification)  |
|  - Project Persistence Store (JSON/Local storage, version history, rollback snapshots)   |
+-----------------------------------------------------------------------------------------+
|                              FOUNDATION INFRASTRUCTURE                                  |
|  11 Registered Model Families: ORIGIN, NOVA, QUANTA, SPECTRA, VECTOR, GENESIS,         |
|                                SYNAPSE, ENTROPY, EPOCH, APEX, NEUROLEARN                |
+-----------------------------------------------------------------------------------------+
```

---

## 2. Core Architectural Pillars

### 2.1 Workspace Shell & Navigation Architecture
- **Left Sidebar**: 260px dockable navigation providing immediate access to functional modules (Playground, Prompt Lab, Model Comparison, Model Explorer, Chatbot Builder, Agent Builder, Multimodal Studio, App Builder, Dataset Lab, Evaluation Lab, API Explorer, Deployments, Documentation, and Settings).
- **Top Status & Control Bar**: Real-time project name with inline rename, save status indicator ("All changes saved locally & cloud"), global model selector (all 11 registered models), environment switcher (Development, Staging, Production), latency and token accounting HUD, and quick portal toggle.
- **Dynamic Main Stage**: Adaptive multi-column workspace tailored to each workflow, with responsive breakpoint collapse and accessible keyboard navigation.

### 2.2 Model Routing & Inference Subsystem
ASTROPIC AI STUDIO connects directly to the underlying `ModelRouter` and `UnifiedModelRegistry`:
- **OpenAI-Compatible Drop-In Endpoints**: `/v1/chat/completions`, `/v1/models`, `/v1/api-keys`.
- **Specialized Studio Endpoints**:
  - `POST /api/studio/prompt/run`: Parameterized prompt execution with variable interpolation, token accounting, and measured latency.
  - `POST /api/studio/compare`: Side-by-side concurrent inference across multiple foundation models.
  - `POST /api/studio/agent/run`: Visual DAG execution engine evaluating nodes step-by-step.
  - `POST /api/studio/code/execute`: Sandboxed code execution with resource bounds.

---

## 3. Component Deep Dive

### 3.1 AI Playground
- **Parameter Controls**: Temperature (0.0–2.0), Max Output Tokens (128–8192), Top-P (0.1–1.0), Stop Sequences, and Structured JSON Output schema enforcement.
- **Execution Lifecycle**: Transmits prompts to live model providers or local deterministic fallback engines, capturing microsecond latency profiles and exact token tallies without fabricating benchmarks.

### 3.2 Prompt Lab
- **Variable Template Engine**: Supports `{{variable_name}}` syntax with dynamic variable input matrices.
- **Version Control & Snapshots**: Immutable snapshot creation (`v1`, `v2`, `v3`) with side-by-side diffing, historical rollback, and exportable code generators for Python, TypeScript, and cURL.

### 3.3 Model Comparison Lab
- **Parallel Dispatch**: Broadcasts identical prompt and sampling parameters across 2 to 4 eligible models simultaneously.
- **Differential Metrics**: Measures execution duration, input/output tokens, estimated operational cost, and enables side-by-side human review.

### 3.4 Visual Agent Builder & Workflow DAG Engine
- **Node Taxonomy**:
  1. `InputNode`: Ingests initial human or event payload.
  2. `ModelNode`: Dispatches prompt to assigned foundation model.
  3. `ToolNode`: Invokes registered tools (`calculator`, `python_runner`, `web_search`, `doc_generator`).
  4. `ConditionNode`: Branching logic evaluation based on payload state.
  5. `RetrievalNode`: Context injection from verified RAG documents.
  6. `TransformNode`: Data formatting, summarization, or schema normalization.
  7. `HumanApprovalNode`: Mandatory human sign-off gate before high-risk actions.
  8. `VerificationNode`: Assertion checking and output invariant validation.
  9. `OutputNode`: Final artifact compilation.
- **Execution Mode**: Topological sort traversal with per-step trace logging and error recovery.

### 3.5 App Builder & Sandboxed Code Execution
- **Multi-File Project Synthesis**: Generates clean, accessible HTML5, CSS3, and JavaScript application prototypes based on natural language briefs.
- **Isolated Iframe Sandbox**: Executes synthesized applications within isolated iframe boundaries (`sandbox="allow-scripts"`), preventing unrestricted DOM access or credential leakage.

### 3.6 Dataset Lab & Evaluation Lab
- **Dataset Analysis**: Detects schema types, row counts, duplicate rows via content hashing, and missing value tallies; generates deterministic 80/20 train/test splits.
- **Automated Evaluations**: Executes benchmark suites against configured models, validating string containment, exact matches, regex rules, or schema conformity with automated accuracy percentages.

---

## 4. Architectural Invariants
1. **Zero Fabrication**: Metrics, latencies, tokens, and model capabilities reflect actual execution data or transparent simulated test profiles.
2. **Credential Isolation**: Secret keys and provider credentials are never embedded in frontend client bundles; all calls route through authenticated backend gateways.
3. **Ecosystem Compatibility**: Coexists harmoniously with existing AURIX services, endpoints, and data stores without breaking legacy contracts.
