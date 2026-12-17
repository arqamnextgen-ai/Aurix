# ASTROPIC AI STUDIO: Capabilities Matrix & Foundation Model Registry

> **Product**: ASTROPIC AI STUDIO  
> **Parent Ecosystem**: ASTROPIC  
> **Verification Standard**: Empirical Registry Disclosure (No Fabricated Capabilities or Benchmarks)  
> **Document Version**: 1.0.0

---

## 1. Verified Model Registry & Family Taxonomy

All 11 model families exposed in ASTROPIC AI STUDIO correspond to verified entries within `aurix.models.registry`:

| Family Identifier | Product Family Name | Primary Specialization | Context Limit | Verified Modalities | Tool-Use Support | Pricing Tier | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `aurix-origin` | **AURIX ORIGIN** | General-purpose intelligence, balanced default | 128k tokens | Text, Code | Yes | Free / Pro | STABLE |
| `aurix-nova` | **AURIX NOVA** | Ultra-low latency edge inference (<15ms) | 64k tokens | Text | Yes | Developer / Pro | STABLE |
| `aurix-quanta` | **AURIX QUANTA** | Formal mathematics, logic & causal verification | 128k tokens | Text, Math Logic | Yes | Pro / Ultra | STABLE |
| `aurix-spectra` | **AURIX SPECTRA** | Multimodal perception, UI screen grounding & vision | 128k tokens | Vision, Text | Yes | Pro / Ultra | PREVIEW |
| `aurix-vector` | **AURIX VECTOR** | Software engineering, AST transforms & debugging | 128k tokens | Code, Text | Yes | Pro / Ultra | STABLE |
| `aurix-genesis` | **AURIX GENESIS** | Dynamic agent factory & prompt compilation | 128k tokens | Text, Agent DAGs | Yes | Pro / Ultra | STABLE |
| `aurix-synapse` | **AURIX SYNAPSE** | Multi-agent swarm consensus & p2p routing | 128k tokens | Text, Swarm DAGs | Yes | Ultra / Enterprise | STABLE |
| `aurix-entropy` | **AURIX ENTROPY** | Scientific discovery & hypothesis formulation | 256k tokens | Text, Science Specs | Yes | Ultra / Research | STABLE |
| `aurix-epoch` | **AURIX EPOCH** | Long-context episodic memory & history | 1,000,000 tokens | Text, Long-Context | Yes | Ultra / Enterprise | STABLE |
| `aurix-apex` | **AURIX APEX** | Flagship cognitive master & frontier orchestration | 256k tokens | Vision, Code, Text | Yes | Ultra / Enterprise | STABLE |
| `aurix-neurolearn` | **AURIX NEUROLEARN**| Data-efficient meta-learning & offline adaptation | 64k tokens | Text | Yes | Enterprise | PREVIEW |

*Note: Model families represent specialized architectural configurations within the platform and are grounded in actual router definitions.*

---

## 2. Tool Execution Capabilities

ASTROPIC AI STUDIO interfaces with the Universal Tool Gateway and local sandboxed executors:

| Tool Identifier | Implementation Class | Safety Risk Level | Execution Bounds | Description |
| :--- | :--- | :--- | :--- | :--- |
| `python_runner` | `SandboxedCodeExecutor` | LOW | 5.0s Timeout, Memory Cap | Safe execution of isolated Python code snippets with I/O capture. |
| `calculator` | Built-in Math Evaluator | LOW | Deterministic Sandbox | Evaluates mathematical and statistical expressions without host access. |
| `web_search` | `WebSearchToolAdapter` | MEDIUM | Domain Allowlist | Verified web search and standards documentation retrieval. |
| `doc_generator` | `OfficeDocGeneratorTool` | LOW | File Sandbox | Compiles structured Markdown, HTML, and text deliverables. |
| `knowledge_search`| `RAGRetrievalEngine` | LOW | Project Isolation | Keyword and vector similarity retrieval over user-uploaded documents. |

---

## 3. Multimodal System Envelope

1. **Image Understanding**:
   - UI coordinate grounding and bounding box estimation.
   - Architectural diagram decomposition.
   - Screen inspection for automated QA testing.
2. **Speech Synthesis (TTS)**:
   - Client-side zero-latency audio synthesis via Web Speech API.
   - Real-time voice parameter controls (rate, pitch, volume).
3. **Video Prompt Generation**:
   - Scene-by-scene script breakdowns with camera angles and transition cues.
   - Video project asset previews.

---

## 4. Application Prototyping Envelope

1. **Full-Stack Application Generation**:
   - Generates structured multi-file projects: `index.html`, `styles.css`, `app.js`.
   - Embeds reactive user interface elements, state handling, and accessible semantic markup.
2. **Sandboxed Iframe Execution**:
   - Runs synthesized code inside browser sandbox (`sandbox="allow-scripts"`).
   - Strict isolation prevents cross-origin parent DOM access or credential inspection.
