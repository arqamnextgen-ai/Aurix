"""Unit tests for aurix.multimodal.generator."""

from aurix.multimodal.generator import (
    MultimodalGenerator,
    MultimodalRequest,
    Modality,
)


def test_multimodal_diagram_generation():
    generator = MultimodalGenerator()
    req = MultimodalRequest(
        intent="Generate System Topology",
        target_modality=Modality.DIAGRAM,
        parameters={
            "title": "Kernel Topology",
            "nodes": [("User", "Gateway"), ("Gateway", "Engine"), ("Engine", "Sandbox")],
        },
    )

    art = generator.generate(req)
    assert art.modality == Modality.DIAGRAM
    assert art.title == "Kernel Topology"
    assert "```mermaid" in art.content
    assert "User --> Gateway" in art.content
    assert "Engine --> Sandbox" in art.content


def test_multimodal_image_spec():
    generator = MultimodalGenerator()
    req = MultimodalRequest(
        intent="Autonomous Fleet Cyber Operations",
        target_modality=Modality.IMAGE,
        parameters={"subject": "Cyber Security Control Room", "aspect_ratio": "16:9"},
        style="futuristic dark mode",
    )

    art = generator.generate(req)
    assert art.modality == Modality.IMAGE
    assert "Cyber Security Control Room" in art.content
    assert "futuristic dark mode" in art.content
    assert art.metadata["aspect_ratio"] == "16:9"
    assert "<svg" in art.metadata["svg_preview"]


def test_multimodal_media_package_composition():
    generator = MultimodalGenerator()
    package = generator.compose_media_package(
        campaign_name="AURIX Launch",
        topic="Autonomous Code Remediation",
    )

    assert "copy" in package
    assert "banner_spec" in package
    assert "topology_diagram" in package
    assert "dossier" in package


    assert package["copy"].modality == Modality.TEXT
    assert package["banner_spec"].modality == Modality.IMAGE
    assert package["topology_diagram"].modality == Modality.DIAGRAM
    assert package["dossier"].modality == Modality.DOCUMENT
