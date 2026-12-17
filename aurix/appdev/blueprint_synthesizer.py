"""Application Blueprint & Architecture Synthesizer for Milestone 35.

Deconstructs natural language application specifications into full production architectural
blueprints: component trees, UI/UX layouts, REST API contracts, database entity models,
and authentication schemes.
"""

from dataclasses import dataclass, field
from enum import Enum
import re
import uuid
from typing import Any, Dict, List, Optional


class DatabaseType(str, Enum):
    SQLITE = "SQLITE"
    POSTGRESQL = "POSTGRESQL"
    DOCUMENT_DB = "DOCUMENT_DB"


class AuthType(str, Enum):
    JWT_BEARER = "JWT_BEARER"
    SESSION_COOKIE = "SESSION_COOKIE"
    API_KEY = "API_KEY"
    NONE = "NONE"


@dataclass
class EndpointSpec:
    method: str
    path: str
    description: str
    request_model: Optional[str] = None
    response_model: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "method": self.method,
            "path": self.path,
            "description": self.description,
            "request_model": self.request_model,
            "response_model": self.response_model,
        }


@dataclass
class EntityModelSpec:
    name: str
    table_name: str
    fields: Dict[str, str]  # field_name -> data_type
    primary_key: str = "id"
    indexes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "table_name": self.table_name,
            "fields": self.fields,
            "primary_key": self.primary_key,
            "indexes": self.indexes,
        }


@dataclass
class UIComponentSpec:
    name: str
    route: str
    description: str
    interactive_elements: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "route": self.route,
            "description": self.description,
            "interactive_elements": self.interactive_elements,
        }


@dataclass
class AppBlueprint:
    app_id: str
    app_name: str
    prompt_summary: str
    frontend_framework: str
    backend_framework: str
    database_type: DatabaseType
    auth_type: AuthType
    endpoints: List[EndpointSpec] = field(default_factory=list)
    entities: List[EntityModelSpec] = field(default_factory=list)
    ui_components: List[UIComponentSpec] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "app_id": self.app_id,
            "app_name": self.app_name,
            "prompt_summary": self.prompt_summary,
            "frontend_framework": self.frontend_framework,
            "backend_framework": self.backend_framework,
            "database_type": self.database_type.value,
            "auth_type": self.auth_type.value,
            "endpoints": [e.to_dict() for e in self.endpoints],
            "entities": [ent.to_dict() for ent in self.entities],
            "ui_components": [c.to_dict() for c in self.ui_components],
        }


class AppBlueprintSynthesizer:
    """Translates high-level natural language application goals into structured architecture blueprints."""

    def __init__(self) -> None:
        pass

    def synthesize_from_prompt(self, prompt: str, app_name: Optional[str] = None) -> AppBlueprint:
        """Parses intent from prompt and synthesizes complete multi-tier architectural blueprint."""
        p_lower = prompt.lower()
        aid = f"app-{uuid.uuid4().hex[:8]}"

        # Name extraction
        name = app_name or "CloudApplication"
        if not app_name:
            if "crm" in p_lower:
                name = "EnterpriseCRM"
            elif "ecommerce" in p_lower or "store" in p_lower or "shop" in p_lower:
                name = "ECommercePlatform"
            elif "task" in p_lower or "todo" in p_lower or "kanban" in p_lower:
                name = "AgileTaskManager"
            elif "analytic" in p_lower or "dashboard" in p_lower:
                name = "MetricsDashboard"

        # Determine features from prompt
        has_auth = "auth" in p_lower or "login" in p_lower or "user" in p_lower or True
        auth_type = AuthType.JWT_BEARER if has_auth else AuthType.NONE
        db_type = DatabaseType.POSTGRESQL if "scale" in p_lower or "postgres" in p_lower else DatabaseType.SQLITE

        # Entities synthesis
        entities: List[EntityModelSpec] = [
            EntityModelSpec(
                name="User",
                table_name="users",
                fields={
                    "id": "INTEGER",
                    "username": "VARCHAR(64)",
                    "email": "VARCHAR(128)",
                    "password_hash": "VARCHAR(256)",
                    "is_active": "BOOLEAN",
                    "created_at": "TIMESTAMP",
                },
                indexes=["email", "username"],
            ),
        ]

        if "task" in p_lower or "todo" in p_lower or "kanban" in p_lower:
            entities.append(
                EntityModelSpec(
                    name="TaskItem",
                    table_name="tasks",
                    fields={
                        "id": "INTEGER",
                        "title": "VARCHAR(256)",
                        "description": "TEXT",
                        "status": "VARCHAR(32)",
                        "priority": "VARCHAR(16)",
                        "user_id": "INTEGER",
                    },
                    indexes=["status", "user_id"],
                )
            )
        elif "ecommerce" in p_lower or "shop" in p_lower or "store" in p_lower:
            entities.append(
                EntityModelSpec(
                    name="Product",
                    table_name="products",
                    fields={
                        "id": "INTEGER",
                        "name": "VARCHAR(128)",
                        "price": "NUMERIC(10,2)",
                        "inventory_count": "INTEGER",
                    },
                    indexes=["name"],
                )
            )
            entities.append(
                EntityModelSpec(
                    name="Order",
                    table_name="orders",
                    fields={
                        "id": "INTEGER",
                        "user_id": "INTEGER",
                        "total_amount": "NUMERIC(10,2)",
                        "status": "VARCHAR(32)",
                    },
                    indexes=["user_id"],
                )
            )
        else:
            # Generic resource
            entities.append(
                EntityModelSpec(
                    name="ResourceItem",
                    table_name="resources",
                    fields={
                        "id": "INTEGER",
                        "title": "VARCHAR(128)",
                        "payload_json": "TEXT",
                        "status": "VARCHAR(32)",
                    },
                    indexes=["title"],
                )
            )

        # Endpoints synthesis
        endpoints: List[EndpointSpec] = [
            EndpointSpec(method="GET", path="/health", description="Liveness probe health check"),
            EndpointSpec(method="POST", path="/api/v1/auth/login", description="Authenticate user and return JWT bearer token", request_model="LoginRequest", response_model="TokenResponse"),
            EndpointSpec(method="GET", path="/api/v1/items", description="Retrieve paginated list of items", response_model="ItemListResponse"),
            EndpointSpec(method="POST", path="/api/v1/items", description="Create new item record", request_model="CreateItemRequest", response_model="ItemResponse"),
            EndpointSpec(method="GET", path="/api/v1/items/{item_id}", description="Fetch specific item by ID", response_model="ItemResponse"),
            EndpointSpec(method="DELETE", path="/api/v1/items/{item_id}", description="Remove item by ID", response_model="DeleteResponse"),
        ]

        # UI Components synthesis
        ui_components: List[UIComponentSpec] = [
            UIComponentSpec(
                name="DashboardView",
                route="/",
                description="Main administrative dashboard with metric statistics cards and interactive data grid.",
                interactive_elements=["FilterSearchInput", "CreateItemModal", "MetricsSummaryCards", "RefreshButton"],
            ),
            UIComponentSpec(
                name="AuthLoginView",
                route="/login",
                description="User authentication view with credential validation and session token persistence.",
                interactive_elements=["UsernameInput", "PasswordInput", "SubmitButton"],
            ),
        ]

        return AppBlueprint(
            app_id=aid,
            app_name=name,
            prompt_summary=prompt,
            frontend_framework="VanillaHTML_ModernCSS",
            backend_framework="FastAPI_Python",
            database_type=db_type,
            auth_type=auth_type,
            endpoints=endpoints,
            entities=entities,
            ui_components=ui_components,
        )
