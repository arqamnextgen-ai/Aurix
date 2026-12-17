# AURIX Capability Registry & Functional Taxonomy

## 1. Capability Classification Schema

In the AURIX platform, capabilities represent discrete, measurable cognitive functions rather than vague marketing labels. Each model generation declares its verified capabilities in its manifest.

```json
{
  "model_id": "aurix.vector.1.0",
  "capabilities": [
    "code_generation",
    "code_debugging",
    "reasoning",
    "document_generation"
  ],
  "input_modalities": ["text", "code", "git_diffs"],
  "output_modalities": ["code", "text", "git_patches"],
  "tool_support": ["git_cli", "sandbox_exec", "ast_parser", "linter_run"]
}
```

---

## 2. Taxonomy of Platform Capabilities Across the 22 Categories

### Category 1: Chat and General Intelligence
* **Core Enums:** `chat`, `reasoning`
* **Primary Family:** `ORIGIN` (`aurix.origin.1.0`, `aurix.origin.2.0`)
* **Underlying Implementation:** [`aurix/models/cognitive_engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/cognitive_engine.py) & [`aurix/models/providers/local_assistant.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/providers/local_assistant.py).
* **Capabilities:** Natural conversational turn-taking, general Q&A, context summarization, multilingual assistance, and tone adaptation.

### Category 2: Advanced Reasoning & Formal Proofs
* **Core Enums:** `math_logic`, `reasoning`, `scientific_research`
* **Primary Family:** `QUANTA` (`aurix.quanta.1.0`)
* **Underlying Implementation:** [`aurix/reasoning/problem_solver.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/reasoning/problem_solver.py).
* **Capabilities:** Formal mathematical proofs, causal inference graphs, Lean4 verification, constraint solving, and deductive reasoning.

### Category 3: Model Provider Abstraction
* **Core Enums:** `provider_type`, `hybrid`
* **Implementing Modules:** [`aurix/models/base.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/base.py), [`aurix/models/providers/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/providers/).
* **Capabilities:** Unified `ModelRequest` and `ModelResponse` protocol across local engines, Gemini API, OpenAI API, Anthropic API, and Ollama.

### Category 4: Multimodal Input & Vision
* **Core Enums:** `vision`, `audio_understanding`
* **Primary Family:** `SPECTRA` (`aurix.spectra.1.0`)
* **Implementing Modules:** [`aurix/live/vision_adapter.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/live/vision_adapter.py).
* **Capabilities:** Chart and technical schematic parsing, screen coordinate grounding, multi-frame video frame processing, and document OCR.

### Category 5: Multimodal Generation
* **Core Enums:** `image_generation`, `video_generation`, `audio_generation`
* **Primary Family:** `SPECTRA` & Multimodal Engine ([`aurix/multimodal/unified_engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/multimodal/unified_engine.py)).
* **Capabilities:** 
  * Synthetic visual assets and UI diagrams.
  * Audio synthesis & speech generation via connected providers.
  * *Honest Disclosure:* Video and music generation require external provider credentials (Runway, Sora, Suno). Unconfigured generation attempts trigger transparent provider configuration notices.

### Category 6: Files, Deliverables & Office Documents
* **Core Enums:** `document_generation`
* **Primary Family:** `ORIGIN` & `VECTOR`
* **Implementing Modules:** [`aurix/tools/office_tools.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/tools/office_tools.py), [`aurix/operational/artifact_registry.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/operational/artifact_registry.py).
* **Supported Deliverables:**
  * PDF documents (ReportLab formatting with tables & headers)
  * XLSX spreadsheets (openpyxl styled workbooks with formulas)
  * DOCX specifications (python-docx executive memos)
  * PPTX presentation decks (python-pptx styled slides)
  * CSV, JSON, Markdown, and ZIP bundles.

### Category 7: Software Engineering & Code Autopilot
* **Core Enums:** `code_generation`, `code_debugging`
* **Primary Family:** `VECTOR` (`aurix.vector.1.0`)
* **Implementing Modules:** [`aurix/immunity/container_sandbox.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/immunity/container_sandbox.py), [`aurix/appdev/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/appdev/).
* **Capabilities:** AST transformations, multi-file code editing, sandboxed unit test execution, git branch management, and vulnerability patch synthesis.

### Category 8: Dynamic Agent Factory & Swarm Orchestration
* **Core Enums:** `dynamic_agents`, `swarm_consensus`
* **Primary Families:** `GENESIS` (`aurix.genesis.1.0`), `SYNAPSE` (`aurix.synapse.1.0`)
* **Implementing Modules:** [`aurix/agent_factory/factory.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/agent_factory/factory.py), [`aurix/globalswarm/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/globalswarm/).
* **Capabilities:** Task DAG compilation, autonomous subagent spawning, Raft consensus verification, and deadlock recovery.

### Category 9: Personal Productivity & Task Automation
* **Core Enums:** `chat`, `fast_inference`
* **Primary Family:** `ORIGIN` & `NOVA`
* **Implementing Modules:** [`aurix/personal/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/personal/).
* **Capabilities:** Contextual drafting, calendar integration, meeting note synthesis, task scheduling, and local reminders.

### Category 10: Connected Applications & Plugin Ecosystem
* **Core Enums:** `tool_support`
* **Implementing Modules:** [`aurix/plugins/connector_ecosystem.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/plugins/connector_ecosystem.py).
* **Capabilities:** Plugin discovery, permission scopes, sandboxed webhook dispatch, and third-party connector management.

### Category 11: Social & Communication Automation
* **Implementing Modules:** [`aurix/tools/office_tools.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/tools/office_tools.py), Social Connector Stubs.
* **Capabilities:** Markdown drafting for social posts, content calendaring, and authenticated webhook publishing.

### Category 12: Authorized Computer & Device Control
* **Implementing Modules:** [`aurix/devices/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/devices/), [`aurix/fleet/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/fleet/).
* **Capabilities:** Authorized enrolled device telemetry (up to 15 enrolled endpoints), health monitoring, and emergency containment disconnect.

### Category 13: 3D, 4D & Temporal Simulation
* **Core Enums:** `simulation_3d`
* **Implementing Modules:** [`aurix/visualization/three_d_engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/visualization/three_d_engine.py), [`aurix/dimension/simulation_orchestrator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/dimension/simulation_orchestrator.py).
* **Capabilities:** Interactive Three.js WebGL scenes, 4D cardiac/orbital temporal simulations, and true 4D spatial tesseract projections.

### Category 14: Robotics Development Accelerator
* **Core Enums:** `robotics`
* **Implementing Modules:** [`aurix/robotics/accelerator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/robotics/accelerator.py), [`aurix/robotics/safety_governor.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/robotics/safety_governor.py).
* **Capabilities:** ROS 2 workspace analysis, kinematic trajectory verification, and safety containment checks.

### Category 15: Science, Biology & Education
* **Core Enums:** `scientific_research`
* **Implementing Modules:** [`aurix/scilab/lab_simulator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/scilab/lab_simulator.py), [`aurix/story/storybook_engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/story/storybook_engine.py).
* **Capabilities:** In-silico experiment execution, scientific paper analysis, and animated educational storybook synthesis.

### Category 16: AURIX Bio-Lingua
* **Core Enums:** `bio_lingua`
* **Implementing Modules:** [`aurix/biolingua/animal_behavior.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/biolingua/animal_behavior.py), [`aurix/biolingua/infant_vocalization.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/biolingua/infant_vocalization.py).
* **Capabilities:** Acoustic animal vocalization pattern matching, infant distress classification, and zero-retention privacy timeline enforcement.

### Category 17: Enterprise Governance & Tenancy
* **Implementing Modules:** [`aurix/enterprise/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/enterprise/).
* **Capabilities:** SAML/OIDC SSO, multi-tenant RBAC, cryptographic audit logs, and compliance reporting.

### Category 18: Legal & Public Information Research
* **Implementing Modules:** [`aurix/tools/office_tools.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/tools/office_tools.py).
* **Capabilities:** Document analysis with citation transparency, legal draft structuring, and official source lookup.

### Category 19: Security Mesh & AgentFirewall
* **Core Enums:** `safety_filtering`
* **Implementing Modules:** [`aurix/immunity/security_mesh.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/immunity/security_mesh.py), [`aurix/immunity/container_sandbox.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/immunity/container_sandbox.py).
* **Capabilities:** Zero-trust prompt injection defense, sandboxed container isolation, cryptographic patch synthesis, and emergency agent containment.

### Category 20: NeuroLearn & Meta-Learning Research
* **Core Enums:** `offline_adaptation`, `scientific_research`
* **Primary Family:** `NEUROLEARN` (`aurix.neurolearn.1.0`)
* **Implementing Modules:** [`aurix/models/lora_switcher.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/lora_switcher.py), [`aurix/models/distillation_harness.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/distillation_harness.py).
* **Capabilities:** Few-shot prompt adaptation, LoRA adapter switching, offline teacher-student distillation, and anti-forgetting benchmark suites.

### Category 21: Premium User Experience
* **Implementing Modules:** [`frontend/src/components/ChatInterface.tsx`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/frontend/src/components/ChatInterface.tsx), [`frontend/src/components/AurixLiveOverlay.tsx`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/frontend/src/components/AurixLiveOverlay.tsx).
* **Capabilities:** Natural AI conversational interface, unified model picker capsule, expandable reasoning steps, live voice/video overlays, and instant artifact downloads.

### Category 22: Observability & Operations
* **Implementing Modules:** [`aurix/observability/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/observability/), [`aurix/operational/`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/operational/).
* **Capabilities:** Real-time token accounting, latency profiling, error rate telemetry, and admin lifecycle controls.

### Category 23: Professional AI Video Studio & Multitrack AI Timeline Engine (Milestone 60)
* **Status:** Implemented (Core Multitrack Timeline & Export) / Configured (Hardware Acceleration via FFmpeg when installed)
* **Implementing Modules:**
  * Timeline Model: [`aurix/video/timeline.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/video/timeline.py)
  * Subtitles & Captions: [`aurix/video/captions.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/video/captions.py)
  * Audio Ducking & Mixing: [`aurix/video/audio_processor.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/video/audio_processor.py)
  * Prompt-to-Edit Translator: [`aurix/video/prompt_editor.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/video/prompt_editor.py)
  * Render Pipeline: [`aurix/video/engine.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/video/engine.py)
  * Interactive Workspace: [`frontend/src/components/VideoStudio.tsx`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/frontend/src/components/VideoStudio.tsx)
* **Capabilities:**
  * Multitrack timeline lanes (Video, Audio, Text, Captions, Effects).
  * Clip splitting, trimming, and reordering.
  * Natural language prompt video editing ("Cut to 30s", "9:16 Shorts", "Add Subtitles").
  * Automatic audio ducking (-14dB) during dialogue intervals.
  * Real MP4 container export with pure-Python fallback and FFmpeg hardware acceleration when present.
  * Word-level synchronized subtitle export (.srt and .vtt).

### Category 24: Universal Device Fleet & Personal AI Assistant (Milestone 59)
* **Status:** Implemented (DAG Task Planner, 15-Device Fleet, Risk Gating, Reconnect Sync)
* **Implementing Modules:**
  * Personal Agent: [`aurix/agents/personal_agent.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/agents/personal_agent.py)
  * Fleet Coordinator: [`aurix/devices/fleet_coordinator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/devices/fleet_coordinator.py)
  * Device Session Kernel: [`aurix/devices/session.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/devices/session.py)
* **Capabilities:**
  * Intent decomposition into DAG steps (File Organization, Summaries, Code Reviews, Calendar, Email).
  * Risk tiers: LOW, MEDIUM, HIGH.
  * Human approval gate requiring explicit authorization for HIGH-risk actions (messages, payments, deletions).
  * 15-device fleet coordination with ONLINE/OFFLINE state tracking.
  * Offline task queueing, local offline task execution, and automatic reconciliation upon reconnection.
