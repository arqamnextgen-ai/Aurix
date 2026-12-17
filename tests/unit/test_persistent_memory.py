"""Unit tests for aurix.memory.persistent_memory."""

import tempfile
import os
from aurix.memory.persistent_memory import PersistentMemory


def test_persistent_memory_store_and_retrieve():
    mem = PersistentMemory()
    mem.store(
        key="rate_limiter_fix_pattern",
        value="Replace > with >= in boundary check",
        category="bug_patterns",
        tags=["python", "rate_limiter", "off_by_one"],
    )

    retrieved = mem.retrieve("rate_limiter_fix_pattern")
    assert retrieved == "Replace > with >= in boundary check"

    entry = mem.get_entry("rate_limiter_fix_pattern")
    assert entry is not None
    assert "rate_limiter" in entry.tags


def test_persistent_memory_search_relevance():
    mem = PersistentMemory()
    mem.store(
        key="auth_oauth_pattern",
        value="Use OAuth 2.0 PKCE flow for desktop and mobile clients",
        category="security",
        tags=["auth", "oauth", "security"],
    )
    mem.store(
        key="db_pooling_strategy",
        value="Configure connection pooling with max overflow 10",
        category="database",
        tags=["postgres", "pooling"],
    )

    results = mem.search(query="OAuth security authentication")
    assert len(results) >= 1
    assert results[0]["key"] == "auth_oauth_pattern"
    assert results[0]["score"] > 0


def test_persistent_memory_disk_save_and_load():
    with tempfile.TemporaryDirectory() as tmpdir:
        fpath = os.path.join(tmpdir, "aurix_knowledge.json")
        mem1 = PersistentMemory(persistence_path=fpath)
        mem1.store(
            key="arch_principle",
            value="Deterministic policy intercepts all model actions",
            category="architecture",
        )

        assert os.path.exists(fpath)

        mem2 = PersistentMemory(persistence_path=fpath)
        assert mem2.retrieve("arch_principle") == "Deterministic policy intercepts all model actions"
