"""Aurix Engine - Central Orchestration Kernel."""

import logging
from typing import Dict, Any, Optional, List
from aurix.core.session import AurixSession
from aurix.core.task_dag import TaskDAG, TaskNode, TaskStatus
from aurix.models.router import ModelRouter
from aurix.tools.registry import ToolRegistry
from aurix.tools.fs_tools import ReadFileTool, WriteFileTool, ListDirTool
from aurix.tools.terminal_tools import RunTerminalCommandTool
from aurix.security.policy_engine import PolicyEngine
from aurix.security.firewall import AgentFirewall
from aurix.security.approval_queue import HumanApprovalQueue
from aurix.security.containment import EmergencyContainmentManager
from aurix.sandbox.base import BaseSandbox
from aurix.sandbox.local_dir import LocalDirectorySandbox
from aurix.agent_runtime.runtime import AgentRuntime
from aurix.agent_factory.factory import AgentFactory
from aurix.agent_factory.spec import AgentSpec
from aurix.verification.file_verifier import FileVerifier
from aurix.verification.test_verifier import TestSuiteVerifier
from aurix.observability.audit import AuditLogger
from aurix.observability.logger import get_logger

logger = get_logger("aurix.core.engine")


class AurixEngine:
    """The central orchestrator of the Aurix Operating Intelligence.
    
    Coordinates:
    - Model routing and provider dispatch
    - Deterministic security firewall and policy gating
    - Dynamic agent creation via Agent Factory
    - Sandboxed execution and empirical verification
    - Tamper-evident cryptographic audit logging
    """

    def __init__(
        self,
        workspace_root: Optional[str] = None,
        audit_log_path: Optional[str] = None,
        auto_approve_high_risk: bool = False,
    ) -> None:
        # 1. Sandbox Initialization
        self.sandbox: BaseSandbox = LocalDirectorySandbox(directory_path=workspace_root)
        
        # 2. Security Subsystem
        self.containment = EmergencyContainmentManager.get_instance()
        self.firewall = AgentFirewall(allowed_root=str(self.sandbox.root_path))
        
        # Configure approval queue
        auto_policy = (lambda req: True) if auto_approve_high_risk else None
        self.approval_queue = HumanApprovalQueue(auto_approve_policy=auto_policy)
        
        self.policy_engine = PolicyEngine(
            firewall=self.firewall,
            approval_queue=self.approval_queue,
            containment=self.containment,
        )

        # 3. Observability & Audit
        self.audit_logger = AuditLogger(log_path=audit_log_path)

        # 4. Model Router
        self.model_router = ModelRouter()

        # 5. Tool Registry & Built-ins
        self.tool_registry = ToolRegistry()
        self._register_default_tools()

        # 6. Verification Subsystem
        self.file_verifier = FileVerifier(sandbox=self.sandbox)
        self.test_verifier = TestSuiteVerifier(sandbox=self.sandbox)

        # 7. Agent Subsystem
        self.agent_runtime = AgentRuntime(audit_logger=self.audit_logger)
        self.agent_factory = AgentFactory(
            model_router=self.model_router,
            tool_registry=self.tool_registry,
            policy_engine=self.policy_engine,
            sandbox=self.sandbox,
        )

        logger.info(
            "AurixEngine initialized. Workspace root: %s", self.sandbox.root_path
        )

    def _register_default_tools(self) -> None:
        """Registers default sandboxed tools."""
        self.tool_registry.register(ReadFileTool(sandbox=self.sandbox))
        self.tool_registry.register(WriteFileTool(sandbox=self.sandbox))
        self.tool_registry.register(ListDirTool(sandbox=self.sandbox))
        self.tool_registry.register(RunTerminalCommandTool(sandbox=self.sandbox))
        
        # Git tools
        from aurix.tools.git_tools import (
            GitStatusTool,
            GitBranchTool,
            GitDiffTool,
            GitCommitTool,
            GitPushTool,
        )
        self.tool_registry.register(GitStatusTool(sandbox=self.sandbox))
        self.tool_registry.register(GitBranchTool(sandbox=self.sandbox))
        self.tool_registry.register(GitDiffTool(sandbox=self.sandbox))
        self.tool_registry.register(GitCommitTool(sandbox=self.sandbox))
        self.tool_registry.register(GitPushTool(sandbox=self.sandbox))

    def create_session(self, user_id: str = "founder") -> AurixSession:
        """Initializes a new user session."""
        session = AurixSession(user_id=user_id)
        self.audit_logger.log_action(
            actor_id=user_id,
            action_type="SESSION_CREATE",
            target=session.session_id,
            details={"workspace_root": str(self.sandbox.root_path)},
        )
        return session

    def execute_goal(self, goal: str, role_name: str = "CodeAgent", session: Optional[AurixSession] = None) -> Dict[str, Any]:
        """Executes a single human goal via a configured specialized agent."""
        sess = session or self.create_session()
        sess.active_goal = goal

        logger.info("Starting execution of goal: '%s' with role '%s'", goal, role_name)

        # 1. Synthesize Agent via Agent Factory
        spec = AgentSpec(
            role_name=role_name,
            purpose=f"Execute user goal: {goal}",
            system_prompt=f"Specialized {role_name} tasked with executing user intent.",
            allowed_tools=set(self.tool_registry.list_tools()),
        )
        agent = self.agent_factory.create_agent(spec)

        # 2. Execute within monitored Agent Runtime
        result = self.agent_runtime.execute_agent(agent, goal)
        return result
