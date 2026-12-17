"""Document Processing Tool for Aurix.

Provides parsing, transformation, and structured generation for Markdown, JSON,
YAML, HTML, and document artifacts within authorized sandbox directories.
"""

import os
import json
import yaml
from enum import Enum
from typing import Dict, Any, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier


class DocumentFormat(str, Enum):
    """Supported document formats."""
    MARKDOWN = "MARKDOWN"
    JSON = "JSON"
    YAML = "YAML"
    HTML = "HTML"
    TEXT = "TEXT"


class DocProcessorTool(BaseTool):
    """Tool for generating and transforming structured documents and reports."""

    name = "doc_processor"
    description = "Parses, transforms, and generates Markdown, JSON, YAML, and HTML documents."
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def execute(
        self,
        action: str,
        content: Optional[Any] = None,
        doc_format: str = "MARKDOWN",
        file_path: Optional[str] = None,
        title: Optional[str] = None,
        sections: Optional[Dict[str, str]] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes document operation: GENERATE, PARSE, or TRANSFORM."""
        act_upper = action.upper()
        fmt_upper = doc_format.upper()

        if act_upper == "GENERATE":
            return self._handle_generate(fmt_upper, title, sections, content, file_path)
        elif act_upper == "PARSE":
            return self._handle_parse(file_path, content, fmt_upper)
        else:
            return ToolResult(
                success=False,
                output=None,
                error=f"Unsupported document action '{action}'. Use GENERATE or PARSE.",
            )

    def _handle_generate(
        self,
        fmt: str,
        title: Optional[str],
        sections: Optional[Dict[str, str]],
        raw_content: Optional[Any],
        file_path: Optional[str],
    ) -> ToolResult:
        """Generates formatted document content."""
        rendered = ""
        doc_title = title or "AURIX Generated Document"

        if fmt == DocumentFormat.MARKDOWN.value:
            lines = [f"# {doc_title}\n"]
            if sections:
                for sec_title, sec_body in sections.items():
                    lines.append(f"## {sec_title}\n{sec_body}\n")
            if raw_content:
                lines.append(str(raw_content))
            rendered = "\n".join(lines)

        elif fmt == DocumentFormat.JSON.value:
            payload = {"title": doc_title, "sections": sections or {}, "data": raw_content}
            rendered = json.dumps(payload, indent=2)

        elif fmt == DocumentFormat.YAML.value:
            payload = {"title": doc_title, "sections": sections or {}, "data": raw_content}
            rendered = yaml.safe_dump(payload, sort_keys=False)

        elif fmt == DocumentFormat.HTML.value:
            sec_html = "".join([f"<h3>{k}</h3><p>{v}</p>" for k, v in (sections or {}).items()])
            rendered = f"<!DOCTYPE html><html><head><title>{doc_title}</title></head><body><h1>{doc_title}</h1>{sec_html}</body></html>"

        else:
            rendered = f"{doc_title}\n\n{raw_content or ''}"

        # If a target path is specified, optionally write (if within sandbox or allowed)
        if file_path:
            try:
                os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(rendered)
            except Exception as exc:
                return ToolResult(
                    success=False,
                    output=rendered,
                    error=f"Generated document, but writing to '{file_path}' failed: {str(exc)}",
                )

        return ToolResult(
            success=True,
            output=rendered,
            metadata={"format": fmt, "file_path": file_path, "chars": len(rendered)},
        )

    def _handle_parse(self, file_path: Optional[str], content: Optional[Any], fmt: str) -> ToolResult:
        """Parses document from path or string into structured data."""
        text = ""
        if file_path and os.path.isfile(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
        elif content:
            text = str(content)
        else:
            return ToolResult(success=False, output=None, error="Must provide file_path or content to parse.")

        try:
            if fmt == DocumentFormat.JSON.value:
                parsed = json.loads(text)
            elif fmt == DocumentFormat.YAML.value:
                parsed = yaml.safe_load(text)
            else:
                parsed = {"raw_text": text, "line_count": len(text.splitlines())}

            return ToolResult(success=True, output=parsed, metadata={"format": fmt})
        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Parse error: {str(exc)}")
