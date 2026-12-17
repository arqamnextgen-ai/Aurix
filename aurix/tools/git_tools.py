"""Git Tools for Aurix Operating Intelligence."""

import subprocess
import time
from pathlib import Path
from typing import Any, Dict, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.sandbox.base import BaseSandbox


class GitStatusTool(BaseTool):
    """Inspects Git status, working tree state, and active branch."""
    name = "git_status"
    description = "Inspects git status, active branch, and modified files."
    risk_tier = RiskTier.LOW

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        try:
            res = subprocess.run("git status --short -b", shell=True, cwd=cwd, capture_output=True, text=True, timeout=15)
            return ToolResult(
                success=(res.returncode == 0),
                output=res.stdout.strip(),
                error=res.stderr if res.returncode != 0 else None,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class GitBranchTool(BaseTool):
    """Creates and switches to a dedicated Aurix branch."""
    name = "git_create_branch"
    description = "Creates and checks out a new git branch in the repository."
    risk_tier = RiskTier.MEDIUM

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, branch_name: str, **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        try:
            res = subprocess.run(f"git checkout -b {branch_name}", shell=True, cwd=cwd, capture_output=True, text=True, timeout=15)
            # If already exists, switch to it
            if res.returncode != 0 and "already exists" in res.stderr:
                res = subprocess.run(f"git checkout {branch_name}", shell=True, cwd=cwd, capture_output=True, text=True, timeout=15)

            return ToolResult(
                success=(res.returncode == 0),
                output=res.stdout.strip() or f"Switched to branch '{branch_name}'",
                error=res.stderr if res.returncode != 0 else None,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class GitDiffTool(BaseTool):
    """Generates unified diff of workspace modifications."""
    name = "git_diff"
    description = "Shows unified diff of modified and staged files."
    risk_tier = RiskTier.LOW

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, staged: bool = False, **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        cmd = "git diff --staged" if staged else "git diff"
        try:
            res = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=15)
            return ToolResult(
                success=(res.returncode == 0),
                output=res.stdout,
                error=res.stderr if res.returncode != 0 else None,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class GitCommitTool(BaseTool):
    """Stages modified files and creates a local commit."""
    name = "git_commit"
    description = "Stages modified files and creates a local git commit."
    risk_tier = RiskTier.MEDIUM

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, message: str, paths: Optional[str] = ".", **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        try:
            # Stage
            add_res = subprocess.run(f"git add {paths}", shell=True, cwd=cwd, capture_output=True, text=True, timeout=15)
            if add_res.returncode != 0:
                return ToolResult(success=False, output="", error=add_res.stderr)

            # Clean quotes from message
            sanitized_msg = message.replace('"', '\\"')
            res = subprocess.run(f'git commit -m "{sanitized_msg}"', shell=True, cwd=cwd, capture_output=True, text=True, timeout=15)
            return ToolResult(
                success=(res.returncode == 0),
                output=res.stdout.strip(),
                error=res.stderr if res.returncode != 0 else None,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class GitPushTool(BaseTool):
    """Pushes branch to remote repository. Requires explicit Human Approval."""
    name = "git_push"
    description = "Pushes local branch to remote repository (HIGH RISK: requires human approval)."
    risk_tier = RiskTier.HIGH

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, remote: str = "origin", branch: str = "main", **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        try:
            res = subprocess.run(f"git push {remote} {branch}", shell=True, cwd=cwd, capture_output=True, text=True, timeout=30)
            return ToolResult(
                success=(res.returncode == 0),
                output=res.stdout.strip(),
                error=res.stderr if res.returncode != 0 else None,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))
