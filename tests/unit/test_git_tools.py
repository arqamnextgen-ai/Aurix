"""Unit tests for Aurix Git Tools."""

import subprocess
import tempfile
from pathlib import Path
from aurix.sandbox.local_dir import LocalDirectorySandbox
from aurix.tools.git_tools import GitStatusTool, GitBranchTool, GitDiffTool, GitCommitTool


def test_git_tools_in_temporary_repo():
    with tempfile.TemporaryDirectory() as tmp_dir:
        # Initialize test git repository
        subprocess.run("git init", shell=True, cwd=tmp_dir, check=True, capture_output=True)
        subprocess.run("git config user.name 'Test'", shell=True, cwd=tmp_dir, check=True)
        subprocess.run("git config user.email 'test@test.local'", shell=True, cwd=tmp_dir, check=True)
        
        file_path = Path(tmp_dir) / "app.py"
        file_path.write_text("print('v1')", encoding="utf-8")
        subprocess.run("git add .", shell=True, cwd=tmp_dir, check=True, capture_output=True)
        subprocess.run('git commit -m "Initial commit"', shell=True, cwd=tmp_dir, check=True, capture_output=True)

        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        status_tool = GitStatusTool(sandbox=sandbox)
        branch_tool = GitBranchTool(sandbox=sandbox)
        diff_tool = GitDiffTool(sandbox=sandbox)
        commit_tool = GitCommitTool(sandbox=sandbox)

        # 1. Status
        res_status = status_tool.execute()
        assert res_status.success

        # 2. Branch creation
        res_branch = branch_tool.execute(branch_name="aurix/fix-demo")
        assert res_branch.success

        # 3. Modify file and check diff
        file_path.write_text("print('v2-modified')", encoding="utf-8")
        res_diff = diff_tool.execute()
        assert res_diff.success
        assert "+print('v2-modified')" in res_diff.output

        # 4. Commit
        res_commit = commit_tool.execute(message="fix: update greeting version")
        assert res_commit.success
