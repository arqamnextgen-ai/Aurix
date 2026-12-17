"""Structured JSON Logging for Aurix Operating Intelligence."""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional


class AurixJsonFormatter(logging.Formatter):
    """Formats log records as structured JSON."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "line": record.lineno,
        }
        
        # Attach context if provided in extra
        if hasattr(record, "trace_id"):
            log_entry["trace_id"] = record.trace_id
        if hasattr(record, "session_id"):
            log_entry["session_id"] = record.session_id
        if hasattr(record, "agent_id"):
            log_entry["agent_id"] = record.agent_id

        return json.dumps(log_entry)


def get_logger(name: str) -> logging.Logger:
    """Returns a logger pre-configured with Aurix formatting."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(AurixJsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
