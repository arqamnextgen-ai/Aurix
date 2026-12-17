"""Sandboxed File System Tools for Aurix."""

import time
from pathlib import Path
from typing import Any, List, Optional
from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.sandbox.base import BaseSandbox


class ReadFileTool(BaseTool):
    """Safely reads content from a file inside the sandbox."""
    name = "read_file"
    description = "Reads content from a target file inside the sandbox."
    risk_tier = RiskTier.LOW

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, path: str, max_chars: int = 100000, **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        try:
            target_path = self.sandbox.resolve_path(path) if self.sandbox else Path(path).resolve()
            if not target_path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"File not found: '{path}'",
                    execution_time_ms=(time.perf_counter() - start_t) * 1000,
                )
            
            content = target_path.read_text(encoding="utf-8")[:max_chars]
            return ToolResult(
                success=True,
                output=content,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=str(e),
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )


class WriteFileTool(BaseTool):
    """Safely writes content to a target file inside the sandbox."""
    name = "write_file"
    description = "Writes content to a target file inside the sandbox."
    risk_tier = RiskTier.MEDIUM

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, path: str, content: str, overwrite: bool = True, **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        try:
            target_path = self.sandbox.resolve_path(path) if self.sandbox else Path(path).resolve()
            if target_path.exists() and not overwrite:
                return ToolResult(
                    success=False,
                    output="",
                    error=f"File '{path}' already exists and overwrite is False.",
                    execution_time_ms=(time.perf_counter() - start_t) * 1000,
                )
            
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(content, encoding="utf-8")
            return ToolResult(
                success=True,
                output=f"Successfully wrote {len(content)} characters to '{path}'.",
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=str(e),
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )


class ListDirTool(BaseTool):
    """Safely lists files in a directory inside the sandbox."""
    name = "list_directory"
    description = "Lists files and folders inside the sandbox directory."
    risk_tier = RiskTier.LOW

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def execute(self, path: str = ".", **kwargs: Any) -> ToolResult:
        start_t = time.perf_counter()
        try:
            target_path = self.sandbox.resolve_path(path) if self.sandbox else Path(path).resolve()
            if not target_path.exists():
                return ToolResult(
                    success=False,
                    output=[],
                    error=f"Directory '{path}' does not exist.",
                    execution_time_ms=(time.perf_counter() - start_t) * 1000,
                )
            
            entries = [
                {"name": item.name, "is_dir": item.is_dir(), "size": item.stat().st_size if item.is_file() else 0}
                for item in target_path.iterdir()
            ]
            return ToolResult(
                success=True,
                output=entries,
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output=[],
                error=str(e),
                execution_time_ms=(time.perf_counter() - start_t) * 1000,
            )
