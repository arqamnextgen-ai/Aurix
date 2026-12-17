"""Synthetic Environment Builder Subsystem for AURIX.

Generates isolated, mock environments for testing agent workflows, skills,
APIs, databases, and microservices without requiring external production systems.
Includes schema-driven synthetic dataset generation, stateful mock REST/RPC servers,
in-memory transactional tables, and configurable chaos fault injection.
"""

from enum import Enum
import math
import random
import re
import time
import uuid
from typing import Any, Callable, Dict, List, Optional, Set
from pydantic import BaseModel, Field


class EnvironmentStatus(str, Enum):
    """Lifecycle status of a synthetic test environment."""
    PROVISIONING = "PROVISIONING"
    ACTIVE = "ACTIVE"
    DEGRADED = "DEGRADED"
    TEARDOWN = "TEARDOWN"
    TERMINATED = "TERMINATED"


class MockServiceType(str, Enum):
    """Types of mock services supported in synthetic environments."""
    REST_API = "REST_API"
    SQL_DATABASE = "SQL_DATABASE"
    KV_STORE = "KV_STORE"
    MESSAGE_BROKER = "MESSAGE_BROKER"


class MockEndpoint(BaseModel):
    """A simulated HTTP/REST or JSON-RPC endpoint."""
    endpoint_id: str
    path: str
    method: str = "GET"
    status_code: int = 200
    response_payload: Any = Field(default_factory=dict)
    latency_ms: float = 0.0
    failure_rate: float = 0.0  # 0.0 to 1.0 (chaos probability)
    call_count: int = 0
    call_history: List[Dict[str, Any]] = Field(default_factory=list)

    def handle_request(
        self,
        headers: Optional[Dict[str, str]] = None,
        payload: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Processes an incoming request against mock rules and records telemetry."""
        self.call_count += 1
        record = {
            "call_index": self.call_count,
            "timestamp": time.time(),
            "headers": headers or {},
            "payload": payload,
        }
        self.call_history.append(record)

        # Chaos failure check
        if self.failure_rate > 0.0 and random.random() < self.failure_rate:
            return {
                "status_code": 500,
                "latency_ms": self.latency_ms,
                "payload": {"error": "Internal Server Error (Simulated Chaos Fault)"},
                "success": False,
            }

        return {
            "status_code": self.status_code,
            "latency_ms": self.latency_ms,
            "payload": self.response_payload,
            "success": self.status_code < 400,
        }


class MockDatabase:
    """In-memory transactional SQL-like database for isolated agent testing."""

    def __init__(self, db_name: str = "test_db") -> None:
        self.db_name = db_name
        self.tables: Dict[str, List[Dict[str, Any]]] = {}
        self.schemas: Dict[str, Dict[str, str]] = {}
        self.snapshots: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}

    def create_table(self, table_name: str, schema: Dict[str, str]) -> None:
        """Defines a table schema (e.g. {'id': 'integer', 'name': 'string'})."""
        self.tables[table_name] = []
        self.schemas[table_name] = schema

    def insert(self, table_name: str, record: Dict[str, Any]) -> Dict[str, Any]:
        """Inserts a record into the table."""
        if table_name not in self.tables:
            raise KeyError(f"Table '{table_name}' does not exist.")
        self.tables[table_name].append(record.copy())
        return record

    def insert_batch(self, table_name: str, records: List[Dict[str, Any]]) -> int:
        """Batch inserts records."""
        if table_name not in self.tables:
            raise KeyError(f"Table '{table_name}' does not exist.")
        for r in records:
            self.tables[table_name].append(r.copy())
        return len(records)

    def select(
        self,
        table_name: str,
        filter_fn: Optional[Callable[[Dict[str, Any]], bool]] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Queries records with optional filter predicate and limit."""
        if table_name not in self.tables:
            raise KeyError(f"Table '{table_name}' does not exist.")
        rows = self.tables[table_name]
        if filter_fn:
            rows = [r for r in rows if filter_fn(r)]
        if limit is not None:
            rows = rows[:limit]
        return [r.copy() for r in rows]

    def count(self, table_name: str) -> int:
        """Returns total row count."""
        return len(self.tables.get(table_name, []))

    def create_snapshot(self, snapshot_id: str) -> None:
        """Takes an in-memory snapshot for test isolation rollback."""
        self.snapshots[snapshot_id] = {t: [r.copy() for r in rows] for t, rows in self.tables.items()}

    def rollback_snapshot(self, snapshot_id: str) -> bool:
        """Restores state from a snapshot."""
        if snapshot_id not in self.snapshots:
            return False
        self.tables = {t: [r.copy() for r in rows] for t, rows in self.snapshots[snapshot_id].items()}
        return True


class SyntheticDataGenerator:
    """Schema-driven synthetic dataset and edge case generator."""

    FIRST_NAMES = ["Alice", "Bob", "Charlie", "Diana", "Elena", "Frank", "Grace", "Hector"]
    LAST_NAMES = ["Smith", "Jones", "Miller", "Davis", "Wilson", "Taylor", "Anderson", "Thomas"]
    DOMAINS = ["aurix.io", "cloudops.net", "enterprise.org", "internal.dev"]
    STATUS_LIST = ["ACTIVE", "PENDING", "COMPLETED", "SUSPENDED", "ARCHIVED"]

    def __init__(self, seed: Optional[int] = 42) -> None:
        self.rng = random.Random(seed)

    def generate_records(
        self,
        schema: Dict[str, str],
        count: int = 10,
        include_edge_cases: bool = False,
    ) -> List[Dict[str, Any]]:
        """Generates synthetic records adhering to a schema dictionary."""
        records: List[Dict[str, Any]] = []

        for i in range(count):
            row: Dict[str, Any] = {}
            # Edge case injection on first record if requested
            is_edge = include_edge_cases and (i == 0)

            for field_name, field_type in schema.items():
                ftype = field_type.lower()

                if is_edge:
                    row[field_name] = self._generate_edge_case(field_name, ftype, i)
                else:
                    row[field_name] = self._generate_field_value(field_name, ftype, i)

            records.append(row)

        return records

    def _generate_field_value(self, name: str, ftype: str, index: int) -> Any:
        """Generates realistic normal data for a field."""
        if "id" in name and ("int" in ftype or ftype == "integer"):
            return index + 1
        elif ftype == "uuid":
            return str(uuid.UUID(int=self.rng.getrandbits(128)))
        elif ftype in ["int", "integer"]:
            return self.rng.randint(10, 1000)
        elif ftype in ["float", "decimal"]:
            return round(self.rng.uniform(5.0, 500.0), 2)
        elif ftype in ["bool", "boolean"]:
            return self.rng.choice([True, False])
        elif ftype == "email":
            fname = self.rng.choice(self.FIRST_NAMES).lower()
            return f"{fname}_{index}@{self.rng.choice(self.DOMAINS)}"
        elif ftype == "name":
            return f"{self.rng.choice(self.FIRST_NAMES)} {self.rng.choice(self.LAST_NAMES)}"
        elif ftype == "status":
            return self.rng.choice(self.STATUS_LIST)
        elif ftype == "timestamp":
            return time.time() - self.rng.randint(0, 86400 * 30)
        else:
            return f"val_{name}_{index}"

    def _generate_edge_case(self, name: str, ftype: str, index: int) -> Any:
        """Injects edge cases: 0, negative values, empty strings, boundary numbers."""
        if "id" in name:
            return index + 1
        if ftype in ["int", "integer"]:
            return 0
        elif ftype in ["float", "decimal"]:
            return -0.01
        elif ftype == "email":
            return "edge.user+test@aurix.io"
        elif ftype in ["str", "string", "name"]:
            return "   "  # whitespace string edge case
        elif ftype in ["bool", "boolean"]:
            return False
        return None


class SyntheticEnvironment:
    """An isolated virtual playground with mock APIs, databases, and chaos controls."""

    def __init__(self, env_id: str, name: str) -> None:
        self.env_id = env_id
        self.name = name
        self.status = EnvironmentStatus.ACTIVE
        self.mock_endpoints: Dict[str, MockEndpoint] = {}
        self.databases: Dict[str, MockDatabase] = {}
        self.data_generator = SyntheticDataGenerator()
        self.active_faults: List[Dict[str, Any]] = []
        self.created_at = time.time()

    def add_mock_endpoint(
        self,
        path: str,
        method: str = "GET",
        status_code: int = 200,
        response_payload: Optional[Any] = None,
        latency_ms: float = 5.0,
        failure_rate: float = 0.0,
        endpoint_id: Optional[str] = None,
    ) -> MockEndpoint:
        """Registers a mock REST or RPC endpoint."""
        eid = endpoint_id or f"{method.upper()}:{path}"
        ep = MockEndpoint(
            endpoint_id=eid,
            path=path,
            method=method.upper(),
            status_code=status_code,
            response_payload=response_payload if response_payload is not None else {"status": "ok"},
            latency_ms=latency_ms,
            failure_rate=failure_rate,
        )
        self.mock_endpoints[eid] = ep
        return ep

    def simulate_request(
        self,
        path: str,
        method: str = "GET",
        headers: Optional[Dict[str, str]] = None,
        payload: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Dispatches a request to a mock endpoint."""
        eid = f"{method.upper()}:{path}"
        if eid not in self.mock_endpoints:
            return {
                "status_code": 404,
                "latency_ms": 1.0,
                "payload": {"error": f"Endpoint '{method.upper()} {path}' not found."},
                "success": False,
            }
        return self.mock_endpoints[eid].handle_request(headers=headers, payload=payload)

    def provision_database(self, db_name: str = "primary_db") -> MockDatabase:
        """Creates an in-memory database."""
        db = MockDatabase(db_name=db_name)
        self.databases[db_name] = db
        return db

    def seed_table(
        self,
        table_name: str,
        schema: Dict[str, str],
        db_name: str = "primary_db",
        count: int = 20,
        include_edge_cases: bool = True,
    ) -> int:
        """Generates synthetic data and seeds an in-memory table."""
        if db_name not in self.databases:
            self.provision_database(db_name)
        db = self.databases[db_name]
        db.create_table(table_name, schema)
        records = self.data_generator.generate_records(
            schema=schema,
            count=count,
            include_edge_cases=include_edge_cases,
        )
        return db.insert_batch(table_name, records)

    def inject_chaos_fault(
        self,
        target_endpoint: str,
        fault_type: str = "LATENCY_SPIKE",
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Injects a simulated runtime fault (e.g. latency spike, high failure rate)."""
        params = parameters or {}
        fault = {
            "fault_id": f"fault-{uuid.uuid4().hex[:6]}",
            "target": target_endpoint,
            "type": fault_type,
            "parameters": params,
            "injected_at": time.time(),
        }
        self.active_faults.append(fault)

        # Apply fault to endpoint
        if target_endpoint in self.mock_endpoints:
            ep = self.mock_endpoints[target_endpoint]
            if fault_type == "LATENCY_SPIKE":
                ep.latency_ms = params.get("added_latency_ms", 250.0)
            elif fault_type == "ERROR_BURST":
                ep.failure_rate = params.get("failure_rate", 0.5)
            elif fault_type == "SERVICE_UNAVAILABLE":
                ep.status_code = 503
                ep.response_payload = {"error": "Service Temporarily Unavailable"}

        self.status = EnvironmentStatus.DEGRADED
        return fault

    def reset(self) -> None:
        """Resets mock call statistics and active chaos faults."""
        for ep in self.mock_endpoints.values():
            ep.call_count = 0
            ep.call_history.clear()
            ep.failure_rate = 0.0
            ep.status_code = 200
        self.active_faults.clear()
        self.status = EnvironmentStatus.ACTIVE

    def teardown(self) -> None:
        """Tears down synthetic environment resources."""
        self.mock_endpoints.clear()
        self.databases.clear()
        self.active_faults.clear()
        self.status = EnvironmentStatus.TERMINATED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "env_id": self.env_id,
            "name": self.name,
            "status": self.status.value,
            "endpoint_count": len(self.mock_endpoints),
            "database_count": len(self.databases),
            "active_faults_count": len(self.active_faults),
            "created_at": self.created_at,
        }


class SyntheticEnvironmentBuilder:
    """Orchestrates provisioning, lifecycle, and teardown of synthetic environments."""

    def __init__(self) -> None:
        self.environments: Dict[str, SyntheticEnvironment] = {}

    def provision_environment(
        self,
        name: str = "default_sandbox",
        env_id: Optional[str] = None,
    ) -> SyntheticEnvironment:
        """Provisions a new isolated synthetic test environment."""
        eid = env_id or f"env-{uuid.uuid4().hex[:8]}"
        env = SyntheticEnvironment(env_id=eid, name=name)
        self.environments[eid] = env
        return env

    def get_environment(self, env_id: str) -> Optional[SyntheticEnvironment]:
        """Retrieves an environment by ID."""
        return self.environments.get(env_id)

    def teardown_environment(self, env_id: str) -> bool:
        """Tears down and frees a synthetic environment."""
        if env_id in self.environments:
            self.environments[env_id].teardown()
            del self.environments[env_id]
            return True
        return False

    def teardown_all(self) -> int:
        """Tears down all active synthetic environments."""
        count = len(self.environments)
        for env in self.environments.values():
            env.teardown()
        self.environments.clear()
        return count
