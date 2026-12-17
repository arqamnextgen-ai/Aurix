"""Developer Account & Session Authentication Manager for AURIX.

Implements zero-plaintext password storage with SHA-256 + salt,
cryptographic session tokens, and strict tenant ownership for API key management.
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

logger = logging.getLogger("aurix.api.user_manager")


class UserManager:
    """Manages developer accounts and cryptographically secure sessions."""

    SESSION_PREFIX = "aurix_sess_"

    def __init__(self, storage_path: Optional[str] = None):
        if storage_path:
            self.storage_path = Path(storage_path)
        else:
            root = Path(__file__).resolve().parent.parent.parent
            self.storage_path = root / "artifacts" / "aurix_users.json"

        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._users: Dict[str, Dict[str, Any]] = {}  # user_id -> user_record
        self._email_index: Dict[str, str] = {}       # email -> user_id
        self._sessions: Dict[str, Dict[str, Any]] = {}  # session_token -> session_data
        self._load_users()

    def _hash_password(self, password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """Hashes password with SHA-256 and unique cryptographic salt."""
        s = salt or secrets.token_hex(16)
        salted = f"{s}:{password}".encode("utf-8")
        h = hashlib.sha256(salted).hexdigest()
        return h, s

    def _load_users(self) -> None:
        """Loads users from disk or initializes default lead architect."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._users = data.get("users", {})
                    self._sessions = data.get("sessions", {})
                    self._email_index = {
                        u["email"].lower(): uid
                        for uid, u in self._users.items()
                        if "email" in u
                    }
                    return
            except Exception as e:
                logger.error("Failed to load users database: %s", e)

        # Seed default lead architect user if database is empty
        self._seed_default_architect()

    def _seed_default_architect(self) -> None:
        """Seeds the primary lead architect account."""
        p_hash, salt = self._hash_password("password123")
        uid = "lead_architect"
        record = {
            "user_id": uid,
            "email": "lead_architect@aurix.ai",
            "name": "Lead System Architect",
            "password_hash": p_hash,
            "salt": salt,
            "tier": "enterprise",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self._users[uid] = record
        self._email_index["lead_architect@aurix.ai"] = uid
        self._save_users()

    def _save_users(self) -> None:
        """Persists user records atomically to disk."""
        payload = {
            "version": "1.0",
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "users": self._users,
            "sessions": self._sessions,
        }
        temp_path = self.storage_path.with_suffix(".tmp")
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            temp_path.replace(self.storage_path)
        except Exception as e:
            logger.error("Failed to save users database: %s", e)
            if temp_path.exists():
                temp_path.unlink()

    def register(self, email: str, password: str, name: Optional[str] = None) -> Tuple[Dict[str, Any], str]:
        """Registers a new developer account and creates a session.
        
        Returns:
            Tuple of (user_record, session_token)
        """
        clean_email = email.strip().lower()
        if not clean_email or "@" not in clean_email:
            raise ValueError("Valid email address is required.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        if clean_email in self._email_index:
            raise ValueError("An account with this email already exists.")

        uid = f"usr_{secrets.token_hex(8)}"
        p_hash, salt = self._hash_password(password)
        now_iso = datetime.now(timezone.utc).isoformat()

        record = {
            "user_id": uid,
            "email": clean_email,
            "name": (name or clean_email.split("@")[0]).strip(),
            "password_hash": p_hash,
            "salt": salt,
            "tier": "developer_api",
            "created_at": now_iso,
        }

        self._users[uid] = record
        self._email_index[clean_email] = uid
        token = self._create_session(uid)
        self._save_users()
        logger.info("Registered new developer user %s (%s)", uid, clean_email)
        return record, token

    def login(self, email: str, password: str) -> Tuple[Dict[str, Any], str]:
        """Authenticates user with email and password, issuing a session token.
        
        Returns:
            Tuple of (user_record, session_token)
        """
        clean_email = email.strip().lower()
        uid = self._email_index.get(clean_email)
        if not uid or uid not in self._users:
            raise ValueError("Invalid email or password.")

        record = self._users[uid]
        computed_hash, _ = self._hash_password(password, salt=record["salt"])
        if computed_hash != record["password_hash"]:
            raise ValueError("Invalid email or password.")

        token = self._create_session(uid)
        self._save_users()
        logger.info("Successful login for user %s (%s)", uid, clean_email)
        return record, token

    def _create_session(self, user_id: str) -> str:
        """Issues an authenticated session token valid for 30 days."""
        token = f"{self.SESSION_PREFIX}{secrets.token_urlsafe(32)}"
        now = time.time()
        self._sessions[token] = {
            "user_id": user_id,
            "created_at": now,
            "expires_at": now + (30 * 86400),
        }
        return token

    def validate_session(self, token: str) -> Optional[Dict[str, Any]]:
        """Validates session token and returns associated user record."""
        if not token or not token.startswith(self.SESSION_PREFIX):
            return None

        sess = self._sessions.get(token)
        if not sess:
            return None

        if time.time() > sess.get("expires_at", 0):
            del self._sessions[token]
            self._save_users()
            return None

        user_id = sess.get("user_id")
        return self._users.get(user_id)

    def logout(self, token: str) -> bool:
        """Invalidates a session token."""
        if token in self._sessions:
            del self._sessions[token]
            self._save_users()
            return True
        return False


# Singleton instance
global_user_manager = UserManager()
