"""Unit tests for aurix.tools.doc_tools."""

from aurix.tools.doc_tools import DocProcessorTool, DocumentFormat


def test_doc_generate_markdown():
    tool = DocProcessorTool()
    res = tool.execute(
        action="GENERATE",
        doc_format=DocumentFormat.MARKDOWN.value,
        title="AURIX Architecture Spec",
        sections={
            "Overview": "This is the system overview.",
            "Components": "Kernel, Gateway, Memory, Verifier.",
        },
    )

    assert res.success is True
    assert "# AURIX Architecture Spec" in res.output
    assert "## Overview" in res.output
    assert "## Components" in res.output


def test_doc_generate_and_parse_json():
    tool = DocProcessorTool()
    gen_res = tool.execute(
        action="GENERATE",
        doc_format=DocumentFormat.JSON.value,
        title="Config Blueprint",
        sections={"version": "2.0"},
        content={"nodes": 3, "active": True},
    )
    assert gen_res.success is True

    # Parse back
    parse_res = tool.execute(
        action="PARSE",
        doc_format=DocumentFormat.JSON.value,
        content=gen_res.output,
    )
    assert parse_res.success is True
    assert parse_res.output["title"] == "Config Blueprint"
    assert parse_res.output["data"]["nodes"] == 3


def test_doc_generate_yaml():
    tool = DocProcessorTool()
    res = tool.execute(
        action="GENERATE",
        doc_format=DocumentFormat.YAML.value,
        title="Manifest",
        sections={"tier": "HIGH"},
    )
    assert res.success is True
    assert "title: Manifest" in res.output
