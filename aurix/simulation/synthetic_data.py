"""Synthetic Data Generator for Stress-Testing Code Fixes and Migrations.

Synthesizes high-volume mock users, transaction logs, API payloads,
and database records to stress-test migrations before touching production.
"""

from typing import Any, Dict, List, Optional
import random
import uuid
from datetime import datetime, timezone


class SyntheticDataGenerator:
    """Generates synthetic domain datasets for sandbox simulation and load testing."""

    def __init__(self, seed: Optional[int] = 42):
        if seed is not None:
            random.seed(seed)

    def generate_users(self, count: int = 5) -> List[Dict[str, Any]]:
        """Generates mock user account records."""
        first_names = ["Alice", "Bob", "Charlie", "Diana", "Evan", "Fiona", "George"]
        domains = ["corp.local", "example.com", "aurix-test.net"]
        roles = ["USER", "ADMIN", "AUDITOR", "SERVICE_ACCOUNT"]

        users = []
        for i in range(count):
            name = random.choice(first_names)
            email = f"{name.lower()}.{random.randint(100, 999)}@{random.choice(domains)}"
            users.append({
                "user_id": f"usr-{uuid.uuid4().hex[:8]}",
                "name": f"{name} TestUser",
                "email": email,
                "role": random.choice(roles),
                "is_active": True,
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
        return users

    def generate_payment_transactions(self, count: int = 5) -> List[Dict[str, Any]]:
        """Generates mock payment transaction records for ledger stress testing."""
        currencies = ["USD", "EUR", "GBP"]
        statuses = ["COMPLETED", "PENDING", "FAILED"]

        transactions = []
        for _ in range(count):
            transactions.append({
                "transaction_id": f"txn-{uuid.uuid4().hex[:8]}",
                "account_id": f"acc-{random.randint(1000, 9999)}",
                "amount": round(random.uniform(5.0, 1500.0), 2),
                "currency": random.choice(currencies),
                "status": random.choice(statuses),
                "latency_recorded_ms": round(random.uniform(15.0, 95.0), 1),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
        return transactions

    def generate_api_stress_payloads(self, endpoint: str = "/api/v1/checkout", count: int = 5) -> List[Dict[str, Any]]:
        """Generates synthetic API request payloads for load & fuzz testing."""
        payloads = []
        for i in range(count):
            payloads.append({
                "request_id": f"req-{uuid.uuid4().hex[:8]}",
                "endpoint": endpoint,
                "method": "POST",
                "headers": {
                    "Content-Type": "application/json",
                    "X-Request-Trace": uuid.uuid4().hex,
                },
                "body": {
                    "order_id": f"ord-{random.randint(10000, 99999)}",
                    "items_count": random.randint(1, 10),
                    "total_usd": round(random.uniform(10.0, 500.0), 2),
                    "edge_case_fuzz": i % 3 == 0,  # Fuzz flag for stress evaluation
                },
            })
        return payloads
