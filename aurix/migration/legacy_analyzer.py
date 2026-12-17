"""Legacy Codebase Analyzer & Modernization Auditor for Milestone 31.

Inspects abandoned and legacy codebases, detecting deprecated language constructs,
obsolete runtimes, high technical debt, and architectural anti-patterns, generating
an actionable Resurrection Blueprint.
"""

from dataclasses import dataclass, field
from enum import Enum
import re
from typing import Any, Dict, List, Optional


class CodeLanguage(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    SQL = "sql"
    JAVA = "java"
    UNKNOWN = "unknown"


class DeprecationSeverity(str, Enum):
    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class DeprecationFinding:
    file_path: str
    line_number: int
    pattern_name: str
    severity: DeprecationSeverity
    description: str
    suggested_replacement: str
    matched_snippet: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_path": self.file_path,
            "line_number": self.line_number,
            "pattern_name": self.pattern_name,
            "severity": self.severity.value,
            "description": self.description,
            "suggested_replacement": self.suggested_replacement,
            "matched_snippet": self.matched_snippet,
        }


@dataclass
class LegacyAuditReport:
    codebase_name: str
    total_files: int
    total_loc: int
    primary_language: CodeLanguage
    debt_score: float  # 0.0 (pristine) to 100.0 (extreme debt)
    abandonment_index: float  # 0.0 (actively maintained) to 1.0 (completely abandoned)
    findings: List[DeprecationFinding] = field(default_factory=list)
    recommended_actions: List[str] = field(default_factory=list)
    estimated_effort_hours: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "codebase_name": self.codebase_name,
            "total_files": self.total_files,
            "total_loc": self.total_loc,
            "primary_language": self.primary_language.value,
            "debt_score": round(self.debt_score, 2),
            "abandonment_index": round(self.abandonment_index, 2),
            "findings_count": len(self.findings),
            "findings": [f.to_dict() for f in self.findings],
            "recommended_actions": self.recommended_actions,
            "estimated_effort_hours": round(self.estimated_effort_hours, 1),
        }


class LegacyCodebaseAnalyzer:
    """Analyzes source trees for legacy constructs, security vulnerabilities, and tech debt."""

    def __init__(self) -> None:
        self.rules: Dict[CodeLanguage, List[Dict[str, Any]]] = {
            CodeLanguage.PYTHON: [
                {
                    "name": "python2_print_statement",
                    "pattern": re.compile(r"^\s*print\s+(?!\().+$"),
                    "severity": DeprecationSeverity.HIGH,
                    "description": "Python 2 print statement without parentheses.",
                    "replacement": "Convert to print(...) function call.",
                },
                {
                    "name": "python2_xrange",
                    "pattern": re.compile(r"\bxrange\s*\("),
                    "severity": DeprecationSeverity.HIGH,
                    "description": "Deprecated xrange() function removed in Python 3.",
                    "replacement": "Use built-in range().",
                },
                {
                    "name": "python2_dict_has_key",
                    "pattern": re.compile(r"\.has_key\s*\("),
                    "severity": DeprecationSeverity.MEDIUM,
                    "description": "dict.has_key() is deprecated and removed in Python 3.",
                    "replacement": "Use 'key in dict' operator.",
                },
                {
                    "name": "python2_unicode_type",
                    "pattern": re.compile(r"\bunicode\s*\("),
                    "severity": DeprecationSeverity.HIGH,
                    "description": "unicode() type removed in Python 3; str is already unicode.",
                    "replacement": "Use str() or specify encoding.",
                },
                {
                    "name": "urllib2_import",
                    "pattern": re.compile(r"import\s+urllib2|from\s+urllib2\s+import"),
                    "severity": DeprecationSeverity.HIGH,
                    "description": "urllib2 is split across urllib.request/error in Python 3.",
                    "replacement": "Use httpx or urllib.request.",
                },
                {
                    "name": "raw_sql_format_injection",
                    "pattern": re.compile(r'execute\s*\(\s*f?["\'].*%s.*["\']\s*%', re.IGNORECASE),
                    "severity": DeprecationSeverity.CRITICAL,
                    "description": "String formatting inside SQL execution introduces SQL injection vulnerabilities.",
                    "replacement": "Use parameterized query binds (:param or ?).",
                },
                {
                    "name": "synchronous_sleep_in_async",
                    "pattern": re.compile(r"time\.sleep\s*\("),
                    "severity": DeprecationSeverity.MEDIUM,
                    "description": "Synchronous time.sleep() blocks the event loop.",
                    "replacement": "Use await asyncio.sleep().",
                },
            ],
            CodeLanguage.JAVASCRIPT: [
                {
                    "name": "var_declaration",
                    "pattern": re.compile(r"^\s*var\s+[a-zA-Z0-9_$]+\s*="),
                    "severity": DeprecationSeverity.LOW,
                    "description": "Function-scoped 'var' can cause variable hoisting issues.",
                    "replacement": "Use block-scoped 'const' or 'let'.",
                },
                {
                    "name": "commonjs_require",
                    "pattern": re.compile(r"(const|let|var)\s+.*=\s*require\s*\("),
                    "severity": DeprecationSeverity.MEDIUM,
                    "description": "Legacy CommonJS require() pattern.",
                    "replacement": "Migrate to ES module import statement.",
                },
                {
                    "name": "deprecated_request_lib",
                    "pattern": re.compile(r'require\s*\(\s*["\']request["\']\s*\)'),
                    "severity": DeprecationSeverity.HIGH,
                    "description": "The 'request' npm package is fully deprecated and unmaintained.",
                    "replacement": "Migrate to modern 'fetch' or 'axios'.",
                },
                {
                    "name": "legacy_callback_pattern",
                    "pattern": re.compile(r"function\s*\(\s*err\s*,\s*data\s*\)"),
                    "severity": DeprecationSeverity.MEDIUM,
                    "description": "Node-style err-first callback prone to callback hell.",
                    "replacement": "Refactor to async/await with Promises.",
                },
            ],
        }

    def detect_language(self, file_path: str, content: str) -> CodeLanguage:
        """Infers language from extension and file content."""
        ext = file_path.lower().split(".")[-1] if "." in file_path else ""
        if ext in ("py", "pyw"):
            return CodeLanguage.PYTHON
        if ext in ("js", "mjs", "cjs"):
            return CodeLanguage.JAVASCRIPT
        if ext in ("ts", "tsx"):
            return CodeLanguage.TYPESCRIPT
        if ext in ("sql",):
            return CodeLanguage.SQL
        if ext in ("java",):
            return CodeLanguage.JAVA

        if "def " in content and ("import " in content or "class " in content):
            return CodeLanguage.PYTHON
        if "function" in content or "const " in content or "let " in content:
            return CodeLanguage.JAVASCRIPT

        return CodeLanguage.UNKNOWN

    def scan_file(self, file_path: str, content: str) -> List[DeprecationFinding]:
        """Scans a single file against deprecation and anti-pattern rules."""
        lang = self.detect_language(file_path, content)
        findings: List[DeprecationFinding] = []
        rules = self.rules.get(lang, [])

        lines = content.splitlines()
        for idx, line in enumerate(lines, start=1):
            for rule in rules:
                if rule["pattern"].search(line):
                    findings.append(
                        DeprecationFinding(
                            file_path=file_path,
                            line_number=idx,
                            pattern_name=rule["name"],
                            severity=rule["severity"],
                            description=rule["description"],
                            suggested_replacement=rule["replacement"],
                            matched_snippet=line.strip(),
                        )
                    )
        return findings

    def audit_codebase(
        self, files: Dict[str, str], codebase_name: str = "legacy_system"
    ) -> LegacyAuditReport:
        """Audits a collection of file paths and contents, generating a comprehensive report."""
        all_findings: List[DeprecationFinding] = []
        total_loc = 0
        lang_counts: Dict[CodeLanguage, int] = {}

        for path, code in files.items():
            loc = len([ln for ln in code.splitlines() if ln.strip()])
            total_loc += loc
            lang = self.detect_language(path, code)
            lang_counts[lang] = lang_counts.get(lang, 0) + loc
            findings = self.scan_file(path, code)
            all_findings.extend(findings)

        primary_lang = (
            max(lang_counts.items(), key=lambda k: k[1])[0]
            if lang_counts
            else CodeLanguage.UNKNOWN
        )

        # Severity weights
        weights = {
            DeprecationSeverity.INFO: 1.0,
            DeprecationSeverity.LOW: 3.0,
            DeprecationSeverity.MEDIUM: 8.0,
            DeprecationSeverity.HIGH: 18.0,
            DeprecationSeverity.CRITICAL: 35.0,
        }

        raw_penalty = sum(weights.get(f.severity, 5.0) for f in all_findings)
        # Normalize debt score relative to LOC
        loc_factor = max(total_loc, 50)
        debt_score = min(100.0, (raw_penalty / (loc_factor * 0.15)) * 10.0)

        # Abandonment index based on critical/high deprecations and ratio of files with findings
        files_with_findings = len({f.file_path for f in all_findings})
        file_ratio = (files_with_findings / max(1, len(files)))
        abandonment_index = min(1.0, (debt_score / 100.0) * 0.6 + file_ratio * 0.4)

        # Formulate actionable recommendations
        recs: List[str] = []
        crit_count = sum(1 for f in all_findings if f.severity == DeprecationSeverity.CRITICAL)
        high_count = sum(1 for f in all_findings if f.severity == DeprecationSeverity.HIGH)

        if crit_count > 0:
            recs.append(f"Remediate {crit_count} CRITICAL security anti-patterns (e.g. SQL injections) immediately.")
        if high_count > 0:
            recs.append(f"Execute syntax and runtime modernization for {high_count} HIGH-severity deprecations.")
        if any(f.pattern_name.startswith("python2") for f in all_findings):
            recs.append("Execute Python 2 -> Python 3 automated AST transformation & type annotation pass.")
        if any(f.pattern_name == "commonjs_require" for f in all_findings):
            recs.append("Migrate CommonJS modules to ECMAScript standard ES6 modules (import/export).")

        if not recs:
            recs.append("Codebase is modern and adheres to current runtime standards.")

        # Estimate effort: 0.25 hours per low/med, 1.0 hour per high, 2.5 hours per critical
        effort = (
            sum(
                2.5 if f.severity == DeprecationSeverity.CRITICAL
                else 1.0 if f.severity == DeprecationSeverity.HIGH
                else 0.4 if f.severity == DeprecationSeverity.MEDIUM
                else 0.1
                for f in all_findings
            )
        )

        return LegacyAuditReport(
            codebase_name=codebase_name,
            total_files=len(files),
            total_loc=total_loc,
            primary_language=primary_lang,
            debt_score=debt_score,
            abandonment_index=abandonment_index,
            findings=all_findings,
            recommended_actions=recs,
            estimated_effort_hours=effort,
        )
