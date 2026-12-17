"""Unit test for AURIX Chat and CognitiveResponseEngine."""

import pytest
from aurix.models.cognitive_engine import CognitiveResponseEngine
from aurix.server import handle_chat, ChatRequest


def test_java_hello_world_response():
    resp, reasoning = CognitiveResponseEngine.generate_response("java me code likho hello world ka")
    assert "public class HelloWorld" in resp
    assert "System.out.println" in resp
    assert "javac HelloWorld.java" in resp
    assert len(reasoning) > 0


def test_python_prime_response():
    resp, reasoning = CognitiveResponseEngine.generate_response("python me prime number check karne ka code likho")
    assert "def is_prime" in resp or "prime" in resp.lower()
    assert len(reasoning) > 0


def test_aurix_concept_explanation():
    resp, reasoning = CognitiveResponseEngine.generate_response("aurix kya hai")
    assert "AURIX" in resp
    assert "M0" in resp or "Autonomous" in resp
    assert len(reasoning) > 0


def test_handle_chat_endpoint_integration():
    req = ChatRequest(prompt="java me code likho hello world ka", model_id="aurix-apex-opus")
    res = handle_chat(req)
    assert res["model_id"] == "aurix-apex-opus"
    assert "public class HelloWorld" in res["response"]
    assert "javac HelloWorld.java" in res["response"]
    assert len(res["reasoning_steps"]) > 0
    assert res["tokens_used"] > 0


def test_openai_compatible_endpoint():
    from aurix.server import openai_chat_completions, OpenAIChatCompletionRequest, OpenAIChatMessage
    req = OpenAIChatCompletionRequest(messages=[OpenAIChatMessage(role="user", content="Write Java Hello World")])
    res = openai_chat_completions(req)
    assert res["object"] == "chat.completion"
    assert "choices" in res
    assert len(res["choices"]) > 0
    assert "public class HelloWorld" in res["choices"][0]["message"]["content"]
    assert "usage" in res


def test_api_key_generation():
    from aurix.server import generate_api_key, KeyGenRequest
    res = generate_api_key(KeyGenRequest(tier="business"))
    assert res["api_key"].startswith("aurix-biz-sk-")
    assert res["rpm_limit"] == 1000
    assert res["status"] == "ACTIVE"
