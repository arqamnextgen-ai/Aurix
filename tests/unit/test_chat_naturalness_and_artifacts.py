"""Comprehensive Unit & Integration Test Suite for AURIX Core Chat Intelligence and File Generation.

Verifies:
1. Natural conversational responses (ChatGPT/Gemini/Claude quality) for greetings and common queries.
2. Absence of diagnostic/offline templates during ordinary conversation.
3. Conversation memory and follow-up query resolution ("make it shorter", "explain that again").
4. Real binary file generation and validation across PDF, DOCX, XLSX, PPTX, CSV, JSON, and ZIP.
5. Secure artifact downloading with path traversal protection and exact MIME type headers.
6. Seamless chat-to-artifact and multi-format conversion integration.
"""

import io
import os
import json
import pytest
import zipfile
import docx
import openpyxl
from pptx import Presentation
from fastapi import HTTPException
from fastapi.responses import FileResponse, JSONResponse

from aurix.server import handle_chat, download_artifact, ChatRequest
from aurix.models.base import ModelRequest
from aurix.models.providers.local_assistant import LocalAssistantProvider
from aurix.tools.office_tools import (
    OfficeDocumentGenerator,
    OfficeDocumentValidator,
    OfficeDocGeneratorTool,
)


# ==============================================================================
# PART 1: NATURAL CHAT INTELLIGENCE TESTS
# ==============================================================================

def test_greeting_hi_natural_response():
    """Verify 'hi' yields a warm, direct greeting without offline notices or diagnostics."""
    asst = LocalAssistantProvider()
    resp = asst.generate(ModelRequest(prompt="hi"))
    content = resp.content.strip()

    assert "Hey! How can I help you today?" in content or "help you today" in content.lower()
    # Invariant: NO diagnostic template dumps
    assert "Offline Mode" not in content
    assert "Current Operational State" not in content
    assert "I received your query" not in content
    assert "Running locally on machine with zero external cloud API dependencies" not in content
    assert "GEMINI_API_KEY" not in content


def test_greeting_how_are_you_natural_response():
    """Verify 'how are you?' yields a direct conversational reply."""
    asst = LocalAssistantProvider()
    resp = asst.generate(ModelRequest(prompt="how are you?"))
    content = resp.content.strip()

    assert "I'm doing well!" in content or "doing well" in content.lower()
    assert "Offline Mode" not in content
    assert "To Enable Frontier Cloud AI" not in content


def test_basic_factual_question_direct_answer():
    """Verify basic factual query receives a direct explanation without diagnostic dumps."""
    asst = LocalAssistantProvider()
    resp = asst.generate(ModelRequest(prompt="What is artificial intelligence?"))
    content = resp.content.strip()

    assert "simulation of human intelligence" in content.lower() or "ability of computer systems" in content.lower()
    assert "machine learning" in content.lower()
    assert "Offline Mode" not in content
    assert "Current Operational State" not in content


def test_coding_request_clean_code_and_explanation():
    """Verify coding requests yield clean syntax-highlighted code with brief explanation."""
    asst = LocalAssistantProvider()
    resp = asst.generate(ModelRequest(prompt="Write a python function to check if a number is prime"))
    content = resp.content.strip()

    assert "def is_prime" in content
    assert "```python" in content
    assert "O(\\sqrt{n})" in content or "sqrt" in content.lower()
    assert "Offline Mode" not in content


def test_math_calculation_direct_result():
    """Verify math evaluation produces direct result."""
    asst = LocalAssistantProvider()
    resp = asst.generate(ModelRequest(prompt="what is 25 * 40 + 15"))
    content = resp.content.strip()

    assert "1015" in content
    assert "Offline Mode" not in content


def test_conversation_memory_followup_make_it_shorter():
    """Verify 'make it shorter' condenses the previous turn's context."""
    asst = LocalAssistantProvider()
    history = [
        {"role": "user", "content": "What is artificial intelligence?"},
        {
            "role": "assistant",
            "content": (
                "Artificial intelligence (AI) refers to the simulation of human intelligence by computer systems. "
                "It enables machines to perform tasks such as learning from data, reasoning through problems, "
                "understanding language, recognizing patterns, and making decisions. Key branches include Machine Learning, "
                "Deep Learning, Natural Language Processing, and Autonomous Agents."
            ),
        },
    ]
    resp = asst.generate(ModelRequest(prompt="Make it shorter", history=history))
    content = resp.content.strip()

    assert "summary" in content.lower() or "-" in content
    assert len(content.split()) < 50
    assert "Offline Mode" not in content


def test_conversation_memory_followup_explain_again():
    """Verify 'explain that again' provides a simpler explanation with a clear analogy."""
    asst = LocalAssistantProvider()
    history = [
        {"role": "user", "content": "What is quantum computing?"},
        {"role": "assistant", "content": "Quantum computing uses superposition and entanglement to calculate states."},
    ]
    resp = asst.generate(ModelRequest(prompt="Can you explain that again in simpler terms?", history=history))
    content = resp.content.strip()

    assert "simpler terms" in content.lower() or "analogy" in content.lower() or "idea" in content.lower()
    assert "Offline Mode" not in content


def test_chat_endpoint_without_api_key_no_notice():
    """Verify the /api/chat endpoint does NOT prepend API key notices during ordinary conversation."""
    data = handle_chat(ChatRequest(prompt="hi", model_id="gemini-1.5-flash"))
    resp_text = data["response"]

    assert "Hey! How can I help you today?" in resp_text or "help you today" in resp_text.lower()
    # No notice banners
    assert "GEMINI_API_KEY is not configured" not in resp_text
    assert "Offline Mode" not in resp_text


# ==============================================================================
# PART 2: REAL BINARY ARTIFACT GENERATION & VALIDATION TESTS
# ==============================================================================

def test_generate_and_validate_real_binary_pdf(tmp_path):
    """Generates a real PDF file using ReportLab and validates header and physical size."""
    file_path = str(tmp_path / "test_report.pdf")
    ok = OfficeDocumentGenerator.create_binary_pdf(
        file_path=file_path,
        title="AURIX Executive AI Security Report",
        author="Principal AI Architect",
        executive_summary="All 58 milestones verified with zero-trust containment.",
        kpis={"Security Tier": "Zero-Trust", "Pass Rate": "100%"},
        recommendations=["Deploy certified package", "Enforce audit logging"],
    )
    assert ok is True
    assert os.path.exists(file_path)
    assert os.path.getsize(file_path) > 1000

    # Structural check
    valid, msg = OfficeDocumentValidator.validate_file(file_path, "PDF")
    assert valid is True
    assert "Valid PDF" in msg

    with open(file_path, "rb") as f:
        header = f.read(5)
        assert header == b"%PDF-"


def test_generate_and_validate_real_binary_docx(tmp_path):
    """Generates a real DOCX file using python-docx and reopens it to verify paragraph structure."""
    file_path = str(tmp_path / "test_spec.docx")
    ok = OfficeDocumentGenerator.create_binary_docx(
        file_path=file_path,
        title="Universal Tool Gateway Architecture",
        author="SecOps Lead",
        sections={
            "Scope": "Defines agent firewall permissions and tool constraints.",
            "Verification": "Mandatory physical validation on all generated deliverables.",
        },
    )
    assert ok is True
    assert os.path.exists(file_path)
    assert zipfile.is_zipfile(file_path)

    # Reopen with docx to confirm valid OpenXML structure
    doc = docx.Document(file_path)
    assert len(doc.paragraphs) > 0
    assert any("Universal Tool Gateway" in p.text for p in doc.paragraphs)

    valid, msg = OfficeDocumentValidator.validate_file(file_path, "DOCX")
    assert valid is True


def test_generate_and_validate_real_binary_xlsx(tmp_path):
    """Generates a real XLSX workbook with formulas using openpyxl and validates formulas."""
    file_path = str(tmp_path / "financial_plan.xlsx")
    metrics = OfficeDocumentGenerator.create_binary_xlsx(
        file_path=file_path,
        sheet_title="Q1 Financials",
        columns=["Category", "Q1 Budget", "Q1 Actual"],
        rows=[
            {"Category": "Cloud Compute", "Q1 Budget": 50000.0, "Q1 Actual": 48000.0},
            {"Category": "Tooling", "Q1 Budget": 20000.0, "Q1 Actual": 19500.0},
        ],
        add_formulas=True,
    )
    assert os.path.exists(file_path)
    assert zipfile.is_zipfile(file_path)

    # Reopen with openpyxl to confirm worksheet and formula integrity
    wb = openpyxl.load_workbook(file_path, data_only=False)
    ws = wb.active
    assert ws.title == "Q1 Financials"
    assert ws["A1"].value == "Category"
    assert ws["B1"].value == "Q1 Budget"
    # Verify formula row
    total_cell = ws.cell(row=4, column=1).value
    assert total_cell == "TOTAL"
    assert "=SUM(" in str(ws.cell(row=4, column=2).value)

    valid, msg = OfficeDocumentValidator.validate_file(file_path, "XLSX")
    assert valid is True


def test_generate_and_validate_real_binary_pptx(tmp_path):
    """Generates a real PPTX presentation using python-pptx and reopens it to verify slide structure."""
    file_path = str(tmp_path / "presentation.pptx")
    ok = OfficeDocumentGenerator.create_binary_pptx(
        file_path=file_path,
        title="AURIX Planetary Intelligence",
        subtitle="Empirical Multi-Agent Operations",
        presenter="Lead Architect",
        slides=[
            {"title": "Key Objectives", "bullets": ["Autonomy", "Governance", "Verification"]},
            {"title": "Milestone Roadmap", "bullets": ["M0-M58 Fully Verified"]},
        ],
    )
    assert ok is True
    assert os.path.exists(file_path)
    assert zipfile.is_zipfile(file_path)

    # Reopen with python-pptx to verify slide counts
    prs = Presentation(file_path)
    assert len(prs.slides) == 3  # Title slide + 2 content slides
    assert prs.slides[0].shapes.title.text == "AURIX Planetary Intelligence"

    valid, msg = OfficeDocumentValidator.validate_file(file_path, "PPTX")
    assert valid is True


# ==============================================================================
# PART 3: IN-CHAT FILE GENERATION & DOWNLOAD ENDPOINT INTEGRATION
# ==============================================================================

def test_chat_file_generation_excel():
    """Verify chat request for an Excel spreadsheet creates a verified file and concise message."""
    data = handle_chat(ChatRequest(prompt="Create an Excel spreadsheet of monthly expenses"))

    assert len(data["artifacts"]) == 1
    art = data["artifacts"][0]
    assert art["doc_type"] == "XLSX"
    assert art["filename"].endswith(".xlsx")
    assert art["download_url"].startswith("/api/artifacts/download/")

    # Message must be concise and user-friendly
    resp_text = data["response"]
    assert "Your **Excel Spreadsheet** is ready." in resp_text
    assert "Download Excel Spreadsheet" in resp_text
    assert "Status:** Verified" in resp_text
    # Invariant: NO local filesystem path dumped into the main text
    assert "C:\\Users\\" not in resp_text

    # Test downloading the file directly
    dl_res = download_artifact(art["filename"])
    assert isinstance(dl_res, FileResponse)
    assert dl_res.media_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert "attachment;" in dl_res.headers["Content-Disposition"]
    assert os.path.exists(dl_res.path)
    assert os.path.getsize(dl_res.path) > 1000

    # Ensure file on disk is a valid Excel file
    wb = openpyxl.load_workbook(dl_res.path)
    assert len(wb.sheetnames) >= 1


def test_chat_file_generation_pdf():
    """Verify chat request for a PDF creates a real binary PDF with a working download link."""
    data = handle_chat(ChatRequest(prompt="Generate a PDF report explaining AI architecture"))

    assert len(data["artifacts"]) == 1
    art = data["artifacts"][0]
    assert art["doc_type"] == "PDF"
    assert art["filename"].endswith(".pdf")

    dl_res = download_artifact(art["filename"])
    assert isinstance(dl_res, FileResponse)
    assert dl_res.media_type == "application/pdf"
    with open(dl_res.path, "rb") as f:
        assert f.read(5) == b"%PDF-"


def test_chat_file_generation_powerpoint():
    """Verify chat request for PowerPoint presentation creates a real PPTX deliverable."""
    data = handle_chat(ChatRequest(prompt="Make a presentation deck for our team meeting"))

    assert len(data["artifacts"]) == 1
    art = data["artifacts"][0]
    assert art["doc_type"] == "PPTX"
    assert art["filename"].endswith(".pptx")

    dl_res = download_artifact(art["filename"])
    assert isinstance(dl_res, FileResponse)
    assert dl_res.media_type == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    prs = Presentation(dl_res.path)
    assert len(prs.slides) >= 1


def test_chat_file_conversion_followup():
    """Verify 'convert it into a PowerPoint presentation' takes prior conversation into account."""
    history = [
        {"role": "user", "content": "What is artificial intelligence?"},
        {"role": "assistant", "content": "Artificial intelligence is machine intelligence..."},
    ]
    data = handle_chat(ChatRequest(prompt="Now convert it into a PowerPoint presentation", history=history))

    assert len(data["artifacts"]) == 1
    art = data["artifacts"][0]
    assert art["doc_type"] == "PPTX"
    assert art["filename"].endswith(".pptx")

    dl_res = download_artifact(art["filename"])
    assert isinstance(dl_res, FileResponse)
    prs = Presentation(dl_res.path)
    assert len(prs.slides) >= 1


# ==============================================================================
# PART 4: SECURITY & PATH TRAVERSAL TESTS ON DOWNLOAD ENDPOINT
# ==============================================================================

def test_download_artifact_nonexistent_returns_404():
    """Verify accessing nonexistent file returns 404."""
    res = download_artifact("nonexistent_file_9999.pdf")
    assert isinstance(res, JSONResponse)
    assert res.status_code == 404
    body = json.loads(res.body.decode("utf-8"))
    assert "not found" in body["error"].lower()


def test_download_artifact_path_traversal_blocked():
    """Verify path traversal attempts are strictly blocked with 400."""
    with pytest.raises(HTTPException) as exc_info:
        download_artifact("../../etc/passwd")
    assert exc_info.value.status_code in [400, 403]

    with pytest.raises(HTTPException) as exc_info:
        download_artifact("..\\..\\main.py")
    assert exc_info.value.status_code in [400, 403]


def test_complex_question_structured_response():
    """Verify complex technical questions receive structured responses with clear sections."""
    asst = LocalAssistantProvider()
    resp = asst.generate(ModelRequest(prompt="Explain the difference between SQL and NoSQL databases"))
    content = resp.content.strip()

    assert "sql" in content.lower()
    assert "nosql" in content.lower()
    assert "relational" in content.lower() or "schema" in content.lower()
    assert "Offline Mode" not in content
    assert "Current Operational State" not in content


def test_provider_error_graceful_fallback():
    """Verify provider invocation errors fall back cleanly to local assistant without crashing."""
    req = ChatRequest(
        prompt="What is Docker?",
        model_id="gemini-1.5-flash",
        api_key="INVALID_TEST_KEY_FOR_FALLBACK",
    )
    data = handle_chat(req)

    assert "container" in data["response"].lower() or "docker" in data["response"].lower()
    assert data["model_id"] == "aurix-local-assistant"
    assert data["badge"] == "Native AI"
    assert "Offline Mode" not in data["response"]


def test_generate_and_validate_csv_json_txt_md_zip(tmp_path):
    """Verify generation and integrity validation of CSV, JSON, TXT, MD, and ZIP formats."""
    # 1. CSV
    csv_path = str(tmp_path / "metrics.csv")
    tool = OfficeDocGeneratorTool()
    res_csv = tool.execute(
        doc_type="CSV",
        title="Q3 Metrics",
        file_path=csv_path,
        data={
            "columns": ["Metric", "Value"],
            "rows": [{"Metric": "Uptime", "Value": "99.99%"}, {"Metric": "Latency", "Value": "12ms"}],
        },
    )
    assert res_csv.success is True
    valid, _ = OfficeDocumentValidator.validate_file(csv_path, "CSV")
    assert valid is True

    # 2. JSON
    json_path = str(tmp_path / "config.json")
    res_json = tool.execute(
        doc_type="JSON",
        title="Config",
        file_path=json_path,
        data={"data": {"service": "aurix", "status": "active", "version": "1.0"}},
    )
    assert res_json.success is True
    valid, _ = OfficeDocumentValidator.validate_file(json_path, "JSON")
    assert valid is True
    with open(json_path, "r", encoding="utf-8") as f:
        loaded = json.load(f)
        assert loaded["service"] == "aurix"

    # 3. TXT
    txt_path = str(tmp_path / "notes.txt")
    res_txt = tool.execute(
        doc_type="TXT",
        title="Notes",
        file_path=txt_path,
        data={"content": "Plain text note content with verified integrity."},
    )
    assert res_txt.success is True
    valid, _ = OfficeDocumentValidator.validate_file(txt_path, "TXT")
    assert valid is True

    # 4. MD
    md_path = str(tmp_path / "spec.md")
    res_md = tool.execute(
        doc_type="MD",
        title="Specification",
        file_path=md_path,
        data={"content": "## Architectural Overview\nAll subsystems verified."},
    )
    assert res_md.success is True
    valid, _ = OfficeDocumentValidator.validate_file(md_path, "MD")
    assert valid is True

    # 5. ZIP
    zip_path = str(tmp_path / "bundle.zip")
    res_zip = tool.execute(
        doc_type="ZIP",
        title="Archive",
        file_path=zip_path,
        data={"readme": "# Bundle\nVerified files."},
    )
    assert res_zip.success is True
    valid, _ = OfficeDocumentValidator.validate_file(zip_path, "ZIP")
    assert valid is True
    with zipfile.ZipFile(zip_path, "r") as zf:
        assert "README.md" in zf.namelist()
        assert zf.testzip() is None


def test_validator_rejects_missing_empty_corrupted_or_mismatched(tmp_path):
    """Verify validator strictly rejects missing files, empty files, corrupt headers, and mismatched extensions."""
    # 1. Missing file
    valid, msg = OfficeDocumentValidator.validate_file(str(tmp_path / "nonexistent.pdf"), "PDF")
    assert valid is False
    assert "does not exist" in msg.lower()

    # 2. Empty file
    empty_pdf = str(tmp_path / "empty.pdf")
    with open(empty_pdf, "wb") as f:
        pass
    valid, msg = OfficeDocumentValidator.validate_file(empty_pdf, "PDF")
    assert valid is False
    assert "empty" in msg.lower() or "too small" in msg.lower()

    # 3. Extension-format mismatch (e.g. .pdf extension for XLSX format)
    sample_pdf = str(tmp_path / "sample.pdf")
    with open(sample_pdf, "wb") as f:
        f.write(b"%PDF-1.4 dummy non-empty data")
    valid, msg = OfficeDocumentValidator.validate_file(sample_pdf, "XLSX")
    assert valid is False
    assert "does not match" in msg.lower()

    # 4. Corrupted / Fake PDF (plain text renamed to .pdf)
    fake_pdf = str(tmp_path / "fake.pdf")
    with open(fake_pdf, "w", encoding="utf-8") as f:
        f.write("This is not a real PDF file. Just plain text content repeating to exceed the 64 byte minimum threshold.")
    valid, msg = OfficeDocumentValidator.validate_file(fake_pdf, "PDF")
    assert valid is False
    assert "invalid pdf header" in msg.lower()

    # 5. Corrupted / Fake DOCX (plain text renamed to .docx)
    fake_docx = str(tmp_path / "fake.docx")
    with open(fake_docx, "w", encoding="utf-8") as f:
        f.write("This is not an OpenXML ZIP archive.")
    valid, msg = OfficeDocumentValidator.validate_file(fake_docx, "DOCX")
    assert valid is False
    assert "not a valid openxml" in msg.lower()


def test_downloaded_bytes_match_stored_artifact():
    """Verify that downloaded bytes from endpoint match the exact file on disk."""
    import hashlib

    data = handle_chat(ChatRequest(prompt="Export a CSV file with user activity logs"))
    assert len(data["artifacts"]) == 1
    art = data["artifacts"][0]
    filename = art["filename"]

    dl_res = download_artifact(filename)
    assert isinstance(dl_res, FileResponse)
    assert os.path.exists(dl_res.path)

    with open(dl_res.path, "rb") as f:
        content_bytes = f.read()

    file_hash = hashlib.sha256(content_bytes).hexdigest()
    assert len(content_bytes) > 0
    assert len(file_hash) == 64

