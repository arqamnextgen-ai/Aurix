# AURIX Generation Versioning & Model Lifecycle Architecture

## 1. Lifecycle State Machine

Every model release in the AURIX ecosystem transitions strictly through verified lifecycle gates:

$$\text{RESEARCH} \longrightarrow \text{EXPERIMENTAL} \longrightarrow \text{INTERNAL\_TESTING} \longrightarrow \text{PRIVATE\_PREVIEW} \longrightarrow \text{PUBLIC\_PREVIEW} \longrightarrow \text{STABLE} \longrightarrow \text{DEPRECATED} \longrightarrow \text{RETIRED}$$

| Lifecycle Phase | Definition & Operational Scope | Permitted User Audiences | Automated Gate Requirements |
|---|---|---|---|
| **`RESEARCH`** | Pure exploratory weights, architectural hypotheses, and non-converged checkpoints. | Internal Model Research Team | Unit sanity checks, parameter initialization validation |
| **`EXPERIMENTAL`** | Feature-complete experimental models undergoing active evaluation (e.g. `aurix.neurolearn.1.0`). | `RESEARCH_LAB` tier, approved academic partners | Sandbox isolation, zero-retention verification |
| **`INTERNAL_TESTING`**| Candidate models undergoing red-teaming, prompt-injection defense, and regression testing. | Internal Quality & Security Engineers | MMLU-Pro benchmark validation, adversarial immunity probe pass |
| **`PRIVATE_PREVIEW`** | Controlled evaluation with select enterprise design partners under NDA. | Enterprise Design Partners | SLA latency audit, zero-trust cryptographic signature validation |
| **`PUBLIC_PREVIEW`**  | Publicly available opt-in release with explicit preview badges (e.g. `aurix.origin.2.0`). | `PLUS`, `PRO`, `ULTRA`, `ENTERPRISE` tiers | Automated rollback target configured, quota limits enforced |
| **`STABLE`**          | Fully supported production foundation releases with verified reliability. | Default eligible subscription tiers | 99.9% uptime SLA, latency profiles validated, zero regression |
| **`DEPRECATED`**      | Superseded generations flagged for retirement; migration path disclosed to users. | Existing sessions with deprecation warning | Fallback redirect active, automated sunset schedule published |
| **`RETIRED`**         | Decommissioned models; all incoming inference routed to designated fallback target. | Inactive (Routes to successor) | Artifacts archived, offline distillation complete |

---

## 2. Version Identifier Schema

AURIX model identifiers follow the canonical naming standard:
$$\mathbf{aurix}.\{\text{family}\}.\{\text{major}\}.\{\text{minor}\}$$

* **`family`**: One of the 11 registered families: `origin`, `nova`, `quanta`, `spectra`, `vector`, `genesis`, `synapse`, `entropy`, `epoch`, `apex`, `neurolearn`.
* **`major`**: Increments upon foundational architecture shifts (e.g. context window scaling from 128k to 1M, fundamental parameter scale shifts, new tokenizers).
* **`minor`**: Increments for non-breaking weight updates, instruction-tuning iterations, and capability refinement.

### Concrete Active Generations

| Model ID | Family | Generation | Status | Primary Specialization | Rollback Target |
|---|---|---|---|---|---|
| `aurix.origin.1.0` | `ORIGIN` | `1.0` | **`STABLE`** | Conversational Foundation & General Q&A | — |
| `aurix.origin.2.0` | `ORIGIN` | `2.0` | **`PUBLIC_PREVIEW`** | 256k Long-Context Conversational Master | `aurix.origin.1.0` |
| `aurix.nova.1.0` | `NOVA` | `1.0` | **`STABLE`** | Sub-15ms Real-Time Edge Streaming | — |
| `aurix.quanta.1.0` | `QUANTA` | `1.0` | **`STABLE`** | Formal Math, Causal Logic & Lean4 Proofs | — |
| `aurix.spectra.1.0` | `SPECTRA` | `1.0` | **`STABLE`** | Multimodal Vision & Screen Grounding | — |
| `aurix.vector.1.0` | `VECTOR` | `1.0` | **`STABLE`** | AST Code Synthesis & Multi-File Editing | — |
| `aurix.genesis.1.0` | `GENESIS` | `1.0` | **`STABLE`** | Dynamic Agent Synthesis & DAG Factory | — |
| `aurix.synapse.1.0` | `SYNAPSE` | `1.0` | **`STABLE`** | Planetary Swarm Consensus Coordination | — |
| `aurix.entropy.1.0` | `ENTROPY` | `1.0` | **`STABLE`** | Scientific Discovery & Literature Review | — |
| `aurix.epoch.1.0` | `EPOCH` | `1.0` | **`STABLE`** | 1,000,000 Token Episodic Memory | — |
| `aurix.apex.1.0` | `APEX` | `1.0` | **`STABLE`** | Flagship Multimodal Frontier Master | — |
| `aurix.neurolearn.1.0`| `NEUROLEARN` | `1.0` | **`EXPERIMENTAL`** | Meta-Learning & Few-Shot Distillation | — |

---

## 3. Rollback & Failover Strategy

To protect user continuity, every preview or major model update registers an explicit `rollback_target`:
1. **Automated Error Budget Monitoring:** If an active generation encounters an error rate $> 1.5\%$ or latency regression $> 2\times$, an administrative alert triggers.
2. **Deterministic Rollback API:** Invoking `POST /api/admin/models/lifecycle` with `action: "rollback"` atomically updates the registry, transitions the faulty version to `DEPRECATED`, and reroutes active traffic to the stable baseline without server restarts.
3. **Audit Trail Persistence:** Every transition, rollback reason, and operator identity is logged immutably in [`UnifiedModelRegistry._history`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/registry.py).
