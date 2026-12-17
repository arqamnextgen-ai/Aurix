"""Aurix Kernel Smoke Test & Interactive Demonstration Script."""

import sys
import tempfile
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.core.engine import AurixEngine
from aurix.models.providers.mock import MockModelProvider
from aurix.models.base import ToolCallRequest


def main():
    print("=" * 60)
    print("      AURIX OPERATING INTELLIGENCE - KERNEL DEMO")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as temp_dir:
        audit_log = Path(temp_dir) / "aurix_audit.jsonl"
        print(f"\n[+] Initializing AurixEngine in sandbox: {temp_dir}")
        print(f"[+] Audit log path: {audit_log}")
        
        engine = AurixEngine(workspace_root=temp_dir, audit_log_path=str(audit_log))

        # Setup deterministic model behavior for the demo
        code_call = ToolCallRequest(
            tool_name="write_file",
            parameters={
                "path": "hello_aurix.py",
                "content": (
                    "def greet(name: str) -> str:\n"
                    "    return f'Hello, {name}! Welcome to Aurix.'\n\n"
                    "if __name__ == '__main__':\n"
                    "    print(greet('Founder'))\n"
                )
            }
        )
        test_call = ToolCallRequest(
            tool_name="write_file",
            parameters={
                "path": "test_hello.py",
                "content": (
                    "from hello_aurix import greet\n\n"
                    "def test_greet():\n"
                    "    assert greet('Founder') == 'Hello, Founder! Welcome to Aurix.'\n"
                )
            }
        )

        mock_provider = MockModelProvider(
            default_response="Synthesized module and test suite.",
            tool_call_sequence=[[code_call, test_call]],
        )
        engine.model_router.register_provider("mock", mock_provider)

        # Create session
        session = engine.create_session(user_id="solo_founder")
        print(f"[+] Created Session: {session.session_id}")

        # Execute goal
        print("\n[+] Executing Goal via CodeAgent:")
        print("    'Create greeting module and automated test suite'")
        
        result = engine.execute_goal(
            goal="Create greeting module and automated test suite",
            role_name="CodeAgent",
            session=session,
        )

        print(f"\n[+] Agent Execution Status: {result['status']}")
        print(f"[+] Duration: {result['duration_sec']:.4f}s")
        print(f"[+] Steps Taken: {result['steps_taken']}")

        # Verify generated files
        hello_file = engine.sandbox.resolve_path("hello_aurix.py")
        test_file = engine.sandbox.resolve_path("test_hello.py")
        print(f"\n[+] Verified File Created: {hello_file.name} ({hello_file.stat().st_size} bytes)")
        print(f"[+] Verified File Created: {test_file.name} ({test_file.stat().st_size} bytes)")

        # Empirical Verification via pytest
        print("\n[+] Running Empirical Verification (Pytest inside sandbox)...")
        v_res = engine.test_verifier.verify(test_command=f"python -m pytest {test_file}")
        
        if v_res.passed:
            print("    [PASS] Pytest suite exited cleanly (returncode 0).")
        else:
            print(f"    [FAIL] {v_res.failure_reason}")

        # Audit Trail Check
        print("\n[+] Inspecting Cryptographic Audit Log Chain:")
        integrity = engine.audit_logger.verify_chain_integrity()
        print(f"    - Chain Hash Integrity: {'VALID (TAMPER-EVIDENT)' if integrity else 'INVALID'}")
        
        entries = engine.audit_logger.get_recent_entries()
        print(f"    - Recorded Entries: {len(entries)}")
        for e in entries:
            print(f"      * [Entry #{e.entry_id}] {e.action_type:<16} | Target: {e.target:<15} | Hash: {e.entry_hash[:16]}...")

    print("\n" + "=" * 60)
    print("      AURIX FOUNDATIONAL KERNEL OPERATING NORMALLY")
    print("=" * 60)


if __name__ == "__main__":
    main()
