"""PR-Ready Report and Human Review Structures for Aurix."""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from aurix.agents.bug_hunter import BugReport


class PRReadyReport(BaseModel):
    """Encapsulates the complete verifiable remediation packet ready for human review."""
    report_id: str = Field(default_factory=lambda: f"pr-rev-{uuid.uuid4().hex[:8]}")
    status: str = "READY_FOR_HUMAN_REVIEW"
    goal: str
    bug_report: BugReport
    branch_name: str
    commit_message: str
    diff_summary: str
    tests_executed: List[str] = Field(default_factory=list)
    verification_proof: Dict[str, Any] = Field(default_factory=dict)
    risk_assessment: str = "MEDIUM"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def format_markdown(self) -> str:
        """Formats the report into a structured Markdown document for human review."""
        return (
            f"# AURIX REMEDIATION REPORT: {self.bug_report.title}\n\n"
            f"**Status**: `{self.status}`\n"
            f"**Report ID**: `{self.report_id}`\n"
            f"**Created At**: `{self.created_at}`\n\n"
            f"## 1. Defect Diagnosis\n"
            f"- **Bug ID**: `{self.bug_report.bug_id}`\n"
            f"- **Severity**: `{self.bug_report.severity}`\n"
            f"- **Confidence**: `{self.bug_report.confidence * 100:.1f}%`\n"
            f"- **Status**: `{self.bug_report.status.value}`\n"
            f"- **Root Cause**: {self.bug_report.probable_root_cause}\n\n"
            f"## 2. Proposed Changes\n"
            f"- **Target Branch**: `{self.branch_name}`\n"
            f"- **Proposed Commit**: `{self.commit_message}`\n\n"
            f"### Unified Diff\n"
            f"```diff\n{self.diff_summary}\n```\n\n"
            f"## 3. Empirical Verification Evidence\n"
            f"- **Tests Run**: {', '.join(self.tests_executed)}\n"
            f"- **Result**: {'PASSED' if self.verification_proof.get('passed') else 'FAILED'}\n"
            f"- **Verification Returncode**: `{self.verification_proof.get('returncode')}`\n\n"
            f"## 4. Risk Classification & Next Steps\n"
            f"- **Assigned Risk**: `{self.risk_assessment}`\n"
            f"- **Action Required**: Human review and approval before remote Git push.\n"
        )
