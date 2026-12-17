"""AURIX API Key Management and Storage Engine.

Provides cryptographically secure API key generation, SHA-256 hash-at-rest storage,
sliding-window rate-limiting, usage accounting, and revocation enforcement.
"""

import hashlib
import json
import logging
import os
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("aurix.api.key_manager")


class ApiKeyManager:
    """Manages API keys with zero plaintext storage, revocation, and rate limiting."""

    LIVE_PREFIX = "aurix_sk_live_"
    TEST_PREFIX = "aurix_sk_test_"

    def __init__(self, storage_path: Optional[str] = None):
        if storage_path:
            self.storage_path = Path(storage_path)
        else:
            root = Path(__file__).resolve().parent.parent.parent
            self.storage_path = root / "artifacts" / "aurix_api_keys.json"
        
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._keys: Dict[str, Dict[str, Any]] = {}
        self._hash_index: Dict[str, str] = {}  # hash -> key_id
        self._rate_limits: Dict[str, List[float]] = {}  # key_id -> timestamps of requests
        self._usage_db: Dict[str, Dict[str, Any]] = {}  # user_id -> usage stats
        self._load_keys()

    def _hash_key(self, raw_key: str) -> str:
        """Returns SHA-256 digest of plaintext API key."""
        return hashlib.sha256(raw_key.strip().encode("utf-8")).hexdigest()

    def _load_keys(self) -> None:
        """Loads stored key metadata from disk."""
        if not self.storage_path.exists():
            self._save_keys()
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._keys = data.get("keys", {})
                self._usage_db = data.get("usage", {})
                self._hash_index = {
                    record["key_hash"]: key_id
                    for key_id, record in self._keys.items()
                    if "key_hash" in record
                }
        except Exception as e:
            logger.error("Failed to load API keys database: %s", e)
            self._keys = {}
            self._hash_index = {}
            self._usage_db = {}

    def _save_keys(self) -> None:
        """Atomically persists key records to disk."""
        payload = {
            "version": "1.0",
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "keys": self._keys,
            "usage": self._usage_db,
        }
        temp_path = self.storage_path.with_suffix(".tmp")
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            temp_path.replace(self.storage_path)
        except Exception as e:
            logger.error("Failed to save API keys: %s", e)
            if temp_path.exists():
                temp_path.unlink()

    def create_api_key(
        self,
        user_id: str,
        name: str = "Default API Key",
        tier: str = "developer_api",
        scopes: Optional[List[str]] = None,
        rate_limit_rpm: int = 60,
        is_test: bool = False,
    ) -> Tuple[str, Dict[str, Any]]:
        """Generates a cryptographically secure random key.
        
        Returns:
            Tuple of (plaintext_key, key_metadata).
            The plaintext_key is NEVER stored and must be shown only once.
        """
        prefix = self.TEST_PREFIX if is_test else self.LIVE_PREFIX
        token = secrets.token_hex(24)
        plaintext_key = f"{prefix}{token}"
        key_hash = self._hash_key(plaintext_key)
        key_id = f"key_{secrets.token_hex(8)}"
        created_at = datetime.now(timezone.utc).isoformat()
        
        key_prefix = f"{plaintext_key[:16]}...{plaintext_key[-4:]}"

        record = {
            "key_id": key_id,
            "name": name.strip() or "Default API Key",
            "user_id": user_id,
            "key_hash": key_hash,
            "key_prefix": key_prefix,
            "tier": tier,
            "scopes": scopes or ["chat:write", "models:read", "usage:read"],
            "rate_limit_rpm": rate_limit_rpm,
            "status": "active",
            "created_at": created_at,
            "last_used_at": None,
            "expires_at": None,
        }

        self._keys[key_id] = record
        self._hash_index[key_hash] = key_id
        self._save_keys()

        logger.info("Generated new API key %s for user %s (masked prefix: %s)", key_id, user_id, key_prefix)
        return plaintext_key, record

    def validate_key(self, raw_key: str) -> Optional[Dict[str, Any]]:
        """Validates API key by computing its hash and checking active status.
        
        Returns:
            Key record if valid and active, else None.
        """
        if not raw_key or not (raw_key.startswith(self.LIVE_PREFIX) or raw_key.startswith(self.TEST_PREFIX)):
            return None

        key_hash = self._hash_key(raw_key)
        key_id = self._hash_index.get(key_hash)
        if not key_id:
            return None

        record = self._keys.get(key_id)
        if not record:
            return None

        if record.get("status") != "active":
            return None

        # Update last_used_at timestamp
        record["last_used_at"] = datetime.now(timezone.utc).isoformat()
        self._save_keys()
        return record

    def check_rate_limit(self, key_id: str, limit_rpm: Optional[int] = None) -> Tuple[bool, int, int]:
        """Sliding-window rate limiter (1 minute window).
        
        Returns:
            Tuple of (is_allowed: bool, remaining_requests: int, reset_seconds: int)
        """
        record = self._keys.get(key_id)
        rpm = limit_rpm or (record.get("rate_limit_rpm", 60) if record else 60)
        
        now = time.time()
        window_start = now - 60.0

        timestamps = self._rate_limits.setdefault(key_id, [])
        # Filter out timestamps older than 60 seconds
        self._rate_limits[key_id] = [t for t in timestamps if t > window_start]
        timestamps = self._rate_limits[key_id]

        if len(timestamps) >= rpm:
            oldest = timestamps[0]
            reset_seconds = max(1, int(60.0 - (now - oldest)))
            return False, 0, reset_seconds

        timestamps.append(now)
        remaining = rpm - len(timestamps)
        return True, remaining, 60

    def list_keys_for_user(self, user_id: str) -> List[Dict[str, Any]]:
        """Returns sanitized metadata for all keys owned by user_id."""
        user_keys = []
        for record in self._keys.values():
            if record.get("user_id") == user_id:
                user_keys.append({
                    "key_id": record["key_id"],
                    "name": record["name"],
                    "key_prefix": record["key_prefix"],
                    "scopes": record["scopes"],
                    "rate_limit_rpm": record["rate_limit_rpm"],
                    "status": record["status"],
                    "created_at": record["created_at"],
                    "last_used_at": record.get("last_used_at"),
                    "expires_at": record.get("expires_at"),
                })
        return sorted(user_keys, key=lambda k: k["created_at"], reverse=True)

    def revoke_key(self, key_id: str, user_id: str) -> bool:
        """Revokes an API key, preventing future authentication.
        
        Enforces user ownership: users can only revoke their own keys.
        """
        record = self._keys.get(key_id)
        if not record:
            return False

        if record.get("user_id") != user_id:
            logger.warning("Unauthorized key revocation attempt: user %s attempted to revoke key %s owned by %s",
                           user_id, key_id, record.get("user_id"))
            return False

        record["status"] = "revoked"
        record["revoked_at"] = datetime.now(timezone.utc).isoformat()
        
        # Remove from active hash index so lookups fail fast
        if record["key_hash"] in self._hash_index:
            del self._hash_index[record["key_hash"]]

        self._save_keys()
        logger.info("Revoked API key %s for user %s", key_id, user_id)
        return True

    def record_usage(self, user_id: str, prompt_tokens: int, completion_tokens: int) -> None:
        """Records token and request telemetry for caller."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        record = self._usage_db.setdefault(user_id, {
            "tokens_prompt": 0,
            "tokens_completion": 0,
            "requests_today": 0,
            "last_request_date": today,
        })

        if record.get("last_request_date") != today:
            record["requests_today"] = 0
            record["last_request_date"] = today

        record["tokens_prompt"] += prompt_tokens
        record["tokens_completion"] += completion_tokens
        record["requests_today"] += 1
        self._save_keys()

    def get_usage(self, user_id: str, tier: str = "developer_api") -> Dict[str, Any]:
        """Returns recorded usage statistics for user."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        record = self._usage_db.get(user_id, {
            "tokens_prompt": 0,
            "tokens_completion": 0,
            "requests_today": 0,
            "last_request_date": today,
        })

        daily_quota = 100000 if tier == "business" else 10000
        rpm = 1000 if tier == "business" else 60

        return {
            "user_id": user_id,
            "tier": tier,
            "tokens_prompt": record["tokens_prompt"],
            "tokens_completion": record["tokens_completion"],
            "requests_today": record["requests_today"],
            "daily_quota": daily_quota,
            "rate_limit_rpm": rpm,
            "period_start": f"{today}T00:00:00Z",
            "period_end": f"{today}T23:59:59Z",
        }


# Global singleton instance
global_api_key_manager = ApiKeyManager()
