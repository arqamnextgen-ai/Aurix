"""Multimodal Generation Engine for Aurix.

Provides unified synthesis of diagrams, visual specs, copy, and multi-asset
media packages from high-level user intent.
"""

import time
import uuid
from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class Modality(str, Enum):
    """Supported content modalities."""
    TEXT = "TEXT"
    DIAGRAM = "DIAGRAM"
    IMAGE = "IMAGE"
    DOCUMENT = "DOCUMENT"
    AUDIO = "AUDIO"


class MultimodalRequest(BaseModel):
    """Request contract for generating multimodal content."""
    request_id: str = Field(default_factory=lambda: f"mm-req-{uuid.uuid4().hex[:8]}")
    intent: str
    target_modality: Modality
    parameters: Dict[str, Any] = Field(default_factory=dict)
    style: str = "professional"
    output_format: str = "markdown"


class MultimodalArtifact(BaseModel):
    """Structured generated multimodal asset."""
    artifact_id: str = Field(default_factory=lambda: f"art-{uuid.uuid4().hex[:8]}")
    modality: Modality
    title: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)


class MultimodalGenerator:
    """Generates diagrams, text copy, visual prompt specs, and bundled media packages."""

    def generate(self, request: MultimodalRequest) -> MultimodalArtifact:
        """Processes request and yields a validated multimodal artifact."""
        mod = request.target_modality

        if mod == Modality.DIAGRAM:
            return self._generate_diagram(request)
        elif mod == Modality.IMAGE:
            return self._generate_image_spec(request)
        elif mod == Modality.DOCUMENT:
            return self._generate_document_asset(request)
        else:  # Modality.TEXT
            return self._generate_text_copy(request)

    def _generate_diagram(self, request: MultimodalRequest) -> MultimodalArtifact:
        """Synthesizes structured Mermaid architecture diagrams."""
        diag_type = request.parameters.get("diagram_type", "graph TD")
        title = request.parameters.get("title", f"Diagram for {request.intent}")
        nodes = request.parameters.get("nodes", [
            ("Client", "ToolGateway"),
            ("ToolGateway", "AgentRuntime"),
            ("AgentRuntime", "Verification"),
        ])

        mermaid_lines = [f"```mermaid\n{diag_type}"]
        for edge in nodes:
            if isinstance(edge, (list, tuple)) and len(edge) == 2:
                mermaid_lines.append(f"    {edge[0]} --> {edge[1]}")
            else:
                mermaid_lines.append(f"    {edge}")
        mermaid_lines.append("```")

        content = "\n".join(mermaid_lines)
        return MultimodalArtifact(
            modality=Modality.DIAGRAM,
            title=title,
            content=content,
            metadata={"format": "mermaid", "nodes_count": len(nodes)},
        )

    def _generate_image_spec(self, request: MultimodalRequest) -> MultimodalArtifact:
        """Generates detailed diffusion visual specifications and layout prompts."""
        subject = request.parameters.get("subject", request.intent)
        aspect_ratio = request.parameters.get("aspect_ratio", "16:9")
        color_palette = request.parameters.get("palette", "deep navy, cyan accents, glassmorphic glow")

        prompt = (
            f"High-end cinematic 3D render of {subject}, {request.style} aesthetic, "
            f"color palette: {color_palette}, ultra-detailed, 8k resolution, octane render."
        )

        svg_placeholder = (
            f"<svg xmlns='http://www.w3.org/2000/svg' width='800' height='450' viewBox='0 0 800 450'>"
            f"<rect width='100%' height='100%' fill='#0B1120'/>"
            f"<text x='50%' y='50%' font-family='sans-serif' font-size='24' fill='#38BDF8' "
            f"text-anchor='middle'>{subject}</text></svg>"
        )

        return MultimodalArtifact(
            modality=Modality.IMAGE,
            title=f"Visual Asset Spec: {subject}",
            content=prompt,
            metadata={
                "aspect_ratio": aspect_ratio,
                "svg_preview": svg_placeholder,
                "palette": color_palette,
            },
        )

    def _generate_document_asset(self, request: MultimodalRequest) -> MultimodalArtifact:
        """Synthesizes structured documentation artifacts."""
        title = request.parameters.get("title", f"Report: {request.intent}")
        body = request.parameters.get("body", "Comprehensive operational findings and synthesis.")

        doc_content = f"# {title}\n\n**Generated for Intent**: {request.intent}\n\n{body}\n"
        return MultimodalArtifact(
            modality=Modality.DOCUMENT,
            title=title,
            content=doc_content,
            metadata={"word_count": len(doc_content.split())},
        )

    def _generate_text_copy(self, request: MultimodalRequest) -> MultimodalArtifact:
        """Synthesizes marketing, technical, or announcement text copy."""
        title = request.parameters.get("title", f"Copy: {request.intent}")
        tone = request.style
        copy_text = (
            f"Announcing {request.intent}. Engineered with uncompromising precision and "
            f"autonomous reliability. Tone: {tone.capitalize()}."
        )
        return MultimodalArtifact(
            modality=Modality.TEXT,
            title=title,
            content=copy_text,
            metadata={"tone": tone},
        )

    def compose_media_package(self, campaign_name: str, topic: str) -> Dict[str, MultimodalArtifact]:
        """Creates a synchronized multi-asset media package (copy, poster spec, diagram, and doc)."""
        package = {}

        # 1. Headline / Text Copy
        req_text = MultimodalRequest(
            intent=f"{campaign_name}: {topic}",
            target_modality=Modality.TEXT,
            parameters={"title": f"{campaign_name} Key Messaging"},
            style="persuasive",
        )
        package["copy"] = self.generate(req_text)

        # 2. Visual Spec / Poster
        req_img = MultimodalRequest(
            intent=topic,
            target_modality=Modality.IMAGE,
            parameters={"subject": f"{campaign_name} Hero Banner", "aspect_ratio": "16:9"},
        )
        package["banner_spec"] = self.generate(req_img)

        # 3. Architecture Diagram
        req_diag = MultimodalRequest(
            intent=topic,
            target_modality=Modality.DIAGRAM,
            parameters={
                "title": f"{topic} System Topology",
                "nodes": [
                    ("UserGoal", "MasterOrchestrator"),
                    ("MasterOrchestrator", "FleetCluster"),
                    ("FleetCluster", "VerificationProof"),
                ],
            },
        )
        package["topology_diagram"] = self.generate(req_diag)

        # 4. Executive Specification Document
        req_doc = MultimodalRequest(
            intent=topic,
            target_modality=Modality.DOCUMENT,
            parameters={
                "title": f"{campaign_name} Executive Dossier",
                "body": f"Complete multi-asset verification specification for {topic}.",
            },
        )
        package["dossier"] = self.generate(req_doc)

        return package
