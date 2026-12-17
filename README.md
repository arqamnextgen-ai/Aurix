# AURIX

> **Human-Controlled Autonomous AI Operating Intelligence**  
> *"Maximum useful autonomy with minimum necessary permissions and human control over high-impact actions."*

---

## Overview

**AURIX** is an autonomous AI operating intelligence platform engineered around deterministic security, multi-agent orchestration, empirical verification, and human-in-the-loop governance.

Rather than functioning as a simple prompt wrapper, AURIX combines a modular Python core (`aurix/`), a FastAPI telemetry & streaming bridge (`aurix/server.py`), and a React + TypeScript web interface (`frontend/` / Astropic AI Studio) across 73 specialized Python subpackages, 57 demo scripts, 39 architecture & specification documents, and 232 test files.

---

## Key Capabilities & Subsystems

- **Deterministic Security & Policy Enforcement (`aurix/security/`, `aurix/containment/`, `aurix/immunity/`)**: Risk-tier classification (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), `AgentFirewall` path jailing & secret masking, `CredentialVault` (`auth_handle://` isolation), human approval queues, and Break-Glass emergency containment.
- **Provider-Agnostic Model Router & Family Registry (`aurix/models/`)**: Routes requests across 11 specialized AURIX model families (`ORIGIN`, `NOVA`, `QUANTA`, `SPECTRA`, `VECTOR`, `GENESIS`, `SYNAPSE`, `ENTROPY`, `EPOCH`, `APEX`, `NEUROLEARN`) as well as OpenAI, Anthropic, Google Gemini, local Ollama/vLLM, and deterministic mock/local providers.
- **Multi-Agent Swarms & Dynamic Agent Factory (`aurix/agents/`, `aurix/agent_runtime/`, `aurix/agent_factory/`, `aurix/consensus/`)**: Supervisor delegation, adversarial critic agents, inter-agent message bus, consensus voting protocols, and declarative YAML/JSON skill compilation.
- **Universal Tool Gateway & Integrations (`aurix/tools/`, `aurix/integrations/`, `aurix/plugins/`)**: Sandboxed filesystem/terminal tools, MCP client, browser automation, office deliverable generation (PDF, XLSX, DOCX, PPTX, CSV), and project management/communication adapters.
- **AURIX Live — Real-Time Voice, Video & Multimodal (`aurix/live/`)**: WebSocket/REST session manager, PCM audio pipeline with energy-based VAD & barge-in interruption, live camera/screen frame vision adapter, and zero-retention media policy.
- **Bio-Lingua & Dimension 4D (`aurix/biolingua/`, `aurix/dimension/`)**: Bioacoustic feature extraction, species ethogram mapping, infant cry analysis with zero-retention timelines, and interactive 3D/4D temporal simulations (including stereographic $SO(4)$ tesseract projections).
- **Personal AI Agent & Universal Services (`aurix/personal/`)**: Approval-gated WhatsApp drafting, time-zone aware reminders/timers, YouTube & social campaign pipelines, travel/Tatkal form preparation with strict CAPTCHA & payment halts, and civic/legal summarization.
- **Physical Robotics, Fleet Mesh & Science (`aurix/robotics/`, `aurix/fleet/`, `aurix/science/`, `aurix/simulation/`)**: Software-governed ROS 2 bridge, E-STOP safety boundaries, 15-device fleet mesh enrollment, and scientific hypothesis/Monte Carlo simulation tooling.
- **Astropic AI Studio Web Portal (`frontend/`)**: React 19 + TypeScript + Vite web application featuring AI Playground, Prompt Lab, Model Compare, Agent Builder, Multimodal & Video Studio, App Builder, and Live Voice/Video overlays.

---

## Project Structure

```text
AURIX/
├── aurix/                  # Core Python platform (73 subpackages + server.py)
│   ├── core/               # AurixEngine, task DAG, planner, checkpoints, scheduler
│   ├── models/             # ModelRouter, model registry, LoRA switcher, providers
│   ├── security/           # AgentFirewall, CredentialVault, PolicyEngine, containment
│   ├── agents/             # CodeAgent, BugHunter, Critic, Supervisor, Swarm
│   ├── agent_runtime/      # Bounded agent state machine & runtime loop
│   ├── agent_factory/      # Dynamic agent synthesis & skill compiler
│   ├── tools/              # UniversalToolGateway, MCP client, office/browser/OS tools
│   ├── live/               # Real-time voice, VAD, barge-in & vision sessions
│   ├── personal/           # WhatsApp, reminders, YouTube, social, bookings, legal/civic
│   ├── biolingua/          # Acoustic bioacoustics & zero-retention timelines
│   ├── dimension/          # 3D/4D temporal simulation & tesseract orchestrator
│   ├── robotics/           # Safety governor, E-STOP, ROS 2 bridge, telemetry
│   ├── fleet/              # 15-node fleet enrollment & mesh orchestration
│   ├── subscriptions/      # Server-side tier entitlements & quota accounting
│   ├── verification/       # Automated pytest & file hash verification chains
│   ├── observability/      # Structured JSON logging, metrics & SHA-256 audit log
│   └── server.py           # FastAPI REST & WebSocket telemetry bridge
├── frontend/               # React 19 + TypeScript + Vite web portal (Astropic Studio)
├── scripts/                # Kernel, milestone (M1–M57) & web portal launchers
├── tests/                  # Unit & integration test suites (232 test files)
├── docs/                   # 39 architecture, API, security & specification docs
├── demo_projects/          # Sample sandbox workspaces (e.g., buggy_python_app)
├── main.py                 # CLI entrypoint & subsystem health demonstration
├── pyproject.toml          # Python package metadata & pytest configuration
└── .env.example            # Environment variable template
```

---

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/arqamnextgen-ai/Aurix.git
cd Aurix
```

### 2. Python Backend Setup

Requires **Python 3.10+**:

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -e ".[dev]"
```

Configure environment variables:

```bash
cp .env.example .env
```

*(Never commit `.env` or real API keys to version control.)*

### 3. Run the CLI Engine Demo

```bash
python main.py
```

Or run individual milestone demonstrations in `scripts/`:

```bash
python scripts/demo_kernel.py
python scripts/demo_milestone1.py
python scripts/demo_milestone57.py
```

### 4. Launch the Web Portal (FastAPI + React Frontend)

Install frontend dependencies first (Node.js 18+):

```bash
cd frontend
npm install
cd ..
```

Then start both the FastAPI backend (`http://127.0.0.1:8000`) and Vite frontend (`http://127.0.0.1:5173`):

```bash
python scripts/launch_web.py
```

### 5. Run the Test Suite

```bash
python -m pytest -v
```

---

## Documentation Index

| Document | Description |
| :--- | :--- |
| [AURIX_MASTER_PLAN.md](AURIX_MASTER_PLAN.md) | Long-term vision, foundational capabilities, and operational philosophy |
| [ARCHITECTURE.md](ARCHITECTURE.md) | High-level system design, subsystem contracts, and data flows |
| [SECURITY_ARCHITECTURE.md](SECURITY_ARCHITECTURE.md) | Zero-trust permission engine, Agent Firewall, risk tiers, and audit trails |
| [AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md) | Agent lifecycle, Agent Factory specification, and runtime isolation |
| [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) | Modular codebase layout and dependency layering rules |
| [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md) | Phased engineering milestones (M0–M58) |
| [IMPLEMENTATION_BLUEPRINT.md](IMPLEMENTATION_BLUEPRINT.md) | Detailed implementation blueprint |
| [docs/AURIX_IMPLEMENTATION_STATUS.md](docs/AURIX_IMPLEMENTATION_STATUS.md) | Production readiness and research boundary assessment |

---

## License

Licensed under the **Apache-2.0** license (see `pyproject.toml`). Built on the principle of **Responsible Autonomy** for authorized systems and human-governed execution.
