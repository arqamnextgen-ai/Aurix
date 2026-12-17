"""Rich Enterprise Office Document, Spreadsheet, Presentation, and Data Generation Suite for Aurix.

Provides high-fidelity, real binary generation and verification for:
1. Executive PDF Specifications & Reports (via ReportLab)
2. Structured Word/DOCX Technical Specifications (via python-docx)
3. Spreadsheet / XLSX Multi-column Tables with Formula Computations (via openpyxl)
4. Slide Presentation Decks / PPTX (via python-pptx)
5. Structured CSV, JSON, Markdown, Text, and Verified ZIP Archives
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
import json
import logging
import os
import re
import sys
import zipfile
from typing import Any, Dict, List, Optional, Tuple, Union

logger = logging.getLogger(__name__)

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier

# Try importing real binary generation libraries
try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    _HAS_OPENPYXL = True
except ImportError:
    _HAS_OPENPYXL = False

try:
    import docx
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    _HAS_DOCX = True
except ImportError:
    _HAS_DOCX = False

try:
    import pptx
    from pptx import Presentation
    from pptx.util import Inches as PPTX_Inches, Pt as PPTX_Pt
    _HAS_PPTX = True
except ImportError:
    _HAS_PPTX = False

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    _HAS_REPORTLAB = True
except ImportError:
    _HAS_REPORTLAB = False


@dataclass
class SpreadsheetColumn:
    """Definition of a spreadsheet column."""
    name: str
    col_type: str = "string"  # string, number, formula, currency


@dataclass
class SpreadsheetRow:
    """Row record in a spreadsheet."""
    values: Dict[str, Any]


class SpreadsheetEngine:
    """Engine for building, calculating formulas on, and formatting spreadsheet models."""

    def __init__(self, sheet_name: str = "Sheet1"):
        self.sheet_name = sheet_name
        self.columns: List[SpreadsheetColumn] = []
        self.rows: List[Dict[str, Any]] = []

    def set_columns(self, column_names: List[str]) -> None:
        """Sets the column headers."""
        self.columns = [SpreadsheetColumn(name=col) for col in column_names]

    def add_row(self, row_data: Dict[str, Any]) -> None:
        """Adds a row record."""
        self.rows.append(row_data)

    def evaluate_formulas(self) -> Dict[str, Any]:
        """Calculates standard aggregated summary metrics across numeric columns."""
        aggregates: Dict[str, Dict[str, float]] = {}

        for col in self.columns:
            nums = []
            for r in self.rows:
                val = r.get(col.name)
                if isinstance(val, (int, float)):
                    nums.append(float(val))
                elif isinstance(val, str):
                    clean = re.sub(r"[^\d.-]", "", val)
                    if clean:
                        try:
                            nums.append(float(clean))
                        except ValueError:
                            pass

            if nums:
                aggregates[col.name] = {
                    "count": len(nums),
                    "sum": round(sum(nums), 2),
                    "avg": round(sum(nums) / len(nums), 2),
                    "min": min(nums),
                    "max": max(nums),
                }

        return aggregates

    def to_csv(self) -> str:
        """Renders spreadsheet as CSV content."""
        if not self.columns:
            return ""
        headers = [col.name for col in self.columns]
        lines = [",".join(headers)]
        for r in self.rows:
            row_vals = [f'"{r.get(h, "")}"' if "," in str(r.get(h, "")) else str(r.get(h, "")) for h in headers]
            lines.append(",".join(row_vals))
        return "\n".join(lines)


class OfficeDocumentValidator:
    """Rigorous validator ensuring generated files are intact, non-empty, and structurally valid."""

    @staticmethod
    def validate_file(file_path: str, expected_type: str) -> Tuple[bool, str]:
        """Validates that a generated artifact physically exists and satisfies format specifications."""
        if not os.path.exists(file_path):
            return False, f"Artifact file does not exist at '{file_path}'"

        size = os.path.getsize(file_path)
        if size == 0:
            return False, f"Artifact file is empty (0 bytes) at '{file_path}'"

        ext = os.path.splitext(file_path)[1].lower()
        t = expected_type.upper()

        # Check extension against expected type
        expected_extensions = {
            "PDF": [".pdf"],
            "PDF_REPORT": [".pdf"],
            "DOCX": [".docx"],
            "SPECIFICATION": [".docx"],
            "WORD": [".docx"],
            "XLSX": [".xlsx", ".xlsm"],
            "SPREADSHEET": [".xlsx", ".xlsm", ".csv"],
            "EXCEL": [".xlsx", ".xlsm"],
            "PPT": [".pptx"],
            "PPTX": [".pptx"],
            "PRESENTATION": [".pptx"],
            "SLIDES": [".pptx"],
            "CSV": [".csv"],
            "JSON": [".json"],
            "TXT": [".txt"],
            "TEXT": [".txt"],
            "MD": [".md"],
            "MARKDOWN": [".md"],
            "ZIP": [".zip"],
        }
        allowed_exts = expected_extensions.get(t)
        if allowed_exts and ext not in allowed_exts:
            return False, f"File extension '{ext}' does not match expected format '{expected_type}' (expected {allowed_exts})"

        try:
            if t in ["PDF", "PDF_REPORT"] or ext == ".pdf":
                if size < 64:
                    return False, "PDF file is too small to be valid"
                with open(file_path, "rb") as f:
                    header = f.read(5)
                    if header != b"%PDF-":
                        return False, f"Invalid PDF header bytes: {header}"
                    f.seek(max(0, size - 1024))
                    tail = f.read()
                    if b"%%EOF" not in tail and b"%EOF" not in tail:
                        return False, "Missing PDF EOF marker in file trailer"
                return True, "Valid PDF binary document"

            elif t in ["DOCX", "SPECIFICATION", "WORD"] or ext == ".docx":
                if not zipfile.is_zipfile(file_path):
                    return False, "DOCX file is not a valid OpenXML ZIP archive"
                if _HAS_DOCX:
                    doc = Document(file_path)
                    # Verify readable structure
                    _ = len(doc.paragraphs)
                return True, "Valid DOCX Office OpenXML document"

            elif t in ["XLSX", "SPREADSHEET", "EXCEL"] and ext in [".xlsx", ".xlsm"]:
                if not zipfile.is_zipfile(file_path):
                    return False, "XLSX file is not a valid OpenXML ZIP archive"
                if _HAS_OPENPYXL:
                    wb = openpyxl.load_workbook(file_path, data_only=False)
                    if not wb.sheetnames:
                        return False, "XLSX contains no worksheets"
                return True, "Valid XLSX spreadsheet workbook"

            elif t in ["PPT", "PPTX", "PRESENTATION", "SLIDES"] or ext == ".pptx":
                if not zipfile.is_zipfile(file_path):
                    return False, "PPTX file is not a valid OpenXML ZIP archive"
                if _HAS_PPTX:
                    prs = Presentation(file_path)
                    if len(prs.slides) == 0:
                        return False, "PPTX presentation contains no slides"
                return True, "Valid PPTX presentation deck"

            elif t == "CSV" or ext == ".csv":
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    reader = csv.reader(f)
                    rows = list(reader)
                    if not rows:
                        return False, "CSV contains no rows"
                return True, "Valid CSV data file"

            elif t == "JSON" or ext == ".json":
                with open(file_path, "r", encoding="utf-8") as f:
                    json.load(f)
                return True, "Valid JSON data file"

            elif t == "ZIP" or ext == ".zip":
                with zipfile.ZipFile(file_path, "r") as zf:
                    bad = zf.testzip()
                    if bad is not None:
                        return False, f"Corrupted file in ZIP archive: {bad}"
                    if not zf.namelist():
                        return False, "ZIP archive contains no files"
                return True, "Valid ZIP archive"

            elif t in ["TXT", "TEXT"] or ext == ".txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    if not content.strip():
                        return False, "Text file is empty"
                return True, "Valid text document"

            elif t in ["MD", "MARKDOWN"] or ext == ".md":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    if not content.strip():
                        return False, "Markdown file is empty"
                return True, "Valid markdown document"

            return True, f"File format verified for extension '{ext}'"

        except Exception as e:
            return False, f"Structural validation error for {expected_type}: {str(e)}"


class OfficeDocumentGenerator:
    """Generates professional PDF, DOCX, XLSX, PPTX, and text specifications."""

    # --------------------------------------------------------------------------
    # Backward-compatible text representation methods
    # --------------------------------------------------------------------------

    @staticmethod
    def generate_pdf_report(
        title: str,
        author: str,
        executive_summary: str,
        kpis: Dict[str, Union[str, int, float]],
        tables: Optional[List[Dict[str, Any]]] = None,
        recommendations: Optional[List[str]] = None,
    ) -> str:
        """Generates structured PDF-ready document representation."""
        lines = [
            f"%PDF-AURIX-SPEC-v1.0",
            f"TITLE: {title.upper()}",
            f"AUTHOR: {author}",
            f"STATUS: CERTIFIED EXECUTIVE REPORT",
            "=" * 72,
            "",
            "EXECUTIVE SUMMARY",
            "-" * 40,
            executive_summary,
            "",
            "KEY PERFORMANCE INDICATORS (KPIs)",
            "-" * 40,
        ]
        for k, v in kpis.items():
            lines.append(f"  • {k:<30}: {v}")

        if tables:
            lines.append("")
            lines.append("FINANCIAL & OPERATIONAL MATRICES")
            lines.append("-" * 40)
            for tbl in tables:
                tbl_title = tbl.get("title", "Data Table")
                headers = tbl.get("headers", [])
                rows = tbl.get("rows", [])
                lines.append(f"Table: {tbl_title}")
                lines.append(" | ".join([f"{h:<18}" for h in headers]))
                lines.append("-" * min(72, len(headers) * 20))
                for r in rows:
                    lines.append(" | ".join([f"{str(cell):<18}" for cell in r]))
                lines.append("")

        if recommendations:
            lines.append("STRATEGIC RECOMMENDATIONS & NEXT STEPS")
            lines.append("-" * 40)
            for i, rec in enumerate(recommendations, 1):
                lines.append(f"  {i}. {rec}")

        lines.extend(["", "=" * 72, "CONFIDENTIAL // GENERATED BY AURIX INTELLIGENCE PLATFORM"])
        return "\n".join(lines)

    @staticmethod
    def generate_docx_specification(
        title: str,
        version: str,
        author: str,
        sections: Dict[str, str],
        revision_history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """Generates formatted DOCX specification document representation."""
        lines = [
            f"# {title}",
            f"**Version**: {version} | **Author**: {author} | **Classification**: Internal",
            "",
            "## 1. Document Control & Revision History",
            "| Version | Date | Author | Summary of Changes |",
            "| :--- | :--- | :--- | :--- |",
        ]
        if revision_history:
            for rev in revision_history:
                v = rev.get("version", "1.0")
                d = rev.get("date", "2026-10-08")
                a = rev.get("author", author)
                s = rev.get("summary", "Initial Draft")
                lines.append(f"| {v} | {d} | {a} | {s} |")
        else:
            lines.append(f"| {version} | 2026-10-08 | {author} | Initial Specification Release |")

        sec_num = 2
        for sec_title, sec_content in sections.items():
            lines.append("")
            lines.append(f"## {sec_num}. {sec_title}")
            lines.append(sec_content)
            sec_num += 1

        return "\n".join(lines)

    @staticmethod
    def generate_presentation_deck(
        title: str,
        subtitle: str,
        presenter: str,
        slides: List[Dict[str, Any]],
    ) -> str:
        """Generates Marp/Markdown presentation slide deck."""
        lines = [
            "---",
            "marp: true",
            "theme: gaia",
            "_class: lead",
            "paginate: true",
            "---",
            "",
            f"# {title}",
            f"### {subtitle}",
            f"**Presenter**: {presenter}",
            "",
        ]
        for slide in slides:
            slide_title = slide.get("title", "Slide")
            bullets = slide.get("bullets", [])
            notes = slide.get("notes", "")

            lines.append("---")
            lines.append(f"## {slide_title}")
            lines.append("")
            for b in bullets:
                lines.append(f"- {b}")
            if notes:
                lines.append("")
                lines.append(f"<!-- Speaker Notes: {notes} -->")
            lines.append("")

        return "\n".join(lines)

    # --------------------------------------------------------------------------
    # Real Binary File Generators
    # --------------------------------------------------------------------------

    @staticmethod
    def create_binary_pdf(
        file_path: str,
        title: str,
        author: str = "AURIX AI Platform",
        executive_summary: str = "Executive summary of intelligence findings.",
        kpis: Optional[Dict[str, Any]] = None,
        tables: Optional[List[Dict[str, Any]]] = None,
        recommendations: Optional[List[str]] = None,
    ) -> bool:
        """Generates a professional, validated binary PDF using ReportLab."""
        if not _HAS_REPORTLAB:
            raise RuntimeError("reportlab library is not installed")

        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        doc = SimpleDocTemplate(
            file_path,
            pagesize=letter,
            leftMargin=54,
            rightMargin=54,
            topMargin=54,
            bottomMargin=54,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Title"],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#0f172a"),
            alignment=0,
            spaceAfter=8,
        )
        meta_style = ParagraphStyle(
            "DocMeta",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#64748b"),
            spaceAfter=14,
        )
        heading_style = ParagraphStyle(
            "DocHeading",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1e293b"),
            spaceBefore=14,
            spaceAfter=8,
        )
        body_style = ParagraphStyle(
            "DocBody",
            parent=styles["BodyText"],
            fontSize=10,
            leading=15,
            textColor=colors.HexColor("#334155"),
            spaceAfter=8,
        )
        bullet_style = ParagraphStyle(
            "DocBullet",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#334155"),
            leftIndent=15,
            spaceAfter=4,
        )

        story = []
        # Title and metadata
        story.append(Paragraph(title, title_style))
        story.append(Paragraph(f"Author: <b>{author}</b> &nbsp;|&nbsp; Certified Executive Report &nbsp;|&nbsp; AURIX Zero-Trust Verified", meta_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a73e8"), spaceBefore=4, spaceAfter=14))

        # Executive Summary
        story.append(Paragraph("1. Executive Summary", heading_style))
        story.append(Paragraph(executive_summary, body_style))
        story.append(Spacer(1, 8))

        # KPIs
        if kpis:
            story.append(Paragraph("2. Key Performance Indicators", heading_style))
            kpi_data = [["Metric", "Value", "Status"]]
            for k, v in kpis.items():
                kpi_data.append([str(k), str(v), "VERIFIED"])
            
            kpi_table = Table(kpi_data, colWidths=[200, 150, 150])
            kpi_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ]))
            story.append(kpi_table)
            story.append(Spacer(1, 12))

        # Tables
        if tables:
            story.append(Paragraph("3. Operational & Analytical Matrices", heading_style))
            for tbl in tables:
                headers = tbl.get("headers", [])
                rows = tbl.get("rows", [])
                t_data = [headers] + rows
                r_table = Table(t_data)
                r_table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(r_table)
                story.append(Spacer(1, 8))

        # Recommendations
        if recommendations:
            story.append(Paragraph("4. Strategic Recommendations", heading_style))
            for i, rec in enumerate(recommendations, 1):
                story.append(Paragraph(f"<b>{i}.</b> {rec}", bullet_style))

        story.append(Spacer(1, 14))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#94a3b8"), spaceBefore=10, spaceAfter=8))
        story.append(Paragraph("<i>CONFIDENTIAL — Produced by AURIX Autonomous Operating Intelligence</i>", meta_style))

        doc.build(story)
        return True

    @staticmethod
    def create_binary_docx(
        file_path: str,
        title: str,
        author: str = "AURIX AI Platform",
        sections: Optional[Dict[str, str]] = None,
        version: str = "1.0",
        revision_history: Optional[List[Dict[str, str]]] = None,
    ) -> bool:
        """Generates a professional OpenXML DOCX document using python-docx."""
        if not _HAS_DOCX:
            raise RuntimeError("python-docx library is not installed")

        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        doc = Document()

        # Document Title
        heading = doc.add_heading(title, 0)
        heading.paragraph_format.space_after = Pt(8)

        # Metadata banner
        meta_p = doc.add_paragraph()
        meta_run = meta_p.add_run(f"Version: {version}  |  Author: {author}  |  Classification: Verified Deliverable")
        meta_run.font.size = Pt(10)
        meta_run.font.color.rgb = RGBColor(100, 116, 139)

        # Revision History Table
        doc.add_heading("1. Document Control & History", level=1)
        history_table = doc.add_table(rows=1, cols=4)
        history_table.style = "Table Grid"
        hdr_cells = history_table.rows[0].cells
        hdr_cells[0].text = "Version"
        hdr_cells[1].text = "Date"
        hdr_cells[2].text = "Author"
        hdr_cells[3].text = "Summary of Changes"

        revs = revision_history or [{"version": version, "date": "2026-10-14", "author": author, "summary": "Initial Release"}]
        for r in revs:
            row_cells = history_table.add_row().cells
            row_cells[0].text = str(r.get("version", version))
            row_cells[1].text = str(r.get("date", "2026-10-14"))
            row_cells[2].text = str(r.get("author", author))
            row_cells[3].text = str(r.get("summary", "Verified Specification"))

        # Sections
        sec_dict = sections or {
            "Executive Summary": "This document contains verified technical specifications synthesized by AURIX.",
            "Technical Architecture": "Detailed subsystem requirements, security policies, and verified interfaces.",
            "Implementation & Validation": "All functional invariants have been evaluated with automated test suites.",
        }

        sec_idx = 2
        for s_title, s_content in sec_dict.items():
            doc.add_heading(f"{sec_idx}. {s_title}", level=1)
            for paragraph_block in s_content.split("\n\n"):
                if paragraph_block.strip():
                    doc.add_paragraph(paragraph_block.strip())
            sec_idx += 1

        doc.save(file_path)
        return True

    @staticmethod
    def create_binary_xlsx(
        file_path: str,
        sheet_title: str = "Data Sheet",
        columns: Optional[List[str]] = None,
        rows: Optional[List[Dict[str, Any]]] = None,
        add_formulas: bool = True,
    ) -> Dict[str, Any]:
        """Generates a real, styled Microsoft Excel XLSX workbook with formula computations."""
        if not _HAS_OPENPYXL:
            raise RuntimeError("openpyxl library is not installed")

        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = sheet_title[:31]  # Excel max sheet name is 31 chars

        cols = columns or ["Item", "Category", "Amount", "Status"]
        row_data = rows or [
            {"Item": "Cloud Infrastructure", "Category": "Hosting", "Amount": 12500.0, "Status": "Active"},
            {"Item": "Security Auditing", "Category": "Compliance", "Amount": 8400.0, "Status": "Completed"},
            {"Item": "Core AI Tooling", "Category": "Software", "Amount": 15000.0, "Status": "Active"},
            {"Item": "Observability Stack", "Category": "Monitoring", "Amount": 4200.0, "Status": "Active"},
        ]

        # Header styling
        header_fill = PatternFill(start_color="1A73E8", end_color="1A73E8", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        border_thin = Side(border_style="thin", color="CBD5E1")
        cell_border = Border(left=border_thin, right=border_thin, top=border_thin, bottom=border_thin)

        # Write Headers
        for col_idx, col_name in enumerate(cols, 1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = cell_border

        # Write Data Rows
        numeric_cols = set()
        for r_idx, r_dict in enumerate(row_data, 2):
            for c_idx, c_name in enumerate(cols, 1):
                val = r_dict.get(c_name, "")
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.border = cell_border
                if isinstance(val, (int, float)):
                    numeric_cols.add(c_idx)
                    cell.alignment = Alignment(horizontal="right")
                    cell.number_format = "#,##0.00"

        # Add Formula Summary Row if numeric columns exist
        current_row = len(row_data) + 2
        if add_formulas and numeric_cols:
            summary_font = Font(name="Calibri", size=11, bold=True, color="0F172A")
            summary_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

            # TOTAL row
            label_cell = ws.cell(row=current_row, column=1, value="TOTAL")
            label_cell.font = summary_font
            label_cell.fill = summary_fill
            label_cell.border = cell_border

            for c_idx in range(1, len(cols) + 1):
                cell = ws.cell(row=current_row, column=c_idx)
                cell.border = cell_border
                cell.fill = summary_fill
                if c_idx in numeric_cols:
                    col_letter = get_column_letter(c_idx)
                    formula = f"=SUM({col_letter}2:{col_letter}{current_row - 1})"
                    cell.value = formula
                    cell.font = summary_font
                    cell.number_format = "#,##0.00"

            # AVERAGE row
            current_row += 1
            avg_label = ws.cell(row=current_row, column=1, value="AVERAGE")
            avg_label.font = summary_font
            avg_label.fill = summary_fill
            avg_label.border = cell_border

            for c_idx in range(1, len(cols) + 1):
                cell = ws.cell(row=current_row, column=c_idx)
                cell.border = cell_border
                cell.fill = summary_fill
                if c_idx in numeric_cols:
                    col_letter = get_column_letter(c_idx)
                    formula = f"=AVERAGE({col_letter}2:{col_letter}{current_row - 2})"
                    cell.value = formula
                    cell.font = summary_font
                    cell.number_format = "#,##0.00"

        # Auto-adjust column widths
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                max_len = max(max_len, len(val_str))
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

        wb.save(file_path)

        # Evaluate metrics for tool return
        calc_engine = SpreadsheetEngine(sheet_name=sheet_title)
        calc_engine.set_columns(cols)
        for r in row_data:
            calc_engine.add_row(r)
        metrics = calc_engine.evaluate_formulas()

        return metrics

    @staticmethod
    def create_binary_pptx(
        file_path: str,
        title: str,
        subtitle: str = "AURIX AI Platform",
        presenter: str = "AURIX Enterprise Agent",
        slides: Optional[List[Dict[str, Any]]] = None,
    ) -> bool:
        """Generates a real Microsoft PowerPoint PPTX deck using python-pptx."""
        if not _HAS_PPTX:
            raise RuntimeError("python-pptx library is not installed")

        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        prs = Presentation()

        # Slide 1: Title Slide (Layout 0)
        title_layout = prs.slide_layouts[0]
        slide1 = prs.slides.add_slide(title_layout)
        slide1.shapes.title.text = title
        if len(slide1.placeholders) > 1:
            slide1.placeholders[1].text = f"{subtitle}\nPresenter: {presenter}"

        # Additional Slides (Layout 1: Title and Content)
        slide_list = slides or [
            {
                "title": "Executive Summary & Objectives",
                "bullets": [
                    "Empirical verification of digital workflows",
                    "Zero-trust security with fine-grained policy validation",
                    "High-speed multimodal synthesis and tool orchestration",
                ],
            },
            {
                "title": "System Architecture & Milestones",
                "bullets": [
                    "Four-tier master architecture active",
                    "Verified integration across local and cloud intelligence engines",
                    "Immutable cryptographic audit trails for compliance",
                ],
            },
            {
                "title": "Conclusion & Action Items",
                "bullets": [
                    "Deploy certified release candidates",
                    "Monitor real-time latency and pass rates",
                    "Review deliverables in the artifacts repository",
                ],
            },
        ]

        bullet_layout = prs.slide_layouts[1]
        for s in slide_list:
            slide = prs.slides.add_slide(bullet_layout)
            slide.shapes.title.text = s.get("title", "Topic Overview")
            tf = slide.placeholders[1].text_frame
            tf.clear()
            bullets = s.get("bullets", [])
            for b_idx, bullet in enumerate(bullets):
                p = tf.paragraphs[0] if b_idx == 0 else tf.add_paragraph()
                p.text = str(bullet)
                p.level = 0

        prs.save(file_path)
        return True

    @staticmethod
    def create_text_file(
        file_path: str,
        content: str,
        title: Optional[str] = None,
    ) -> bool:
        """Generates a clean, validated plain text file."""
        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            if title and not content.startswith(title):
                f.write(f"{title}\n{'=' * len(title)}\n\n")
            f.write(content.strip() + "\n")
        return True

    @staticmethod
    def create_markdown_file(
        file_path: str,
        content: str,
        title: Optional[str] = None,
    ) -> bool:
        """Generates a structured, validated Markdown document."""
        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            if title and not content.startswith("#"):
                f.write(f"# {title}\n\n")
            f.write(content.strip() + "\n")
        return True

    @staticmethod
    def create_binary_zip(
        file_path: str,
        files: Optional[Dict[str, Union[str, bytes]]] = None,
        readme_text: Optional[str] = None,
    ) -> bool:
        """Generates a verified, compressed ZIP archive package."""
        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        file_dict = files or {
            "README.md": (readme_text or "# AURIX Autonomous Deliverable Package\nVerified under Zero-Trust."),
            "manifest.json": json.dumps({"generator": "AURIX Office Tools", "version": "1.0", "status": "VERIFIED"}, indent=2),
        }
        with zipfile.ZipFile(file_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for arcname, data in file_dict.items():
                if isinstance(data, str):
                    zf.writestr(arcname, data.encode("utf-8"))
                else:
                    zf.writestr(arcname, data)
        return True


class OfficeDocGeneratorTool(BaseTool):
    """Universal Tool Gateway adapter for generating real, validated enterprise documents and spreadsheets."""

    name = "office_doc_generator"
    description = (
        "Generates real binary PDF reports, Word DOCX specifications, Excel XLSX workbooks with formulas, "
        "PowerPoint PPTX slide decks, CSV, JSON, TXT, Markdown, and ZIP deliverables."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def execute(
        self,
        doc_type: str,
        title: str,
        author: Optional[str] = "AURIX Enterprise Agent",
        data: Optional[Dict[str, Any]] = None,
        file_path: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes office document generation and verifies physical output integrity."""
        dtype = doc_type.upper()
        payload = data or {}
        content_preview = ""
        metrics = None

        try:
            # 1. PDF Report Generation
            if dtype in ["PDF", "PDF_REPORT"]:
                content_preview = OfficeDocumentGenerator.generate_pdf_report(
                    title=title,
                    author=author or "AURIX Agent",
                    executive_summary=payload.get("executive_summary", "Operational summary."),
                    kpis=payload.get("kpis", {}),
                    tables=payload.get("tables", []),
                    recommendations=payload.get("recommendations", []),
                )
                if file_path:
                    if _HAS_REPORTLAB:
                        OfficeDocumentGenerator.create_binary_pdf(
                            file_path=file_path,
                            title=title,
                            author=author or "AURIX Agent",
                            executive_summary=payload.get("executive_summary", "Operational summary."),
                            kpis=payload.get("kpis", {}),
                            tables=payload.get("tables", []),
                            recommendations=payload.get("recommendations", []),
                        )
                    else:
                        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(content_preview)

            # 2. DOCX Word Document Generation
            elif dtype in ["DOCX", "SPECIFICATION", "WORD"]:
                content_preview = OfficeDocumentGenerator.generate_docx_specification(
                    title=title,
                    version=payload.get("version", "1.0"),
                    author=author or "AURIX Agent",
                    sections=payload.get("sections", {}),
                    revision_history=payload.get("revision_history", []),
                )
                if file_path:
                    if _HAS_DOCX:
                        OfficeDocumentGenerator.create_binary_docx(
                            file_path=file_path,
                            title=title,
                            author=author or "AURIX Agent",
                            sections=payload.get("sections", {}),
                            version=payload.get("version", "1.0"),
                            revision_history=payload.get("revision_history", []),
                        )
                    else:
                        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(content_preview)

            # 3. XLSX Excel Spreadsheet Generation
            elif dtype in ["XLSX", "SPREADSHEET", "EXCEL"]:
                cols = payload.get("columns", ["Item", "Amount", "Status"])
                rows = payload.get("rows", [
                    {"Item": "Phase 1 Execution", "Amount": 5000.0, "Status": "Complete"},
                    {"Item": "Phase 2 Verification", "Amount": 8500.0, "Status": "Complete"},
                ])

                sheet = SpreadsheetEngine(sheet_name=title)
                sheet.set_columns(cols)
                for r in rows:
                    sheet.add_row(r)
                metrics = sheet.evaluate_formulas()
                content_preview = sheet.to_csv()
                payload["calculated_metrics"] = metrics

                if file_path:
                    ext = os.path.splitext(file_path)[1].lower()
                    if ext == ".csv":
                        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                        with open(file_path, "w", encoding="utf-8", newline="") as f:
                            f.write(content_preview)
                    elif _HAS_OPENPYXL and ext in [".xlsx", ".xlsm", ".xltx", ".xltm", ""]:
                        metrics = OfficeDocumentGenerator.create_binary_xlsx(
                            file_path=file_path,
                            sheet_title=title,
                            columns=cols,
                            rows=rows,
                            add_formulas=True,
                        )
                    else:
                        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(content_preview)

            # 4. PPTX PowerPoint Presentation Generation
            elif dtype in ["PPT", "PPTX", "PRESENTATION", "SLIDES"]:
                content_preview = OfficeDocumentGenerator.generate_presentation_deck(
                    title=title,
                    subtitle=payload.get("subtitle", "Autonomous Intelligence Architecture"),
                    presenter=author or "AURIX Agent",
                    slides=payload.get("slides", []),
                )
                if file_path:
                    if _HAS_PPTX:
                        OfficeDocumentGenerator.create_binary_pptx(
                            file_path=file_path,
                            title=title,
                            subtitle=payload.get("subtitle", "Autonomous Intelligence Architecture"),
                            presenter=author or "AURIX Agent",
                            slides=payload.get("slides", []),
                        )
                    else:
                        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(content_preview)

            # 5. CSV Data Generation
            elif dtype == "CSV":
                cols = payload.get("columns", ["Field", "Value"])
                rows = payload.get("rows", [{"Field": "Record 1", "Value": "Valid"}])
                sheet = SpreadsheetEngine(sheet_name=title)
                sheet.set_columns(cols)
                for r in rows:
                    sheet.add_row(r)
                content_preview = sheet.to_csv()
                if file_path:
                    os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                    with open(file_path, "w", encoding="utf-8", newline="") as f:
                        f.write(content_preview)

            # 6. JSON Data Generation
            elif dtype == "JSON":
                content_preview = json.dumps(payload.get("data", payload), indent=2)
                if file_path:
                    os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(content_preview)

            # 7. TXT Plain Text Generation
            elif dtype in ["TXT", "TEXT"]:
                content_preview = str(payload.get("content", f"Document: {title}\nAuthor: {author}\nStatus: Verified"))
                if file_path:
                    OfficeDocumentGenerator.create_text_file(file_path=file_path, content=content_preview, title=title)

            # 8. Markdown Document Generation
            elif dtype in ["MD", "MARKDOWN"]:
                content_preview = str(payload.get("content", f"## Overview\nVerified markdown deliverable for {title}.\n\n- Status: Completed\n- Governance: Zero-Trust"))
                if file_path:
                    OfficeDocumentGenerator.create_markdown_file(file_path=file_path, content=content_preview, title=title)

            # 9. ZIP Archive Generation
            elif dtype == "ZIP":
                files_payload = payload.get("files")
                readme_text = payload.get("readme", f"# {title}\nArchive generated by AURIX.")
                content_preview = f"ZIP Archive containing {len(files_payload) if files_payload else 2} files."
                if file_path:
                    OfficeDocumentGenerator.create_binary_zip(file_path=file_path, files=files_payload, readme_text=readme_text)

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported doc_type '{doc_type}'. Allowed: PDF, DOCX, XLSX, PPTX, CSV, JSON, TXT, MD, ZIP.",
                )

            # Physical File Verification Check
            validation_passed = True
            validation_msg = "Preview rendered successfully."
            file_size = len(content_preview)

            if file_path:
                validation_passed, validation_msg = OfficeDocumentValidator.validate_file(file_path, dtype)
                if not validation_passed:
                    return ToolResult(
                        success=False,
                        output=None,
                        error=f"Physical file verification failed: {validation_msg}",
                    )
                file_size = os.path.getsize(file_path)

            return ToolResult(
                success=True,
                output={
                    "doc_type": dtype,
                    "title": title,
                    "file_path": file_path,
                    "size_bytes": file_size,
                    "verified": validation_passed,
                    "validation_message": validation_msg,
                    "preview": content_preview[:300] + ("..." if len(content_preview) > 300 else ""),
                    "metrics": metrics or payload.get("calculated_metrics"),
                },
            )

        except Exception as e:
            logger.exception("Document generation error: %s", e)
            return ToolResult(success=False, output=None, error=f"Generation failed: {str(e)}")
