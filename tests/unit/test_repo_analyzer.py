"""Unit tests for Aurix Repository Analyzer."""

from pathlib import Path
from aurix.core.repo_analyzer import RepoAnalyzer
from aurix.sandbox.local_dir import LocalDirectorySandbox


def test_repo_analyzer_on_demo_app():
    demo_dir = Path("demo_projects/buggy_python_app").resolve()
    sandbox = LocalDirectorySandbox(directory_path=str(demo_dir))
    analyzer = RepoAnalyzer(sandbox=sandbox)

    report = analyzer.analyze()

    assert report.primary_language == "Python"
    assert "pyproject.toml" in report.config_files
    assert any("test_rate_limiter.py" in tf for tf in report.test_files)
    assert report.recommended_test_command == "python -m pytest"
    assert report.total_files >= 4
