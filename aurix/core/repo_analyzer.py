"""Repository Analyzer - Inspects codebase structure, languages, frameworks, and test runners."""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from aurix.sandbox.base import BaseSandbox


class RepoAnalysisReport(BaseModel):
    """Structured report produced by repository analysis."""
    root_path: str
    primary_language: str = "unknown"
    detected_languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    package_managers: List[str] = Field(default_factory=list)
    config_files: List[str] = Field(default_factory=list)
    test_files: List[str] = Field(default_factory=list)
    source_files: List[str] = Field(default_factory=list)
    recommended_test_command: str = "pytest"
    total_files: int = 0


class RepoAnalyzer:
    """Inspects authorized repositories inside the sandbox to discern architecture and commands."""

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def analyze(self, target_subdir: str = ".") -> RepoAnalysisReport:
        """Performs structural and configuration inspection of the target repository."""
        root = self.sandbox.resolve_path(target_subdir) if self.sandbox else Path(target_subdir).resolve()

        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(f"Target repository path '{root}' does not exist or is not a directory.")

        all_files: List[Path] = []
        for p in root.rglob("*"):
            if p.is_file() and not any(part.startswith(".") for part in p.parts):
                # Ignore hidden dirs like .git, .venv, .pytest_cache
                all_files.append(p)

        report = RepoAnalysisReport(root_path=str(root), total_files=len(all_files))
        
        # 1. Classify files
        py_files = [f for f in all_files if f.suffix == ".py"]
        js_files = [f for f in all_files if f.suffix in (".js", ".ts", ".jsx", ".tsx")]
        
        if py_files:
            report.detected_languages.append("Python")
        if js_files:
            report.detected_languages.append("JavaScript/TypeScript")

        if len(py_files) >= len(js_files) and py_files:
            report.primary_language = "Python"
        elif js_files:
            report.primary_language = "JavaScript/TypeScript"

        # 2. Detect configuration and package managers
        filenames = {f.name for f in all_files}
        if "pyproject.toml" in filenames:
            report.config_files.append("pyproject.toml")
            report.package_managers.append("pip/build")
        if "setup.py" in filenames:
            report.config_files.append("setup.py")
            report.package_managers.append("setuptools")
        if "requirements.txt" in filenames:
            report.config_files.append("requirements.txt")
            report.package_managers.append("pip")
        if "package.json" in filenames:
            report.config_files.append("package.json")
            report.package_managers.append("npm")

        # 3. Identify source files and test files
        for f in all_files:
            rel_str = str(f.relative_to(root)).replace("\\", "/")
            if "test" in rel_str.lower():
                report.test_files.append(rel_str)
            elif f.suffix in (".py", ".js", ".ts"):
                report.source_files.append(rel_str)

        # 4. Infer frameworks & test runner
        if report.primary_language == "Python":
            # Check content of source files for common frameworks
            for pf in py_files[:20]:  # sample up to 20 files
                try:
                    txt = pf.read_text(encoding="utf-8", errors="ignore")
                    if "fastapi" in txt.lower() and "FastAPI" not in report.frameworks:
                        report.frameworks.append("FastAPI")
                    if "flask" in txt.lower() and "Flask" not in report.frameworks:
                        report.frameworks.append("Flask")
                    if "pytest" in txt.lower() and "pytest" not in report.frameworks:
                        report.frameworks.append("pytest")
                except Exception:
                    pass

            report.recommended_test_command = "python -m pytest"
        elif report.primary_language == "JavaScript/TypeScript":
            report.recommended_test_command = "npm test"

        return report
