"""Unit tests for BugHunterAgent defect detection and empirical reproduction."""

import tempfile
from pathlib import Path
from aurix.agents.bug_hunter import BugHunterAgent, BugReport, BugStatus
from aurix.models.router import ModelRouter
from aurix.models.providers.mock import MockModelProvider
from aurix.tools.registry import ToolRegistry
from aurix.tools.fs_tools import ReadFileTool, WriteFileTool, ListDirTool
from aurix.tools.terminal_tools import RunTerminalCommandTool
from aurix.security.policy_engine import PolicyEngine
from aurix.security.firewall import AgentFirewall
from aurix.sandbox.local_dir import LocalDirectorySandbox


def test_bug_hunter_empirical_reproduction():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        firewall = AgentFirewall(allowed_root=tmp_dir)
        policy_engine = PolicyEngine(firewall=firewall)

        registry = ToolRegistry()
        registry.register(ReadFileTool(sandbox=sandbox))
        registry.register(WriteFileTool(sandbox=sandbox))
        registry.register(ListDirTool(sandbox=sandbox))
        registry.register(RunTerminalCommandTool(sandbox=sandbox))

        router = ModelRouter()
        router.register_provider("mock", MockModelProvider(default_response="Diagnosed rate limit defect."))

        bug_hunter = BugHunterAgent(
            agent_id="test-bug-hunter",
            model_router=router,
            tool_registry=registry,
            policy_engine=policy_engine,
            sandbox=sandbox,
        )

        # Create a report with reproduction code designed to fail
        report = BugReport(
            title="Demonstration Defect",
            evidence="Evidence showing boundary failure.",
            reproduction_strategy="Assert that 1 == 2",
            reproduction_code="def test_fail():\n    assert 1 == 2\n",
            probable_root_cause="Condition inverted.",
            suggested_fix="Fix condition.",
            verification_strategy="Pytest.",
            status=BugStatus.POTENTIAL_BUG,
        )

        reproduced = bug_hunter.reproduce_bug(report, test_file_path="test_reproduce.py")

        # Because test_fail() fails with assert 1 == 2, the bug is CONFIRMED!
        assert reproduced is True
        assert report.status == BugStatus.CONFIRMED_BUG


def test_bug_hunter_unconfirmed_when_test_passes():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        firewall = AgentFirewall(allowed_root=tmp_dir)
        policy_engine = PolicyEngine(firewall=firewall)

        registry = ToolRegistry()
        registry.register(ReadFileTool(sandbox=sandbox))
        registry.register(WriteFileTool(sandbox=sandbox))
        registry.register(ListDirTool(sandbox=sandbox))
        registry.register(RunTerminalCommandTool(sandbox=sandbox))

        router = ModelRouter()
        router.register_provider("mock", MockModelProvider(default_response="Diagnosed."))

        bug_hunter = BugHunterAgent(
            agent_id="test-bug-hunter",
            model_router=router,
            tool_registry=registry,
            policy_engine=policy_engine,
            sandbox=sandbox,
        )

        # Create a report with reproduction code that passes
        report = BugReport(
            title="Demonstration Defect",
            evidence="Evidence.",
            reproduction_strategy="Assert True",
            reproduction_code="def test_pass():\n    assert True\n",
            probable_root_cause="None.",
            suggested_fix="None.",
            verification_strategy="Pytest.",
            status=BugStatus.POTENTIAL_BUG,
        )

        reproduced = bug_hunter.reproduce_bug(report, test_file_path="test_reproduce.py")

        # Since test unexpectedly passed, bug could not be reproduced -> UNCONFIRMED
        assert reproduced is False
        assert report.status == BugStatus.UNCONFIRMED
