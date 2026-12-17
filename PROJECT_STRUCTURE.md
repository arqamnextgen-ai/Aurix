# AURIX PROJECT STRUCTURE & MODULAR LAYOUT

> Engineering layout, modular component boundaries, and directory conventions.

---

## 1. Directory Tree Overview

The codebase is organized cleanly into modular packages. Each module exposes clear, decoupled interfaces with minimal inter-dependencies.

```
aurix/
├── aurix/                         # Primary Python Engine Package
│   ├── __init__.py
│   ├── core/                      # Kernel: Orchestrator, session manager, task DAG
│   │   ├── __init__.py
│   │   ├── engine.py              # AurixEngine main orchestrator
│   │   ├── session.py             # Session and context tracking
│   │   ├── task_dag.py            # Task graph decomposition and DAG execution
│   │   ├── checkpoint.py          # State checkpointing & crash-recovery engine
│   │   ├── scheduler.py           # Background scheduler & proactive notification engine
│   │   ├── repo_analyzer.py       # Multi-language & framework repository inspector
│   │   ├── planner.py             # GoalPlanner dependency decomposition
│   │   ├── remediation_workflow.py# Bounded retry autonomous remediation loop
│   │   └── pr_summary.py          # PR-ready Markdown summary generator

│   ├── models/                    # Model Router & Provider Abstractions
│   │   ├── __init__.py
│   │   ├── base.py                # BaseModelProvider abstract base class
│   │   ├── router.py              # ModelRouter: capability matching, fallback, usage
│   │   ├── family.py              # AURIX 10-model specialized family & DNA registry
│   │   ├── lora_switcher.py       # Dynamic LoRA adapter hot-swapping & mounting
│   │   ├── distillation_harness.py # Offline teacher-student knowledge distillation
│   │   └── providers/             # Provider implementations
│   │       ├── __init__.py
│   │       ├── mock.py            # Deterministic test provider (no API key needed)
│   │       ├── aurix_family_provider.py # Native AURIX Foundation & Frontier family provider
│   │       ├── gemini.py          # Google Gemini provider adapter
│   │       ├── anthropic.py       # Anthropic Claude provider adapter
│   │       ├── openai.py          # OpenAI provider adapter
│   │       └── local_ollama.py    # Local Ollama / vLLM provider adapter
│   ├── agent_runtime/             # Agent execution engine & state machine
│   │   ├── __init__.py
│   │   ├── base_agent.py          # BaseAgent abstract class
│   │   ├── state.py               # AgentState and lifecycle enums
│   │   └── runtime.py             # Runtime execution loop with step bounds
│   ├── agent_factory/             # Dynamic Agent Synthesizer & Skill Factory
│   │   ├── __init__.py
│   │   ├── spec.py                # AgentSpec definitions
│   │   ├── factory.py             # AgentFactory implementation
│   │   ├── skill_factory.py       # Declarative YAML/JSON Skill compiler & registry
│   │   ├── registry.py            # Versioned Agent Registry, lifecycle & rollback
│   │   ├── evaluator.py           # Sandboxed agent benchmarking harness
│   │   └── generator.py           # End-to-end dynamic agent synthesizer & deployer

│   ├── agents/                    # Concrete Specialized Agent Implementations & Swarms
│   │   ├── __init__.py
│   │   ├── code_agent.py          # Code analysis & generation agent
│   │   ├── bug_hunter.py          # Proactive defect detection & RCA agent
│   │   ├── research_agent.py      # Documentation & dependency research agent
│   │   ├── critic_agent.py        # Adversarial code, plan & quality critic
│   │   ├── supervisor.py          # Swarm supervisor & subtask delegator
│   │   ├── communication.py       # AgentMessageBus & structured Agent RPC contracts
│   │   ├── consensus.py           # Multi-agent voting & Byzantine-tolerant consensus
│   │   └── swarm.py               # Swarm coordinator & ensemble orchestrator

│   ├── tools/                     # Tool definitions & implementations
│   │   ├── __init__.py
│   │   ├── base.py                # BaseTool, ToolResult, ToolRequest, ToolMetadata
│   │   ├── gateway.py             # UniversalToolGateway (dry-run, timing, governance)
│   │   ├── registry.py            # Central ToolRegistry
│   │   ├── mcp_client.py          # Model Context Protocol (MCP) Client & Adapter
│   │   ├── browser_tool.py        # Sandboxed Browser Automation & Domain Policy
│   │   ├── doc_tools.py           # Document Processor (Markdown, JSON, YAML, HTML)
│   │   ├── office_tools.py        # Office Suite (XLSX formulas, PDF reports, DOCX, PPT)
│   │   ├── communication_tool.py  # Email and Calendar workflow tool adapters
│   │   ├── project_management_tool.py # Jira/Linear issue ticketing & CRM pipeline adapter
│   │   ├── desktop_tool.py        # Desktop GUI Mouse & Keyboard Tool
│   │   ├── mobile_tool.py         # Mobile Device Bridge Tool (Android ADB)
│   │   ├── fs_tools.py            # Sandboxed File System Tools (read, write, list)
│   │   ├── terminal_tools.py      # Isolated command execution
│   │   ├── fleet_tool.py          # 15-device mesh fleet orchestration adapter
│   │   ├── robotics_tool.py       # Governed ROS 2, E-STOP & IoT telemetry adapter
│   │   ├── science_tool.py        # Scientific discovery & peer review adapter
│   │   ├── model_family_tool.py   # Model family, LoRA switching & distillation adapter
│   │   └── frontier_tool.py       # Frontier platform governance & mission dispatch adapter
│   ├── integrations/              # Enterprise & Communication Integrations
│   │   ├── __init__.py
│   │   ├── communication.py       # EmailEngine, CalendarEngine, Event & Message Models
│   │   └── project_management.py  # ProjectBoard, IssueTicket, CRMPipeline, CRMContact
│   ├── world/                     # World & Environment Intelligence
│   │   ├── __init__.py
│   │   ├── environment_graph.py   # EnvironmentStateGraph, WorldNode, Blast Radius BFS
│   │   ├── signal_fusion.py       # ExternalSignal, SignalFusionEngine, Deduplication
│   │   └── trigger_engine.py      # HealthRule, EnvironmentTriggerEngine, Auto-triggers
│   ├── devices/                   # Device & Fleet Session Abstraction
│   │   ├── __init__.py
│   │   ├── session.py             # DeviceSession, DeviceCapability, DeviceRegistry (15-node limit)
│   │   ├── screen.py              # ScreenAnalyzer, UIElement, Coordinate Grounding
│   │   ├── desktop_controller.py  # Governed mouse/keyboard executor & hotkey interlocks
│   │   └── mobile_bridge.py       # Mobile device bridge & package sandboxing
│   ├── security/                  # Deterministic Security & Policy
│   │   ├── __init__.py
│   │   ├── firewall.py            # AgentFirewall (path jail, secret sanitization)
│   │   ├── credential_vault.py    # CredentialVault (auth_handle:// isolation & secret masking)
│   │   ├── policy_engine.py       # Deterministic policy & risk classification
│   │   ├── risk_tiers.py          # LOW, MEDIUM, HIGH, CRITICAL definitions
│   │   ├── approval_queue.py      # Human-in-the-loop approval interface
│   │   └── containment.py         # Emergency Containment ("Break-Glass") manager
│   ├── sandbox/                   # Workspace isolation

│   │   ├── __init__.py
│   │   ├── base.py                # BaseSandbox interface
│   │   └── local_dir.py           # Directory-scoped local sandbox
│   ├── verification/              # Empirical Verification Subsystem
│   │   ├── __init__.py
│   │   ├── base.py                # BaseVerifier interface
│   │   ├── test_verifier.py       # Test suite runner (pytest)
│   │   ├── file_verifier.py       # File presence & hash validation
│   │   └── verifier_chain.py      # Chained verification coordinator
│   ├── memory/                    # Memory storage & retrieval
│   │   ├── __init__.py
│   │   ├── base.py                # BaseMemory interface
│   │   ├── ephemeral.py           # In-memory working scratchpad
│   │   ├── session_memory.py      # Session memory
│   │   └── persistent_memory.py   # Long-term file-backed memory with semantic search
│   ├── multimodal/                # Unified Multimodal Generation Engine
│   │   ├── __init__.py
│   │   └── generator.py           # Diagram, image spec, copy & media package generator
│   ├── robotics/                  # IoT & Physical Robotics Intelligence
│   │   ├── __init__.py
│   │   ├── safety_governor.py     # Hard velocity limits, geofence & E-STOP state
│   │   ├── ros_bridge.py          # ROS 2 geometry_msgs/Twist & topic pub/sub
│   │   ├── sensor_telemetry.py    # LiDAR proximity & thermal hazard tripwires
│   │   └── mqtt_connector.py      # Edge IoT MQTT client & pub/sub streaming
│   ├── science/                   # Scientific Discovery & Research Engine
│   │   ├── __init__.py
│   │   ├── literature_synthesizer.py # Corpus ingestion & gap discovery
│   │   ├── hypothesis_engine.py   # Popper falsifiability & hypothesis formulation
│   │   ├── experiment_designer.py # RCT protocol design & sample power sizing
│   │   ├── simulation_runner.py   # Monte Carlo trials & Welch t-test/p-value
│   │   └── peer_review.py         # Multi-agent academic peer review committee
│   ├── frontier/                  # Frontier Platform & Unified Operations
│   │   ├── __init__.py
│   │   ├── orchestrator.py        # Master orchestrator & 20-subsystem control plane
│   │   ├── mission_control.py     # Cross-domain multi-subsystem mission dispatcher
│   │   └── self_healing.py        # Proactive fault detection & auto-remediation loop
│   └── observability/             # Structured logging & telemetry
│       ├── __init__.py
│       ├── logger.py              # Structured JSON logging
│       ├── audit.py               # Cryptographic SHA-256 audit logger
│       └── metrics.py             # Latency, cost, and token metrics collector

├── tests/                         # Comprehensive Unit & Integration Tests
│   ├── unit/                      # Fast unit tests
│   │   ├── test_core.py
│   │   ├── test_model_router.py
│   │   ├── test_agent_runtime.py
│   │   ├── test_firewall.py
│   │   ├── test_tool_registry.py
│   │   └── test_verification.py
│   └── integration/               # Multi-component end-to-end tests
│       └── test_mvp_workflow.py
├── config/                        # Configuration schemas and default settings
│   └── settings.py                # Pydantic Settings / Environment loader
├── docs/                          # Architecture & design documentation
├── scripts/                       # Developer & automation scripts
├── .env.example                   # Environment variable template
├── pyproject.toml                 # Modern Python packaging configuration
└── README.md                      # Project overview
```

---

## 2. Engineering Standards

1. **Strict Type Annotations**: 100% of functions, methods, and data models must utilize Python type hints (`typing`, `pydantic`).
2. **Deterministic Interfaces**: Modules communicate solely through declared interfaces (abstract base classes) rather than raw internal structures.
3. **No Circular Imports**: Dependency flow is strictly hierarchical:
   `core` -> `agent_runtime` -> `models` / `tools` / `security` / `memory` / `verification`.
4. **Comprehensive Test Coverage**: Every foundational module must have corresponding unit tests validating success paths, edge cases, and failure modes.
