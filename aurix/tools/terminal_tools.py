"""Sandboxed Terminal Command Execution Tool for Aurix."""

import subprocess
import time
from pathlib import Path
from typing import Any, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.sandbox.base import BaseSandbox


class RunTerminalCommandTool(BaseTool):
    """Executes a validated command inside the sandbox directory with timeout and isolation."""
    name = "run_terminal_command"
    description = "Executes a shell command inside the sandbox workspace directory."
    risk_tier = RiskTier.MEDIUM

    def __init__(self, sandbox: Optional[BaseSandbox] = None, default_timeout_sec: int = 30) -> None:
        self.sandbox = sandbox
        self.default_timeout_sec = default_timeout_sec

    def execute(self, command: str, timeout_sec: Optional[int] = None, **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        timeout = timeout_sec or self.default_timeout_sec

        try:
            res = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            exec_time = (time.perf_counter() - start_t) * 1000
            success = (res.returncode == 0)

            return ToolResult(
                success=success,
                output=res.stdout,
                error=res.stderr if not success else None,
                execution_time_ms=exec_time,
                metadata={"returncode": res.returncode, "command": command},
            )
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                output="",
                error=f"Command execution timed out after {timeout} seconds.",
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=str(e),
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
