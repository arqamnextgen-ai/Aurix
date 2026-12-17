"""Repository Virtual State Mirror.

Maintains a continuous in-memory synchronized digital twin of software repositories,
tracking active branches, commit graph, AST symbol trees, and working tree drift.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set
import hashlib
import uuid


@dataclass
class RepoFileNode:
    """A tracked file or module in the repository digital twin."""
    path: str
    content_hash: str
    lines_of_code: int
    ast_symbols: List[str] = field(default_factory=list)
    is_modified: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "path": self.path,
            "content_hash": self.content_hash,
            "lines_of_code": self.lines_of_code,
            "ast_symbols": self.ast_symbols,
            "is_modified": self.is_modified,
        }


@dataclass
class GitBranchState:
    """State profile of a repository branch."""
    name: str
    head_commit: str
    is_default: bool = False
    ahead_commits: int = 0
    behind_commits: int = 0


class RepositoryStateMirror:
    """Continuous virtual reflection of codebase structure and version control state."""

    def __init__(self, repo_name: str = "aurix-core"):
        self.repo_name = repo_name
        self.current_branch: str = "main"
        self._branches: Dict[str, GitBranchState] = {
            "main": GitBranchState(name="main", head_commit="c0ffee12", is_default=True)
        }
        self._files: Dict[str, RepoFileNode] = {}
        self._commit_history: List[Dict[str, Any]] = []
        self._init_baseline_files()

    def _init_baseline_files(self) -> None:
        """Populates initial file tree state."""
        defaults = [
            ("src/core/engine.py", 140, ["AurixEngine", "AurixSession"]),
            ("src/security/firewall.py", 95, ["AgentFirewall", "PathJail"]),
            ("src/tools/gateway.py", 175, ["UniversalToolGateway", "ToolRegistry"]),
        ]
        for path, loc, syms in defaults:
            chash = hashlib.sha256(f"{path}:{loc}".encode()).hexdigest()[:16]
            self._files[path] = RepoFileNode(path=path, content_hash=chash, lines_of_code=loc, ast_symbols=syms)

    def track_file(self, path: str, content: str, symbols: Optional[List[str]] = None) -> RepoFileNode:
        """Updates or tracks a file in the virtual repository twin."""
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        loc = len(content.splitlines())
        node = RepoFileNode(
            path=path,
            content_hash=content_hash,
            lines_of_code=loc,
            ast_symbols=symbols or [],
            is_modified=True,
        )
        self._files[path] = node
        return node

    def record_commit(self, commit_hash: str, message: str, author: str) -> None:
        """Records a new commit into the virtual commit graph."""
        self._commit_history.append({
            "commit_hash": commit_hash,
            "message": message,
            "author": author,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        if self.current_branch in self._branches:
            self._branches[self.current_branch].head_commit = commit_hash

    def compute_repo_hash(self) -> str:
        """Calculates a deterministic composite SHA-256 hash representing repository state."""
        hasher = hashlib.sha256()
        for path in sorted(self._files.keys()):
            hasher.update(f"{path}:{self._files[path].content_hash}".encode())
        return hasher.hexdigest()[:16]

    def get_state_summary(self) -> Dict[str, Any]:
        """Returns structured telemetry overview of the repository twin."""
        return {
            "repo_name": self.repo_name,
            "current_branch": self.current_branch,
            "composite_state_hash": self.compute_repo_hash(),
            "tracked_files_count": len(self._files),
            "total_loc": sum(f.lines_of_code for f in self._files.values()),
            "branches": [b.name for b in self._branches.values()],
            "commits_recorded": len(self._commit_history),
            "files": [f.to_dict() for f in self._files.values()],
        }
