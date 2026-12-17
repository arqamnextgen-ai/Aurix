"""Unit tests for Aurix Tools, Registry, and Local Directory Sandbox."""

import pytest
import tempfile
from pathlib import Path
from aurix.sandbox.local_dir import LocalDirectorySandbox
from aurix.tools.registry import ToolRegistry
from aurix.tools.fs_tools import ReadFileTool, WriteFileTool, ListDirTool
from aurix.tools.terminal_tools import RunTerminalCommandTool
from aurix.security.firewall import FirewallViolationError


def test_sandbox_path_resolution():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        
        # Valid inner path
        resolved = sandbox.resolve_path("sub/app.py")
        assert str(resolved).startswith(str(Path(tmp_dir).resolve()))

        # Escape path
        with pytest.raises(FirewallViolationError, match="Path traversal detected"):
            sandbox.resolve_path("../outside.txt")


def test_sandboxed_file_tools():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        writer = WriteFileTool(sandbox=sandbox)
        reader = ReadFileTool(sandbox=sandbox)
        lister = ListDirTool(sandbox=sandbox)

        # Write
        w_res = writer.execute(path="test.txt", content="Hello Aurix Sandbox")
        assert w_res.success
        assert "Successfully wrote" in w_res.output

        # Read
        r_res = reader.execute(path="test.txt")
        assert r_res.success
        assert r_res.output == "Hello Aurix Sandbox"

        # List
        l_res = lister.execute(path=".")
        assert l_res.success
        assert any(entry["name"] == "test.txt" for entry in l_res.output)


def test_terminal_command_tool():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        cmd_tool = RunTerminalCommandTool(sandbox=sandbox)

        res = cmd_tool.execute(command="python -c \"print('Hello from isolated terminal')\"")
        assert res.success
        assert "Hello from isolated terminal" in res.output
        assert res.metadata["returncode"] == 0


def test_tool_registry():
    registry = ToolRegistry()
    registry.register(ReadFileTool())
    registry.register(WriteFileTool())

    assert "read_file" in registry.list_tools()
    assert "write_file" in registry.list_tools()
    
    schemas = registry.get_schemas()
    assert len(schemas) == 2
    assert any(s["name"] == "read_file" for s in schemas)
