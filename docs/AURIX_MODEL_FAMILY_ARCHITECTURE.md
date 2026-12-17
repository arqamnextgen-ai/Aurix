# AURIX Model Family Architecture

## Executive Overview
The AURIX AI ecosystem is structured into eleven specialized, purpose-built model families, establishing a strict decoupling between:
$$\text{MODEL FAMILY} \longrightarrow \text{MODEL GENERATION} \longrightarrow \text{MODEL VARIANT} \longrightarrow \text{CAPABILITY PROFILE} \longrightarrow \text{SUBSCRIPTION ENTITLEMENTS}$$

Rather than conflating model families with commercial tiers or generic foundation providers, each AURIX model family has a distinct cognitive architecture, parameter scale, operational target, context window, and capability boundary.

---

## The 11 Core AURIX Model Families

### 1. AURIX ORIGIN
* **Purpose:** General-purpose intelligence, natural conversational dialogue, and the default accessible entry point.
* **Target Workflows:** Everyday conversation, general question answering, summarization, document analysis, writing, basic coding, and educational assistance.
* **Implementation State:** **STABLE (Production Ready)**
* **Local Fallback:** Runs fully locally via [`aurix/models/providers/local_assistant.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/providers/local_assistant.py) and [`aurix/models/cognitive_engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/cognitive_engine.py). Zero external cloud dependencies required.
* **Generations:**
  * `aurix.origin.1.0` (70B, Balanced, Stable, Included in FREE/ALL)
  * `aurix.origin.2.0` (70B-v2, 256k Long Context, Public Preview)
* **Milestone Anchor:** **M0 (Cognitive Core Foundation)**

---

### 2. AURIX NOVA
* **Purpose:** Ultra-fast, low-latency edge inference and real-time streaming.
* **Target Workflows:** Sub-15ms streaming autocomplete, real-time voice activity detection (VAD), live edge translation, and rapid command routing.
* **Implementation State:** **STABLE**
* **Inference Profile:** 12.5ms average latency profile, 7B parameter scale, FP16/INT4 quantization.
* **Generations:**
  * `aurix.nova.1.0` (7B, Fast Edge, Stable, PLUS+)
* **Milestone Anchor:** **M12 (Real-Time Edge Telemetry)**

---

### 3. AURIX QUANTA
* **Purpose:** Formal mathematics, logic, causal inference, and verification-oriented problem-solving.
* **Target Workflows:** Symbolic proofs, multi-step deductive reasoning, matrix computation, Lean4 formal verification, and constraint solving.
* **Implementation State:** **STABLE**
* **Reasoning Profile:** Deductive causal engine backed by [`aurix/reasoning/problem_solver.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/reasoning/problem_solver.py) and 32B formal logic weights.
* **Generations:**
  * `aurix.quanta.1.0` (32B, Reasoning, Stable, PRO+)
* **Milestone Anchor:** **M37 & M40 (Formal Verification & Causal Engine)**

---

### 4. AURIX SPECTRA
* **Purpose:** High-resolution multimodal vision, diagrammatic comprehension, and screen coordinate grounding.
* **Target Workflows:** Technical blueprint parsing, chart extraction, UI bounding box coordinate detection, multi-frame video analysis, and document OCR.
* **Implementation State:** **STABLE**
* **Modality Support:** Images, video frames, PDF visual renders, coordinate tensors.
* **Generations:**
  * `aurix.spectra.1.0` (32B-Vision, Multimodal Vision, Stable, PRO+)
* **Milestone Anchor:** **M18 (Multimodal Grounding & Visual Ingestion)**

---

### 5. AURIX VECTOR
* **Purpose:** Autonomous software engineering, AST transforms, repository analysis, and bug remediation.
* **Target Workflows:** Multi-file codebase refactoring, AST parsing, automated test generation, Git commit/diff patch generation, and vulnerability analysis.
* **Implementation State:** **STABLE**
* **Tool Bindings:** Sandboxed execution via [`aurix/immunity/container_sandbox.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/immunity/container_sandbox.py), Git CLI, and AST transformation engines.
* **Generations:**
  * `aurix.vector.1.0` (32B, Coding, Stable, PRO+)
* **Milestone Anchor:** **M1 & M35 (Automated Code Architecture & Repository Analysis)**

---

### 6. AURIX GENESIS
* **Purpose:** Dynamic agent factory, autonomous role prompt compilation, and task DAG construction.
* **Target Workflows:** Decomposing complex user goals into acyclic task DAGs, provisioning specialized agent roles, binding least-privilege tools, and managing agent lifecycles.
* **Implementation State:** **STABLE**
* **Integration Module:** [`aurix/agent_factory/factory.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/agent_factory/factory.py).
* **Generations:**
  * `aurix.genesis.1.0` (14B, Agentic, Stable, PRO+)
* **Milestone Anchor:** **M24 (Dynamic Agent Factory)**

---

### 7. AURIX SYNAPSE
* **Purpose:** Planetary swarm consensus, cross-agent message routing, and deadlock resolution.
* **Target Workflows:** Orchestrating fleets of micro-agents, Byzantine consensus verification, peer-to-peer message routing, and distributed state coordination.
* **Implementation State:** **STABLE**
* **Consensus Engines:** Raft, Byzantine fault tolerance, and P2P gossip mesh via [`aurix/globalswarm/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/globalswarm/).
* **Generations:**
  * `aurix.synapse.1.0` (8B, Swarm Consensus, Stable, ULTRA+)
* **Milestone Anchor:** **M47 (Planetary Swarm Consensus)**

---

### 8. AURIX ENTROPY
* **Purpose:** Complex-systems analysis, scientific discovery, and hypothesis formulation.
* **Target Workflows:** Deep literature meta-analysis (arXiv/PubMed), hypothesis generation, simulation planning, and molecular/cellular dynamics evaluation.
* **Implementation State:** **STABLE**
* **Scientific Tools:** Integrated with SciLab simulator ([`aurix/scilab/lab_simulator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/scilab/lab_simulator.py)).
* **Generations:**
  * `aurix.entropy.1.0` (32B, Scientific Research, Stable, ULTRA+)
* **Milestone Anchor:** **M42 (Scientific Discovery & Simulation Engine)**

---

### 9. AURIX EPOCH
* **Purpose:** Major ecosystem milestone designation & lifelong episodic memory compression.
* **Target Workflows:** Indexing 1,000,000 token context windows without loss of precision, compressing enterprise documentation corpuses, and lifelong memory recall.
* **Implementation State:** **STABLE**
* **Context Capacity:** 1,000,000 tokens natively supported.
* **Generations:**
  * `aurix.epoch.1.0` (14B-LongCtx, 1M Context, Stable, ULTRA+)
* **Milestone Anchor:** **M45 (Episodic Memory & Long-Context Compression)**

---

### 10. AURIX APEX
* **Purpose:** Flagship frontier generalist cognitive master and cross-domain ensemble.
* **Target Workflows:** Highest-complexity multi-domain problems combining formal logic, full-stack software synthesis, visual grounding, and autonomous multi-agent leadership.
* **Implementation State:** **STABLE (Hybrid Ensemble)**
* **Architecture:** Ensemble master orchestrating local specialized models with frontier cloud bridges (when configured).
* **Generations:**
  * `aurix.apex.1.0` (Frontier-Ensemble, 256k Context, Stable, ULTRA PRO / ENTERPRISE)
* **Milestone Anchor:** **M49 (Frontier Master Cognitive Engine)**

---

### 11. AURIX NEUROLEARN
* **Purpose:** Data-efficient meta-learning, few-shot prompt adaptation, and offline distillation.
* **Target Workflows:** Few-shot knowledge consolidation, active learning from user corrections, LoRA adapter switching ([`aurix/models/lora_switcher.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/lora_switcher.py)), and offline teacher-student distillation ([`aurix/models/distillation_harness.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/distillation_harness.py)).
* **Implementation State:** **EXPERIMENTAL (Active Research Subsystem)**
* **Access Governance:** Restricted to RESEARCH / LAB tier and approved academic institutions.
* **Generations:**
  * `aurix.neurolearn.1.0` (Research-Harness, Experimental, RESEARCH_LAB)
* **Milestone Anchor:** **M44 (NeuroLearn Continuous Adaptation & Distillation)**

---

## Architectural Separation of Concerns

```
+--------------------------------------------------------------------------------+
|                                 USER REQUEST                                   |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
|                        AUTHENTICATION & IDENTITY LAYER                         |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
|                SERVER-SIDE SUBSCRIPTION & ENTITLEMENT ENGINE                   |
|                (Checks User Tier: FREE, PLUS, PRO, ULTRA...)                   |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
|                     CAPABILITY CLASSIFIER & AUTO ROUTER                        |
|                     (aurix.models.router.ModelRouter)                          |
+--------------------------------------------------------------------------------+
                                       |
                   +-------------------+-------------------+
                   |                                       |
                   v                                       v
         [Direct Model Picked]                    [Auto Mode Selected]
                   |                                       |
                   +-------------------+-------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
|                           UNIFIED MODEL REGISTRY                               |
|       (ORIGIN, NOVA, QUANTA, SPECTRA, VECTOR, GENESIS, SYNAPSE...)             |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
|                ZERO-TRUST AGENT FIREWALL & EXECUTION SANDBOX                   |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
|                 VERIFIED ARTIFACT DELIVERY & USAGE ACCOUNTING                  |
+--------------------------------------------------------------------------------+
```
