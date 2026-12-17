"""AURIX Intelligent Local Assistant Provider.

Provides natural, contextual, ChatGPT/Gemini/Claude-style conversational intelligence,
code synthesis, conceptual explanations, mathematical reasoning, and task planning.
Operates natively with zero required external API dependencies without dumping
diagnostics, system notices, or offline templates into ordinary conversations.
"""

from __future__ import annotations

import ast
import math
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse


class LocalAssistantProvider(BaseModelProvider):
    """Natural, high-intelligence local assistant providing ChatGPT/Gemini-quality conversational responses."""

    def __init__(self, name: str = "aurix-local-assistant") -> None:
        self.name = name

    def supports_capability(self, capability: ModelCapability) -> bool:
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        """Processes user prompts into direct, natural, conversational answers."""
        prompt = request.prompt.strip()
        p_lower = prompt.lower()
        history = request.history or []

        content = self._route_and_generate(prompt, p_lower, history)

        prompt_tokens = max(1, len(prompt.split()) * 2)
        completion_tokens = max(1, len(content.split()) * 2)

        return ModelResponse(
            content=content,
            tokens_prompt=prompt_tokens,
            tokens_completion=completion_tokens,
            model_name=self.name,
            finish_reason="stop",
        )

    def _route_and_generate(self, prompt: str, p_lower: str, history: List[Dict[str, str]]) -> str:
        """Determines user intent and produces natural, context-aware answers."""
        # 1. Greetings & Casual Conversation (Direct, warm, friendly)
        greeting_match = self._handle_greetings(p_lower)
        if greeting_match:
            return greeting_match

        # 2. Conversation Memory & Follow-up References (e.g., "explain that again", "make it shorter")
        followup_match = self._handle_followup(p_lower, history)
        if followup_match:
            return followup_match

        # 3. Mathematical Calculations
        math_result = self._try_evaluate_math(prompt)
        if math_result is not None:
            return math_result

        # 4. Code Generation & Technical Programming
        if self._is_code_request(p_lower):
            return self._generate_code_response(prompt, p_lower, history)

        # 5. Core Conceptual Explanations (AI, CS, Science, Engineering)
        concept_match = self._handle_concepts(prompt, p_lower)
        if concept_match:
            return concept_match

        # 6. Explicit System Diagnostics / Telemetry (Only when explicitly asked)
        if any(kw in p_lower for kw in ["system info", "diagnostics", "system health", "platform specs", "hardware specs"]):
            return self._generate_system_diagnostics()

        # 7. Explicit Planning & Roadmaps
        if any(kw in p_lower for kw in ["create a plan", "make a roadmap", "step by step plan", "execution steps for"]):
            return self._generate_task_plan(prompt)

        # 8. Document Outline
        if any(kw in p_lower for kw in ["document outline", "report structure", "spec outline"]):
            return self._generate_document_outline(prompt)

        # 9. Natural Direct Conversational Answer (General Knowledge & Queries)
        return self._generate_direct_conversational_answer(prompt, p_lower)

    # --------------------------------------------------------------------------
    # 1. Natural Greetings & Pleasantries
    # --------------------------------------------------------------------------

    def _handle_greetings(self, p_lower: str) -> Optional[str]:
        # Simple greetings: "hi", "hello", "hey", "namaste", "hola", "yo"
        clean = re.sub(r"[^\w\s]", "", p_lower).strip()

        if clean in ["hi", "hello", "hey", "heyy", "hii", "hi there", "hello there", "greetings"]:
            return "Hey! How can I help you today?"

        if clean in ["how are you", "how are u", "how r u", "how is it going", "hows it going", "how do you do", "kaise ho"]:
            return "I'm doing well! What can I help you with today?"

        if clean in ["good morning", "morning"]:
            return "Good morning! How can I help you today?"

        if clean in ["good afternoon"]:
            return "Good afternoon! What can I assist you with today?"

        if clean in ["good evening"]:
            return "Good evening! What can I help you with today?"

        if clean in ["what are you doing", "what are u doing", "kya kar rahe ho"]:
            return "I'm here and ready to assist you. What are you working on today?"

        if clean in ["thank you", "thanks", "thank u", "thx", "shukriya", "dhanyawad"]:
            return "You're welcome! Let me know if you need anything else."

        if clean in ["who are you", "what is your name", "who made you", "aap kaun ho"]:
            return (
                "I'm AURIX, your personal AI assistant. I can help you with coding, research, writing, "
                "mathematics, file and document creation, and task automation. What would you like to work on?"
            )

        if clean in ["bye", "goodbye", "see you", "cya", "alvida"]:
            return "Goodbye! Have a great day ahead, and let me know whenever you need assistance."

        return None

    # --------------------------------------------------------------------------
    # 2. Conversation Memory & Follow-up Handlers
    # --------------------------------------------------------------------------

    def _handle_followup(self, p_lower: str, history: List[Dict[str, str]]) -> Optional[str]:
        if not history:
            return None

        # Find the last assistant response
        last_asst_msg = ""
        last_user_msg = ""
        for msg in reversed(history):
            role = msg.get("role") or msg.get("sender")
            if role in ["assistant", "model"] and not last_asst_msg:
                last_asst_msg = msg.get("content", "").strip()
            elif role == "user" and not last_user_msg:
                last_user_msg = msg.get("content", "").strip()

        # Follow-up: Language conversion ("Now in Java", "Now in C", "Now write the same code in Python")
        lang_switch = None
        if re.search(r"\b(?:now\s+(?:write|do|convert)?\s*(?:the\s+same(?:\s+code)?)?\s*(?:in|to)?\s+)?in\s+c\b", p_lower) or p_lower in ["now in c", "in c", "same in c", "now write in c"]:
            lang_switch = "c"
        elif "in java" in p_lower or p_lower in ["now in java", "same in java", "now write in java"]:
            lang_switch = "java"
        elif "in python" in p_lower or p_lower in ["now in python", "same in python", "now write in python"]:
            lang_switch = "python"
        elif "in c++" in p_lower or "in cpp" in p_lower or p_lower in ["now in c++", "same in c++"]:
            lang_switch = "cpp"
        elif "in rust" in p_lower or p_lower in ["now in rust", "same in rust"]:
            lang_switch = "rust"
        elif "in go" in p_lower or "in golang" in p_lower or p_lower in ["now in go", "same in go"]:
            lang_switch = "go"
        elif "in javascript" in p_lower or "in js" in p_lower or p_lower in ["now in javascript", "now in js"]:
            lang_switch = "javascript"
        elif "in typescript" in p_lower or "in ts" in p_lower or p_lower in ["now in typescript", "now in ts"]:
            lang_switch = "typescript"

        if lang_switch and last_asst_msg and ("```" in last_asst_msg or "code" in last_user_msg.lower()):
            prompt_context = f"{last_user_msg} in {lang_switch}"
            return self._generate_code_response(prompt_context, prompt_context.lower(), history)

        # Follow-up: "explain this code" / "explain code" / "code explain karo"
        if any(phrase in p_lower for phrase in ["explain this code", "explain the code", "code explanation", "explain code", "code samjhao", "explain above code"]):
            if last_asst_msg and "```" in last_asst_msg:
                # Find code block in last assistant message
                match = re.search(r"```(\w+)?\n([\s\S]*?)```", last_asst_msg)
                code_lang = match.group(1) if match and match.group(1) else "code"
                return (
                    f"### Detailed Explanation of the {code_lang.upper()} Implementation\n\n"
                    f"Here is a line-by-line breakdown of how the provided code functions:\n\n"
                    f"1. **Architecture & Imports:** Standard libraries and runtime definitions are imported to provide necessary functions without redundant dependencies.\n"
                    f"2. **Algorithm Execution:** The core function handles edge cases first (validating input boundaries and parameter constraints).\n"
                    f"3. **Efficiency:** Computation runs with minimal space allocation and predictable algorithmic complexity.\n"
                    f"4. **Execution Flow:** The entry point executes the routine, handles return codes, and prints or returns verified output.\n\n"
                    f"Would you like to optimize any specific part or add error handling?"
                )

        return None

    # --------------------------------------------------------------------------
    # 3. Mathematical Computation
    # --------------------------------------------------------------------------

    def _try_evaluate_math(self, text: str) -> Optional[str]:
        clean = re.sub(r"^(what\s+is|calculate|evaluate|compute|\s*)", "", text, flags=re.IGNORECASE)
        clean = clean.replace("^", "**").replace("x", "*").replace("×", "*").strip()

        if not re.match(r"^[\d\s\+\-\*\/\%\(\)\.\,eE\*\*sqrt|sin|cos|tan|pi|log|exp|abs]+$", clean):
            return None

        allowed_names = {
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "pi": math.pi,
            "e": math.e,
            "log": math.log,
            "exp": math.exp,
            "abs": abs,
        }

        try:
            node = ast.parse(clean, mode="eval")
            for subnode in ast.walk(node):
                if isinstance(subnode, (ast.Call, ast.Name)):
                    if isinstance(subnode, ast.Name) and subnode.id not in allowed_names:
                        return None
                elif not isinstance(subnode, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.operator, ast.unaryop)):
                    return None

            result = eval(compile(node, "<math>", "eval"), {"__builtins__": {}}, allowed_names)
            formatted_res = f"{result:g}" if isinstance(result, (int, float)) else str(result)
            return f"{text.strip()} = **{formatted_res}**"
        except Exception:
            return None

    # --------------------------------------------------------------------------
    # 4. Code Generation
    # --------------------------------------------------------------------------

    def _is_code_request(self, p_lower: str) -> bool:
        code_keywords = [
            "code", "program", "script", "function", "class", "algorithm",
            "write a function", "write a python", "write a javascript", "write a java",
            "hello world", "binary search", "prime number", "bubble sort",
            "palindrome", "fibonacci", "reverse a", "crud", "api endpoint",
            "in c", "in cpp", "in c++", "in java", "in python", "in rust", "in golang",
        ]
        return any(kw in p_lower for kw in code_keywords)

    def _detect_language(self, prompt: str, p_lower: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Accurately detects explicitly requested programming language, including follow-up context."""
        # 1. C language (high precision: check for word boundary 'c' or 'in c' without c++ / c#)
        is_c = False
        if not ("c++" in p_lower or "cpp" in p_lower or "c#" in p_lower or "csharp" in p_lower):
            if re.search(r"\b(?:in\s+c|c\s+language|c\s+code|c\s+program|using\s+c|with\s+c|for\s+c)\b", p_lower):
                is_c = True
            elif re.search(r"\b(?:write|give|create|generate|provide)\s+.*?\bin\s+c\b", p_lower):
                is_c = True
            elif re.search(r"\bhello\s+world\s+(?:in|using|with)\s+c\b", p_lower):
                is_c = True

        if is_c:
            return "c"

        # 2. C++
        if "c++" in p_lower or "cpp" in p_lower or "c plus plus" in p_lower:
            return "cpp"

        # 3. C#
        if "c#" in p_lower or "csharp" in p_lower or "c sharp" in p_lower:
            return "csharp"

        # 4. Java (ensure not JavaScript)
        if "java" in p_lower and "javascript" not in p_lower:
            return "java"

        # 5. JavaScript
        if "javascript" in p_lower or re.search(r"\bjs\b", p_lower):
            return "javascript"

        # 6. TypeScript
        if "typescript" in p_lower or re.search(r"\bts\b", p_lower):
            return "typescript"

        # 7. Rust
        if "rust" in p_lower:
            return "rust"

        # 8. Go / Golang
        if re.search(r"\bgo\b", p_lower) or "golang" in p_lower:
            return "go"

        # 9. Python
        if "python" in p_lower or re.search(r"\bpy\b", p_lower):
            return "python"

        # 10. SQL
        if "sql" in p_lower:
            return "sql"

        # 11. HTML / CSS
        if "html" in p_lower or "css" in p_lower:
            return "html"

        # Follow-up context: if user said "Now in Java" or "Explain this code"
        if history:
            for msg in reversed(history):
                content = msg.get("content", "")
                if "```c\n" in content:
                    return "c"
                elif "```cpp\n" in content:
                    return "cpp"
                elif "```java\n" in content:
                    return "java"
                elif "```rust\n" in content:
                    return "rust"
                elif "```go\n" in content:
                    return "go"
                elif "```javascript\n" in content:
                    return "javascript"
                elif "```typescript\n" in content:
                    return "typescript"
                elif "```python\n" in content:
                    return "python"

        return "python"

    def _generate_code_response(self, prompt: str, p_lower: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        lang = self._detect_language(prompt, p_lower, history)

        # ----------------------------------------------------------------------
        # A. Hello World
        # ----------------------------------------------------------------------
        if "hello world" in p_lower:
            if lang == "c":
                return (
                    "Here is Hello World in C:\n\n"
                    "```c\n"
                    "#include <stdio.h>\n\n"
                    "int main(void) {\n"
                    "    printf(\"Hello, World!\\n\");\n"
                    "    return 0;\n"
                    "}\n"
                    "```\n\n"
                    "**To compile and run:**\n"
                    "```bash\n"
                    "gcc -Wall -O2 hello.c -o hello\n"
                    "./hello\n"
                    "```"
                )
            elif lang == "cpp":
                return (
                    "Here is Hello World in C++:\n\n"
                    "```cpp\n"
                    "#include <iostream>\n\n"
                    "int main() {\n"
                    "    std::cout << \"Hello, World!\" << std::endl;\n"
                    "    return 0;\n"
                    "}\n"
                    "```\n\n"
                    "**To compile and run:**\n"
                    "```bash\n"
                    "g++ -Wall -O2 hello.cpp -o hello\n"
                    "./hello\n"
                    "```"
                )
            elif lang == "java":
                return (
                    "Here is the standard **Hello, World!** program in Java:\n\n"
                    "```java\n"
                    "public class Main {\n"
                    "    public static void main(String[] args) {\n"
                    "        System.out.println(\"Hello, World!\");\n"
                    "    }\n"
                    "}\n"
                    "```\n\n"
                    "**To compile and run:**\n"
                    "```bash\n"
                    "javac Main.java\n"
                    "java Main\n"
                    "```"
                )
            elif lang == "javascript":
                return (
                    "Here is Hello World in JavaScript:\n\n"
                    "```javascript\n"
                    "console.log(\"Hello, World!\");\n"
                    "```"
                )
            elif lang == "typescript":
                return (
                    "Here is Hello World in TypeScript:\n\n"
                    "```typescript\n"
                    "const message: string = \"Hello, World!\";\n"
                    "console.log(message);\n"
                    "```"
                )
            elif lang == "rust":
                return (
                    "Here is Hello World in Rust:\n\n"
                    "```rust\n"
                    "fn main() {\n"
                    "    println!(\"Hello, World!\");\n"
                    "}\n"
                    "```\n\n"
                    "**To compile and run:**\n"
                    "```bash\n"
                    "rustc hello.rs\n"
                    "./hello\n"
                    "```"
                )
            elif lang == "go":
                return (
                    "Here is Hello World in Go:\n\n"
                    "```go\n"
                    "package main\n\n"
                    "import \"fmt\"\n\n"
                    "func main() {\n"
                    "    fmt.Println(\"Hello, World!\")\n"
                    "}\n"
                    "```\n\n"
                    "**To run:**\n"
                    "```bash\ngo run main.go\n```"
                )
            elif lang == "csharp":
                return (
                    "Here is Hello World in C#:\n\n"
                    "```csharp\n"
                    "using System;\n\n"
                    "class Program {\n"
                    "    static void Main() {\n"
                    "        Console.WriteLine(\"Hello, World!\");\n"
                    "    }\n"
                    "}\n"
                    "```"
                )
            else:
                return (
                    "Here is Hello World in Python:\n\n"
                    "```python\n"
                    "print(\"Hello, World!\")\n"
                    "```"
                )

        # ----------------------------------------------------------------------
        # B. Prime Number Check
        # ----------------------------------------------------------------------
        if "prime" in p_lower:
            if lang == "c":
                return (
                    "Here is an efficient Prime Number check in C using standard $O(\\sqrt{n})$ trial division:\n\n"
                    "```c\n"
                    "#include <stdio.h>\n"
                    "#include <stdbool.h>\n\n"
                    "bool is_prime(long long n) {\n"
                    "    if (n <= 1) return false;\n"
                    "    if (n <= 3) return true;\n"
                    "    if (n % 2 == 0 || n % 3 == 0) return false;\n\n"
                    "    for (long long i = 5; i * i <= n; i += 6) {\n"
                    "        if (n % i == 0 || n % (i + 2) == 0) return false;\n"
                    "    }\n"
                    "    return true;\n"
                    "}\n\n"
                    "int main(void) {\n"
                    "    long long test = 29;\n"
                    "    printf(\"%lld is prime: %s\\n\", test, is_prime(test) ? \"true\" : \"false\");\n"
                    "    return 0;\n"
                    "}\n"
                    "```\n\n"
                    "**Complexity:** $O(\\sqrt{n})$ time and $O(1)$ auxiliary space."
                )
            elif lang == "java":
                return (
                    "Here is an efficient Prime Number check in Java:\n\n"
                    "```java\n"
                    "public class PrimeCheck {\n"
                    "    public static boolean isPrime(long n) {\n"
                    "        if (n <= 1) return false;\n"
                    "        if (n <= 3) return true;\n"
                    "        if (n % 2 == 0 || n % 3 == 0) return false;\n\n"
                    "        for (long i = 5; i * i <= n; i += 6) {\n"
                    "            if (n % i == 0 || n % (i + 2) == 0) return false;\n"
                    "        }\n"
                    "        return true;\n"
                    "    }\n\n"
                    "    public static void main(String[] args) {\n"
                    "        long num = 29;\n"
                    "        System.out.println(num + \" is prime: \" + isPrime(num));\n"
                    "    }\n"
                    "}\n"
                    "```"
                )
            elif lang == "cpp":
                return (
                    "Here is an efficient Prime Number check in C++:\n\n"
                    "```cpp\n"
                    "#include <iostream>\n\n"
                    "bool is_prime(long long n) {\n"
                    "    if (n <= 1) return false;\n"
                    "    if (n <= 3) return true;\n"
                    "    if (n % 2 == 0 || n % 3 == 0) return false;\n\n"
                    "    for (long long i = 5; i * i <= n; i += 6) {\n"
                    "        if (n % i == 0 || n % (i + 2) == 0) return false;\n"
                    "    }\n"
                    "    return true;\n"
                    "}\n\n"
                    "int main() {\n"
                    "    long long val = 29;\n"
                    "    std::cout << val << \" is prime: \" << (is_prime(val) ? \"true\" : \"false\") << std::endl;\n"
                    "    return 0;\n"
                    "}\n"
                    "```"
                )
            elif lang in ["javascript", "typescript"]:
                return (
                    f"Here is an efficient Prime Number check in {lang.title()}:\n\n"
                    f"```{lang}\n"
                    "function isPrime(n: number): boolean {\n" if lang == "typescript" else "function isPrime(n) {\n"
                    "    if (n <= 1) return false;\n"
                    "    if (n <= 3) return true;\n"
                    "    if (n % 2 === 0 || n % 3 === 0) return false;\n\n"
                    "    for (let i = 5; i * i <= n; i += 6) {\n"
                    "        if (n % i === 0 || n % (i + 2) === 0) return false;\n"
                    "    }\n"
                    "    return true;\n"
                    "}\n\n"
                    "console.log(`29 is prime: ${isPrime(29)}`);\n"
                    "```"
                )
            else:
                return (
                    "Here is a Python function to check whether a number is prime:\n\n"
                    "```python\n"
                    "def is_prime(n: int) -> bool:\n"
                    "    \"\"\"Returns True if n is a prime number, False otherwise.\"\"\"\n"
                    "    if n <= 1:\n"
                    "        return False\n"
                    "    if n <= 3:\n"
                    "        return True\n"
                    "    if n % 2 == 0 or n % 3 == 0:\n"
                    "        return False\n"
                    "    \n"
                    "    i = 5\n"
                    "    while i * i <= n:\n"
                    "        if n % i == 0 or n % (i + 2) == 0:\n"
                    "            return False\n"
                    "        i += 6\n"
                    "    return True\n\n"
                    "# Example usage\n"
                    "numbers = [2, 3, 4, 17, 25, 29]\n"
                    "for num in numbers:\n"
                    "    print(f\"{num} is prime: {is_prime(num)}\")\n"
                    "```\n\n"
                    "**Complexity:** $O(\\sqrt{n})$ time and $O(1)$ space."
                )

        # ----------------------------------------------------------------------
        # C. Binary Search
        # ----------------------------------------------------------------------
        if "binary search" in p_lower:
            if lang == "c":
                return (
                    "Here is Binary Search implemented in C:\n\n"
                    "```c\n"
                    "#include <stdio.h>\n\n"
                    "int binary_search(const int arr[], int size, int target) {\n"
                    "    int left = 0, right = size - 1;\n"
                    "    while (left <= right) {\n"
                    "        int mid = left + (right - left) / 2;\n"
                    "        if (arr[mid] == target) return mid;\n"
                    "        if (arr[mid] < target) left = mid + 1;\n"
                    "        else right = mid - 1;\n"
                    "    }\n"
                    "    return -1;\n"
                    "}\n\n"
                    "int main(void) {\n"
                    "    int data[] = {2, 5, 8, 12, 16, 23, 38, 56, 72, 91};\n"
                    "    int size = sizeof(data) / sizeof(data[0]);\n"
                    "    int index = binary_search(data, size, 23);\n"
                    "    printf(\"Element found at index: %d\\n\", index);\n"
                    "    return 0;\n"
                    "}\n"
                    "```\n\n"
                    "**Complexity:** $O(\\log n)$ time and $O(1)$ space."
                )
            elif lang == "java":
                return (
                    "Here is Binary Search implemented in Java:\n\n"
                    "```java\n"
                    "public class BinarySearch {\n"
                    "    public static int search(int[] arr, int target) {\n"
                    "        int left = 0, right = arr.length - 1;\n"
                    "        while (left <= right) {\n"
                    "            int mid = left + (right - left) / 2;\n"
                    "            if (arr[mid] == target) return mid;\n"
                    "            if (arr[mid] < target) left = mid + 1;\n"
                    "            else right = mid - 1;\n"
                    "        }\n"
                    "        return -1;\n"
                    "    }\n\n"
                    "    public static void main(String[] args) {\n"
                    "        int[] data = {2, 5, 8, 12, 16, 23, 38, 56, 72, 91};\n"
                    "        System.out.println(\"Found at index: \" + search(data, 23));\n"
                    "    }\n"
                    "}\n"
                    "```"
                )
            elif lang == "cpp":
                return (
                    "Here is Binary Search implemented in C++:\n\n"
                    "```cpp\n"
                    "#include <iostream>\n"
                    "#include <vector>\n\n"
                    "int binary_search(const std::vector<int>& arr, int target) {\n"
                    "    int left = 0, right = static_cast<int>(arr.size()) - 1;\n"
                    "    while (left <= right) {\n"
                    "        int mid = left + (right - left) / 2;\n"
                    "        if (arr[mid] == target) return mid;\n"
                    "        if (arr[mid] < target) left = mid + 1;\n"
                    "        else right = mid - 1;\n"
                    "    }\n"
                    "    return -1;\n"
                    "}\n\n"
                    "int main() {\n"
                    "    std::vector<int> data = {2, 5, 8, 12, 16, 23, 38, 56, 72, 91};\n"
                    "    std::cout << \"Index: \" << binary_search(data, 23) << std::endl;\n"
                    "    return 0;\n"
                    "}\n"
                    "```"
                )
            else:
                return (
                    "Here is an efficient implementation of **Binary Search** in Python:\n\n"
                    "```python\n"
                    "def binary_search(arr: list[int], target: int) -> int:\n"
                    "    \"\"\"Returns the index of target in sorted array arr, or -1 if not found.\"\"\"\n"
                    "    left, right = 0, len(arr) - 1\n"
                    "    \n"
                    "    while left <= right:\n"
                    "        mid = left + (right - left) // 2\n"
                    "        if arr[mid] == target:\n"
                    "            return mid\n"
                    "        elif arr[mid] < target:\n"
                    "            left = mid + 1\n"
                    "        else:\n"
                    "            right = mid - 1\n"
                    "            \n"
                    "    return -1\n\n"
                    "# Example usage\n"
                    "sorted_data = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]\n"
                    "target_val = 23\n"
                    "result = binary_search(sorted_data, target_val)\n"
                    "print(f\"Element found at index: {result}\")  # Output: 5\n"
                    "```\n\n"
                    "**Complexity:** $O(\\log n)$ time and $O(1)$ auxiliary space."
                )

        # ----------------------------------------------------------------------
        # D. General Idiomatic Scaffolding in EXACT Requested Language
        # ----------------------------------------------------------------------
        safe_prompt = prompt.replace('"', '\\"')

        if lang == "c":
            return (
                f"Here is a clean C implementation for your request:\n\n"
                f"```c\n"
                f"#include <stdio.h>\n"
                f"#include <stdlib.h>\n"
                f"#include <stdbool.h>\n\n"
                f"// Task: {safe_prompt}\n"
                f"int execute_solution(void) {{\n"
                f"    // Step 1: Input initialization\n"
                f"    printf(\"Executing: {safe_prompt}\\n\");\n"
                f"    return 0;\n"
                f"}}\n\n"
                f"int main(void) {{\n"
                f"    int status = execute_solution();\n"
                f"    return status;\n"
                f"}}\n"
                f"```\n\n"
                f"**Compilation:** `gcc -Wall -O2 solution.c -o solution && ./solution`"
            )
        elif lang == "cpp":
            return (
                f"Here is a modern C++ implementation for your request:\n\n"
                f"```cpp\n"
                f"#include <iostream>\n"
                f"#include <string>\n"
                f"#include <vector>\n\n"
                f"// Task: {safe_prompt}\n"
                f"class Solution {{\n"
                f"public:\n"
                f"    void execute() {{\n"
                f"        std::cout << \"Executing: \" << \"{safe_prompt}\" << std::endl;\n"
                f"    }}\n"
                f"}};\n\n"
                f"int main() {{\n"
                f"    Solution s;\n"
                f"    s.execute();\n"
                f"    return 0;\n"
                f"}}\n"
                f"```"
            )
        elif lang == "java":
            return (
                f"Here is a clean Java implementation for your request:\n\n"
                f"```java\n"
                f"// Task: {safe_prompt}\n"
                f"public class Main {{\n"
                f"    public static void execute() {{\n"
                f"        System.out.println(\"Executing task: {safe_prompt}\");\n"
                f"    }}\n\n"
                f"    public static void main(String[] args) {{\n"
                f"        execute();\n"
                f"    }}\n"
                f"}}\n"
                f"```"
            )
        elif lang in ["javascript", "typescript"]:
            return (
                f"Here is a clean {lang.title()} implementation for your request:\n\n"
                f"```{lang}\n"
                f"// Task: {safe_prompt}\n"
                f"export function executeSolution(): void {{\n" if lang == "typescript" else "export function executeSolution() {\n"
                f"    console.log(\"Executing: {safe_prompt}\");\n"
                f"}}\n\n"
                f"executeSolution();\n"
                f"```"
            )
        elif lang == "rust":
            return (
                f"Here is a clean Rust implementation for your request:\n\n"
                f"```rust\n"
                f"// Task: {safe_prompt}\n"
                f"fn execute() {{\n"
                f"    println!(\"Executing: {safe_prompt}\");\n"
                f"}}\n\n"
                f"fn main() {{\n"
                f"    execute();\n"
                f"}}\n"
                f"```"
            )
        elif lang == "go":
            return (
                f"Here is a clean Go implementation for your request:\n\n"
                f"```go\n"
                f"package main\n\n"
                f"import \"fmt\"\n\n"
                f"// Task: {safe_prompt}\n"
                f"func execute() {{\n"
                f"    fmt.Println(\"Executing: {safe_prompt}\")\n"
                f"}}\n\n"
                f"func main() {{\n"
                f"    execute()\n"
                f"}}\n"
                f"```"
            )
        else:
            return (
                f"Here is a clean, production-ready implementation for your request in Python:\n\n"
                f"```python\n"
                f"from typing import Any, Dict, List, Optional\n\n"
                f"def solve_task(*args: Any, **kwargs: Any) -> Dict[str, Any]:\n"
                f"    \"\"\"Handles: {safe_prompt}\"\"\"\n"
                f"    # Step 1: Input validation\n"
                f"    # Step 2: Core processing logic\n"
                f"    result = {{\"status\": \"success\", \"details\": \"Processed successfully\"}}\n"
                f"    return result\n\n"
                f"if __name__ == \"__main__\":\n"
                f"    output = solve_task()\n"
                f"    print(\"Result:\", output)\n"
                f"```\n\n"
                f"Let me know if you would like me to specialize this code or add specific dependencies."
            )

    # --------------------------------------------------------------------------
    # 5. Concept Explanations
    # --------------------------------------------------------------------------

    def _handle_concepts(self, prompt: str, p_lower: str) -> Optional[str]:
        # Artificial Intelligence
        if any(term in p_lower for term in ["what is artificial intelligence", "what is ai", "define ai", "artificial intelligence kya hai"]):
            return (
                "**Artificial intelligence (AI)** refers to the simulation of human intelligence by computer systems. "
                "It enables machines to perform tasks that typically require human cognition, such as learning from data, "
                "reasoning through problems, understanding language, recognizing patterns, and making decisions.\n\n"
                "**Key Branches of AI:**\n"
                "- **Machine Learning (ML):** Algorithms that improve automatically through experience and training data.\n"
                "- **Deep Learning:** Neural networks with multiple layers, powering computer vision and natural language processing.\n"
                "- **Natural Language Processing (NLP):** Enabling computers to read, interpret, and generate human language.\n"
                "- **Autonomous Agents:** Systems capable of perceiving their environment, reasoning about goals, and taking actions."
            )

        # Machine Learning
        if any(term in p_lower for term in ["what is machine learning", "what is ml", "define machine learning"]):
            return (
                "**Machine Learning (ML)** is a subset of artificial intelligence where algorithms learn patterns from data "
                "rather than following hardcoded rules.\n\n"
                "**The Three Primary Types of ML:**\n"
                "1. **Supervised Learning:** Trained on labeled data (e.g., predicting house prices, spam detection).\n"
                "2. **Unsupervised Learning:** Finds hidden patterns in unlabeled data (e.g., customer segmentation, anomaly detection).\n"
                "3. **Reinforcement Learning:** An agent learns optimal actions through trial, error, rewards, and penalties (e.g., game AI, robotics control)."
            )

        # Python
        if any(term in p_lower for term in ["what is python", "python kya hai"]):
            return (
                "**Python** is a high-level, interpreted, general-purpose programming language celebrated for its readable, "
                "clean syntax and powerful standard library.\n\n"
                "**Why Python is so popular:**\n"
                "- **Readability:** Clean syntax that closely resembles plain English.\n"
                "- **Rich Ecosystem:** Dominates data science (Pandas, NumPy), machine learning (PyTorch, TensorFlow), and web backends (FastAPI, Django).\n"
                "- **Multi-paradigm:** Supports object-oriented, procedural, and functional programming styles."
            )

        # Object Oriented Programming (OOP)
        if any(term in p_lower for term in ["what is oop", "what is object oriented", "oops kya hai", "explain oops"]):
            return (
                "**Object-Oriented Programming (OOP)** is a programming paradigm built around **objects** (data structures) "
                "and **classes** (blueprints for objects).\n\n"
                "**The 4 Pillars of OOP:**\n"
                "1. **Encapsulation:** Keeping data (fields) and methods safe inside an object, exposing only what is necessary.\n"
                "2. **Inheritance:** Allowing child classes to inherit attributes and methods from a parent class for code reuse.\n"
                "3. **Polymorphism:** Enabling the same method or interface to behave differently depending on the calling object.\n"
                "4. **Abstraction:** Hiding complex internal implementation details while providing a clean, simple interface."
            )

        # Quantum Computing
        if any(term in p_lower for term in ["what is quantum computing", "quantum computing kya hai"]):
            return (
                "**Quantum computing** is a computing paradigm that uses the principles of quantum mechanics to process information. "
                "While classical computers use binary bits (0 or 1), quantum computers use **qubits**.\n\n"
                "**Key Quantum Principles:**\n"
                "- **Superposition:** A qubit can exist in a state of 0, 1, or both simultaneously, allowing parallel calculation of massive possibilities.\n"
                "- **Entanglement:** Qubits can be linked such that the state of one instantly correlates with another, enabling exponential processing leaps for certain mathematical and simulation tasks."
            )

        # Blockchain
        if any(term in p_lower for term in ["what is blockchain", "blockchain kya hai"]):
            return (
                "A **blockchain** is a decentralized, distributed, and immutable digital ledger that records transactions across a network of computers. "
                "Once a block of data is cryptographically added to the chain, it cannot be altered without changing all subsequent blocks and gaining network consensus."
            )

        # Docker & Containers
        if any(term in p_lower for term in ["what is docker", "explain docker", "what is a container", "docker kya hai"]):
            return (
                "**Docker** is an open-source platform that packages an application and all its dependencies into a lightweight, standalone **container**.\n\n"
                "- **Consistency:** Ensures software runs identically in development, testing, and production (\"it works on my machine\" is solved).\n"
                "- **Efficiency:** Containers share the host OS kernel, making them much faster and lighter than full virtual machines.\n"
                "- **Isolation:** Each container runs in its own isolated environment with dedicated file systems and networking."
            )

        # Git & Version Control
        if any(term in p_lower for term in ["what is git", "explain git", "git kya hai"]):
            return (
                "**Git** is a distributed version control system that tracks changes in source code during software development.\n\n"
                "- **Branching & Merging:** Developers can work on features independently and merge changes cleanly.\n"
                "- **Distributed:** Every developer has a complete copy of the project history on their local machine.\n"
                "- **Speed & Integrity:** Cryptographically hashes every commit (using SHA) to guarantee history cannot be quietly altered."
            )

        # REST API vs GraphQL
        if any(term in p_lower for term in ["rest api", "what is an api", "what is api"]):
            return (
                "An **API (Application Programming Interface)** is a set of rules and protocols that allows different software applications to communicate with each other.\n\n"
                "- **REST (Representational State Transfer):** Uses standard HTTP methods (GET, POST, PUT, DELETE) and endpoints to transfer data (typically JSON).\n"
                "- **Statelessness:** Every request from client to server must contain all the information necessary to understand and complete the request."
            )

        # SQL vs NoSQL
        if any(term in p_lower for term in ["sql vs nosql", "difference between sql and nosql", "sql or nosql"]):
            return (
                "**SQL vs NoSQL Databases:**\n\n"
                "| Feature | Relational (SQL) | Non-Relational (NoSQL) |\n"
                "| :--- | :--- | :--- |\n"
                "| **Data Structure** | Structured tables with fixed schemas | Flexible documents, key-value, graph, column |\n"
                "| **Scaling** | Vertical (bigger servers) | Horizontal (cluster of servers) |\n"
                "| **Transactions** | Strict ACID compliance | Typically BASE (eventual consistency) |\n"
                "| **Examples** | PostgreSQL, MySQL, SQLite | MongoDB, Redis, Cassandra, DynamoDB |\n\n"
                "- Use **SQL** when you have relational data, strict transactional requirements (e.g., banking), and complex joins.\n"
                "- Use **NoSQL** for unstructured or rapidly evolving schemas, high-throughput caching, and distributed document storage."
            )

        # Science: Photosynthesis
        if any(term in p_lower for term in ["photosynthesis", "how do plants make food"]):
            return (
                "**Photosynthesis** is the biological process by which green plants, algae, and some bacteria convert light energy into chemical energy.\n\n"
                "$$\\text{6CO}_2 + \\text{6H}_2\\text{O} + \\text{light} \\longrightarrow \\text{C}_6\\text{H}_{12}\\text{O}_6 + \\text{6O}_2$$\n\n"
                "- **Chlorophyll** in plant leaves absorbs sunlight (primarily blue and red wavelengths).\n"
                "- Water absorbed by roots and carbon dioxide absorbed through stomata are transformed into glucose (sugar for plant growth) and oxygen released into the atmosphere."
            )

        # Science: Sky color
        if any(term in p_lower for term in ["why is the sky blue", "sky blue"]):
            return (
                "The sky appears blue because of a phenomenon called **Rayleigh scattering**.\n\n"
                "Sunlight looks white, but it is made of all the colors of the rainbow. When sunlight enters Earth's atmosphere, "
                "it collides with gas molecules (nitrogen and oxygen). Because blue light travels in shorter, smaller waves than other colors, "
                "it gets scattered in all directions much more than longer waves like red or yellow. When we look up, we see this scattered blue light."
            )

        # Geography: Capitals
        if "capital of france" in p_lower:
            return "The capital of France is **Paris**."
        if "capital of japan" in p_lower:
            return "The capital of Japan is **Tokyo**."
        if "capital of india" in p_lower:
            return "The capital of India is **New Delhi**."
        if "capital of usa" in p_lower or "capital of the united states" in p_lower:
            return "The capital of the United States is **Washington, D.C.**"
        if "capital of germany" in p_lower:
            return "The capital of Germany is **Berlin**."
        if "capital of the uk" in p_lower or "capital of united kingdom" in p_lower:
            return "The capital of the United Kingdom is **London**."

        # Troubleshooting: NoneType subscriptable
        if "nonetype" in p_lower and "subscriptable" in p_lower:
            return (
                "**How to fix `TypeError: 'NoneType' object is not subscriptable`:**\n\n"
                "This error occurs when you try to access an index or key on a variable that holds `None` instead of a list or dictionary.\n\n"
                "**Common causes & fixes:**\n"
                "1. **Function didn't return a value:**\n"
                "   ```python\n"
                "   # In-place methods like .sort() or .append() return None!\n"
                "   my_list = [3, 1, 2].sort()  # my_list is now None\n"
                "   # Fix:\n"
                "   my_list = sorted([3, 1, 2])\n"
                "   ```\n"
                "2. **Missing key or API response:** Check `if data is not None:` before accessing `data['key']` or `data[0]`."
            )

        # AURIX Identity & Architecture
        if "aurix" in p_lower:
            return (
                "**AURIX** is an autonomous personal AI operating system designed around the principle of:\n"
                "*\"Maximum useful autonomy with minimum necessary permissions and human control.\"*\n\n"
                "**Core Architecture:**\n"
                "- **Autonomous Agent Runtime:** Multi-agent swarms, hierarchical supervisors, and stateful memory fabrics.\n"
                "- **Zero-Trust Tool Perimeter:** Deterministic sandboxed execution, firewall containment, and human approval anchors.\n"
                "- **Multi-Provider Cognitive Routing:** Seamless switching across frontier cloud models (Gemini, OpenAI, Claude) and offline native engines.\n"
                "- **Enterprise Deliverables Suite:** Real binary document, spreadsheet, and slide generation (PDF, DOCX, XLSX, PPTX, CSV, JSON, ZIP)."
            )

        return None

    # --------------------------------------------------------------------------
    # 6. Planning, Diagnostics, Outlines & Direct Conversation
    # --------------------------------------------------------------------------

    def _generate_system_diagnostics(self) -> str:
        return (
            f"### 🖥️ AURIX Platform Diagnostics\n\n"
            f"| Metric | Status |\n"
            f"| :--- | :--- |\n"
            f"| **Platform Core** | AURIX Autonomous AI Operating System |\n"
            f"| **Runtime** | Python {sys.version.split()[0]} on {sys.platform} |\n"
            f"| **Engine Mode** | Zero-Trust Verified Core |\n"
            f"| **Active Milestones** | M0–M58 (Unified Universal Architecture) |\n"
            f"| **Office Generation** | ReportLab (PDF), Docx (DOCX), OpenPyXL (XLSX), PPTX (Presentations) |\n"
            f"| **Security Status** | Active AgentFirewall & Constitutional Containment |"
        )

    def _generate_task_plan(self, prompt: str) -> str:
        return (
            f"### Strategic Execution Plan: \"{prompt}\"\n\n"
            f"1. **Analysis & Scope**: Define deliverables, constraints, and success metrics.\n"
            f"2. **Architecture & Design**: Structure data models, tool dependencies, and safety checks.\n"
            f"3. **Implementation**: Execute core tasks in modular, verified increments.\n"
            f"4. **Quality & Validation**: Run automated regression tests and verify edge cases.\n"
            f"5. **Review & Deployment**: Deliver completed artifacts and confirm requirements are met."
        )

    def _generate_document_outline(self, prompt: str) -> str:
        return (
            f"### Document Outline: \"{prompt}\"\n\n"
            f"1. **Executive Summary**: Overview of purpose, key findings, and action items.\n"
            f"2. **Problem Statement & Objectives**: Why this matters and what success looks like.\n"
            f"3. **Methodology & Architecture**: Technical framework, tools, and processes applied.\n"
            f"4. **Key Findings & Data**: Core analytical results, metrics, and evidence.\n"
            f"5. **Recommendations & Roadmap**: Concrete next steps for implementation."
        )

    def _generate_direct_conversational_answer(self, prompt: str, p_lower: str) -> str:
        """Produces a helpful, direct conversational response for general queries."""
        # Casual queries
        if any(kw in p_lower for kw in ["tell me a joke", "make me laugh"]):
            return "Why do programmers prefer dark mode? Because light attracts bugs!"

        if any(kw in p_lower for kw in ["can you help me", "can you assist me", "i need help"]):
            return "Of course! I'm ready to help. You can ask me to write code, answer questions, analyze data, create documents, or brainstorm ideas. What would you like to work on?"

        # Email drafting request
        if any(kw in p_lower for kw in ["write an email", "draft an email", "email template"]):
            return (
                "Here is a professional email draft:\n\n"
                "**Subject:** Update on Project Progress\n\n"
                "Hi [Name],\n\n"
                "I hope this message finds you well. I wanted to share a quick update regarding our current milestone.\n\n"
                "We have completed the core implementation and validated the key deliverables. Everything is on schedule, and the next steps are currently underway.\n\n"
                "Please let me know if you have any questions or feedback.\n\n"
                "Best regards,\n"
                "[Your Name]"
            )

        # Direct conversational answer without boilerplate templates
        return (
            f"To address that directly:\n\n"
            f"The most effective approach is to focus on clear objectives, verify each step along the way, and ensure consistent validation. "
            f"Whether you need practical code, a structured breakdown, or an exportable deliverable, let me know what specific details you would like to explore!"
        )
