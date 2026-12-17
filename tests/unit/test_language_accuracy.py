import pytest
from aurix.server import handle_chat, ChatRequest

def test_c_hello_world_accuracy():
    req = ChatRequest(prompt="write hello world code in C", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```c" in content
    assert "#include <stdio.h>" in content
    assert "printf(\"Hello, World!\\n\");" in content
    assert "print(\"Hello, World!\")" not in content
    assert "Plan Notice:" not in content

def test_java_hello_world_accuracy():
    req = ChatRequest(prompt="write hello world in Java", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```java" in content
    assert "public class Main" in content or "public class HelloWorld" in content
    assert "System.out.println(\"Hello, World!\");" in content

def test_cpp_hello_world_accuracy():
    req = ChatRequest(prompt="write hello world in C++", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```cpp" in content
    assert "#include <iostream>" in content
    assert "std::cout" in content

def test_rust_hello_world_accuracy():
    req = ChatRequest(prompt="write hello world in Rust", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```rust" in content
    assert "fn main()" in content
    assert "println!(\"Hello, World!\");" in content

def test_go_hello_world_accuracy():
    req = ChatRequest(prompt="write hello world in Go", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```go" in content
    assert "package main" in content
    assert "fmt.Println(\"Hello, World!\")" in content

def test_c_prime_number():
    req = ChatRequest(prompt="check prime number in C", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```c" in content
    assert "bool is_prime" in content

def test_c_binary_search():
    req = ChatRequest(prompt="binary search in C", model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```c" in content
    assert "int binary_search" in content

def test_followup_language_switch():
    history = [
        {"role": "user", "content": "write hello world in Python"},
        {"role": "assistant", "content": "```python\nprint(\"Hello, World!\")\n```"}
    ]
    req = ChatRequest(prompt="now write the same code in Java", history=history, model_id="aurix.origin.1.0")
    res = handle_chat(req)
    content = res["response"]
    assert "```java" in content
    assert "System.out.println" in content
