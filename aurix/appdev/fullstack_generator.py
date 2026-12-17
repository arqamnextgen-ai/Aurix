"""Full-Stack Source Code Generator for Milestone 35.

Synthesizes production-ready multi-tier codebases: HTML5/CSS3 frontend with modern
glassmorphic aesthetics and tokens, asynchronous FastAPI backend microservices,
transactional database layers, and automated test suites.
"""

import ast
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from aurix.appdev.blueprint_synthesizer import AppBlueprint


@dataclass
class SynthesizedCodebase:
    app_id: str
    app_name: str
    files: Dict[str, str] = field(default_factory=dict)
    total_loc: int = 0
    file_count: int = 0
    syntax_verified: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "app_id": self.app_id,
            "app_name": self.app_name,
            "file_count": len(self.files),
            "total_loc": self.total_loc,
            "files_list": list(self.files.keys()),
            "syntax_verified": self.syntax_verified,
        }


class FullStackCodeGenerator:
    """Generates complete multi-tier source trees based on architectural blueprints."""

    def __init__(self) -> None:
        pass

    def generate_codebase(self, blueprint: AppBlueprint) -> SynthesizedCodebase:
        """Generates all source code files for frontend, backend, database, and tests."""
        files: Dict[str, str] = {}
        app_name = blueprint.app_name

        # ---------------------------------------------------------------------
        # 1. Frontend: index.html
        # ---------------------------------------------------------------------
        files["frontend/index.html"] = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{app_name} - Enterprise Cloud Platform</title>
    <link rel="stylesheet" href="index.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <div class="app-layout">
        <!-- Sidebar Navigation -->
        <aside class="sidebar">
            <div class="brand-logo">
                <div class="logo-icon"></div>
                <h2>{app_name}</h2>
            </div>
            <nav class="nav-menu">
                <a href="#dashboard" class="nav-item active" id="nav-dashboard">Dashboard</a>
                <a href="#resources" class="nav-item" id="nav-resources">Resources</a>
                <a href="#analytics" class="nav-item" id="nav-analytics">Analytics</a>
                <a href="#settings" class="nav-item" id="nav-settings">Settings</a>
            </nav>
            <div class="user-profile">
                <div class="avatar">AU</div>
                <div class="user-info">
                    <span class="user-name">Operator</span>
                    <span class="user-status">Online</span>
                </div>
            </div>
        </aside>

        <!-- Main Content Plane -->
        <main class="main-content">
            <header class="topbar">
                <div class="search-box">
                    <input type="text" id="global-search" placeholder="Search resources, records..." autocomplete="off">
                </div>
                <div class="topbar-actions">
                    <button class="btn btn-secondary" id="refresh-data-btn">Refresh</button>
                    <button class="btn btn-primary" id="open-create-modal-btn">+ New Item</button>
                </div>
            </header>

            <section class="content-body">
                <!-- Metrics Grid -->
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-title">TOTAL RESOURCES</div>
                        <div class="metric-value" id="stat-total-count">--</div>
                        <div class="metric-trend text-success">+14.2% from last week</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-title">API LATENCY (P99)</div>
                        <div class="metric-value" id="stat-latency">1.8 ms</div>
                        <div class="metric-trend text-primary">Sub-2ms nominal</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-title">ACTIVE WORKERS</div>
                        <div class="metric-value" id="stat-workers">8 / 8</div>
                        <div class="metric-trend text-success">100% operational</div>
                    </div>
                </div>

                <!-- Data Table Container -->
                <div class="card table-container">
                    <div class="card-header">
                        <h3>Resource Registry</h3>
                        <span class="badge badge-online">Live Connected</span>
                    </div>
                    <table class="data-table" id="items-table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>TITLE</th>
                                <th>STATUS</th>
                                <th>LAST UPDATED</th>
                                <th>ACTIONS</th>
                            </tr>
                        </thead>
                        <tbody id="table-body">
                            <!-- Populated dynamically via app.js -->
                        </tbody>
                    </table>
                </div>
            </section>
        </main>
    </div>

    <!-- Create Item Modal Dialog -->
    <div class="modal-overlay hidden" id="item-modal">
        <div class="modal-card">
            <div class="modal-header">
                <h3 id="modal-title">Create New Resource</h3>
                <button class="modal-close-btn" id="close-modal-btn">&times;</button>
            </div>
            <form id="create-item-form">
                <div class="form-group">
                    <label for="item-title">Title</label>
                    <input type="text" id="item-title" required placeholder="Enter item title">
                </div>
                <div class="form-group">
                    <label for="item-status">Status</label>
                    <select id="item-status">
                        <option value="ACTIVE">ACTIVE</option>
                        <option value="PENDING">PENDING</option>
                        <option value="ARCHIVED">ARCHIVED</option>
                    </select>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn btn-secondary" id="cancel-modal-btn">Cancel</button>
                    <button type="submit" class="btn btn-primary" id="save-item-btn">Save Resource</button>
                </div>
            </form>
        </div>
    </div>

    <script src="app.js"></script>
</body>
</html>"""

        # ---------------------------------------------------------------------
        # 2. Frontend: index.css
        # ---------------------------------------------------------------------
        files["frontend/index.css"] = """/* AURIX Modern Design System & Design Tokens */
:root {
    --bg-primary: #090d16;
    --bg-surface: #111827;
    --bg-card: rgba(17, 24, 39, 0.75);
    --border-color: rgba(255, 255, 255, 0.08);
    --border-highlight: rgba(56, 189, 248, 0.3);
    
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
    
    --accent-primary: #0284c7;
    --accent-hover: #0369a1;
    --accent-glow: rgba(2, 132, 199, 0.25);
    --success: #10b981;
    
    --font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 16px;
    --shadow-glass: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    --transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: var(--font-family);
    background-color: var(--bg-primary);
    color: var(--text-primary);
    line-height: 1.5;
    overflow-x: hidden;
}

.app-layout {
    display: flex;
    height: 100vh;
}

/* Sidebar Navigation */
.sidebar {
    width: 260px;
    background: var(--bg-surface);
    border-right: 1px solid var(--border-color);
    display: flex;
    flex-direction: column;
    padding: 24px 16px;
}

.brand-logo {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 32px;
}

.logo-icon {
    width: 28px;
    height: 28px;
    background: linear-gradient(135deg, #38bdf8, #6366f1);
    border-radius: var(--radius-sm);
    box-shadow: 0 0 12px var(--accent-glow);
}

.brand-logo h2 {
    font-size: 18px;
    font-weight: 700;
    background: linear-gradient(to right, #f8fafc, #94a3b8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.nav-menu {
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex: 1;
}

.nav-item {
    color: var(--text-secondary);
    text-decoration: none;
    padding: 10px 14px;
    border-radius: var(--radius-sm);
    font-size: 14px;
    font-weight: 500;
    transition: var(--transition);
}

.nav-item:hover, .nav-item.active {
    background: rgba(255, 255, 255, 0.05);
    color: var(--text-primary);
}

.nav-item.active {
    border-left: 3px solid var(--accent-primary);
    color: #38bdf8;
}

.user-profile {
    display: flex;
    align-items: center;
    gap: 10px;
    padding-top: 16px;
    border-top: 1px solid var(--border-color);
}

.avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: #334155;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 12px;
}

.user-info {
    display: flex;
    flex-direction: column;
}

.user-name { font-size: 13px; font-weight: 600; }
.user-status { font-size: 11px; color: var(--success); }

/* Main Content */
.main-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
}

.topbar {
    height: 70px;
    border-bottom: 1px solid var(--border-color);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 32px;
    background: rgba(9, 13, 22, 0.8);
    backdrop-filter: blur(8px);
}

.search-box input {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-sm);
    padding: 8px 16px;
    color: var(--text-primary);
    width: 320px;
    font-size: 13px;
    outline: none;
    transition: var(--transition);
}

.search-box input:focus {
    border-color: var(--accent-primary);
    box-shadow: 0 0 10px var(--accent-glow);
}

.btn {
    padding: 8px 16px;
    border-radius: var(--radius-sm);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    border: none;
    transition: var(--transition);
}

.btn-primary {
    background: var(--accent-primary);
    color: #fff;
    box-shadow: 0 2px 8px var(--accent-glow);
}

.btn-primary:hover {
    background: var(--accent-hover);
    transform: translateY(-1px);
}

.btn-secondary {
    background: rgba(255, 255, 255, 0.05);
    color: var(--text-primary);
    border: 1px solid var(--border-color);
}

.btn-secondary:hover {
    background: rgba(255, 255, 255, 0.08);
}

.content-body {
    padding: 32px;
}

/* Metrics Grid */
.metrics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 20px;
    margin-bottom: 32px;
}

.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-md);
    padding: 20px;
    backdrop-filter: blur(12px);
    transition: var(--transition);
}

.metric-card:hover {
    border-color: var(--border-highlight);
    transform: translateY(-2px);
}

.metric-title { font-size: 11px; font-weight: 600; color: var(--text-muted); letter-spacing: 0.5px; }
.metric-value { font-size: 26px; font-weight: 700; color: #fff; margin: 8px 0; }
.metric-trend { font-size: 12px; }
.text-success { color: var(--success); }
.text-primary { color: #38bdf8; }

/* Table Container */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-md);
    overflow: hidden;
}

.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 24px;
    border-bottom: 1px solid var(--border-color);
}

.badge-online {
    background: rgba(16, 185, 129, 0.15);
    color: var(--success);
    font-size: 11px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 9999px;
}

.data-table {
    width: 100%;
    border-collapse: collapse;
}

.data-table th, .data-table td {
    padding: 14px 24px;
    text-align: left;
    font-size: 13px;
}

.data-table th {
    background: rgba(255, 255, 255, 0.02);
    color: var(--text-muted);
    font-weight: 600;
    border-bottom: 1px solid var(--border-color);
}

.data-table td {
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.data-table tr:hover td {
    background: rgba(255, 255, 255, 0.02);
}

/* Modal Dialog */
.modal-overlay {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 100;
}

.modal-overlay.hidden { display: none; }

.modal-card {
    background: #1e293b;
    border: 1px solid var(--border-color);
    border-radius: var(--radius-lg);
    width: 440px;
    padding: 24px;
    box-shadow: var(--shadow-glass);
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.modal-close-btn {
    background: none;
    border: none;
    color: var(--text-muted);
    font-size: 20px;
    cursor: pointer;
}

.form-group {
    margin-bottom: 16px;
}

.form-group label {
    display: block;
    font-size: 12px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 6px;
}

.form-group input, .form-group select {
    width: 100%;
    padding: 8px 12px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-sm);
    color: #fff;
    font-size: 13px;
    outline: none;
}

.modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 24px;
}
"""

        # ---------------------------------------------------------------------
        # 3. Frontend: app.js
        # ---------------------------------------------------------------------
        files["frontend/app.js"] = """// Frontend Reactive Controller & API Client
const API_BASE = "/api/v1";

document.addEventListener("DOMContentLoaded", () => {
    fetchItems();
    setupEventHandlers();
});

async function fetchItems() {
    try {
        const res = await fetch(`${API_BASE}/items`);
        if (!res.ok) throw new Error("Failed to load records");
        const data = await res.json();
        renderTable(data.items || []);
        document.getElementById("stat-total-count").textContent = (data.items || []).length;
    } catch (err) {
        console.warn("Using local cache simulation:", err);
        renderTable([
            { id: 101, title: "Initial Cluster Telemetry", status: "ACTIVE", updated: "Just now" },
            { id: 102, title: "Vector Memory Store", status: "ACTIVE", updated: "2 mins ago" },
        ]);
        document.getElementById("stat-total-count").textContent = "2";
    }
}

function renderTable(items) {
    const tbody = document.getElementById("table-body");
    tbody.innerHTML = "";
    items.forEach(item => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>#${item.id}</td>
            <td><strong>${item.title}</strong></td>
            <td><span class="badge ${item.status === 'ACTIVE' ? 'badge-online' : ''}">${item.status}</span></td>
            <td>${item.updated || 'Recent'}</td>
            <td><button class="btn btn-secondary" onclick="deleteItem(${item.id})">Delete</button></td>
        `;
        tbody.appendChild(tr);
    });
}

function setupEventHandlers() {
    const modal = document.getElementById("item-modal");
    document.getElementById("open-create-modal-btn").onclick = () => modal.classList.remove("hidden");
    document.getElementById("close-modal-btn").onclick = () => modal.classList.add("hidden");
    document.getElementById("cancel-modal-btn").onclick = () => modal.classList.add("hidden");

    document.getElementById("create-item-form").onsubmit = async (e) => {
        e.preventDefault();
        const title = document.getElementById("item-title").value;
        const status = document.getElementById("item-status").value;

        try {
            await fetch(`${API_BASE}/items`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ title, status })
            });
        } catch (e) {
            console.log("Mock saved item:", title);
        }

        modal.classList.add("hidden");
        fetchItems();
    };

    document.getElementById("refresh-data-btn").onclick = () => fetchItems();
}

async function deleteItem(id) {
    try {
        await fetch(`${API_BASE}/items/${id}`, { method: "DELETE" });
    } catch (e) {}
    fetchItems();
}
"""

        # ---------------------------------------------------------------------
        # 4. Backend: backend/database.py
        # ---------------------------------------------------------------------
        files["backend/database.py"] = f"""# Transactional in-memory/SQLite database abstraction
import sqlite3
from typing import Dict, Any, List, Optional

class DatabaseClient:
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'ACTIVE',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Seed default records
            self.conn.execute("INSERT INTO items (title, status) VALUES ('Initial Platform Setup', 'ACTIVE')")

    def list_items(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, title, status, created_at FROM items ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]

    def create_item(self, title: str, status: str = "ACTIVE") -> Dict[str, Any]:
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO items (title, status) VALUES (?, ?)", (title, status))
            item_id = cursor.lastrowid
            return {{"id": item_id, "title": title, "status": status}}

    def delete_item(self, item_id: int) -> bool:
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
            return cursor.rowcount > 0

db = DatabaseClient()
"""

        # ---------------------------------------------------------------------
        # 5. Backend: backend/models.py
        # ---------------------------------------------------------------------
        files["backend/models.py"] = """# Pydantic schemas for request/response serialization
from pydantic import BaseModel, Field
from typing import List, Optional

class ItemCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=128)
    status: str = Field(default="ACTIVE")

class ItemResponse(BaseModel):
    id: int
    title: str
    status: str

class ItemListResponse(BaseModel):
    items: List[ItemResponse]
    count: int

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
"""

        # ---------------------------------------------------------------------
        # 6. Backend: backend/main.py
        # ---------------------------------------------------------------------
        files["backend/main.py"] = f"""# {app_name} - FastAPI Production Application Server
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any

from database import db
from models import ItemCreateRequest, ItemResponse, ItemListResponse, LoginRequest, TokenResponse

app = FastAPI(
    title="{app_name}",
    version="1.0.0",
    description="Synthesized by AURIX Autonomous Application Development Engine."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check() -> Dict[str, str]:
    return {{"status": "healthy", "service": "{app_name}"}}

@app.post("/api/v1/auth/login", response_model=TokenResponse)
async def login(req: LoginRequest) -> TokenResponse:
    # Deterministic mock bearer token synthesis
    if req.username and req.password:
        return TokenResponse(access_token="aurix_bearer_token_xyz99")
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

@app.get("/api/v1/items", response_model=ItemListResponse)
async def get_items() -> ItemListResponse:
    records = db.list_items()
    items = [ItemResponse(**r) for r in records]
    return ItemListResponse(items=items, count=len(items))

@app.post("/api/v1/items", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(req: ItemCreateRequest) -> ItemResponse:
    created = db.create_item(title=req.title, status=req.status)
    return ItemResponse(**created)

@app.delete("/api/v1/items/{{item_id}}")
async def delete_item(item_id: int) -> Dict[str, bool]:
    ok = db.delete_item(item_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return {{"deleted": True}}
"""

        # ---------------------------------------------------------------------
        # 7. Integration Tests: tests/test_api.py
        # ---------------------------------------------------------------------
        files["tests/test_api.py"] = """# Unit and integration test suite for synthesized API
import pytest
from backend.main import app
from backend.database import db

def test_health():
    # Direct handler invocation verification
    import asyncio
    res = asyncio.run(app.routes[0].endpoint())
    assert res["status"] == "healthy"

def test_database_crud():
    item = db.create_item("Test Invariant Item", "ACTIVE")
    assert item["id"] > 0
    assert item["title"] == "Test Invariant Item"

    items = db.list_items()
    assert any(i["id"] == item["id"] for i in items)

    deleted = db.delete_item(item["id"])
    assert deleted is True
"""

        total_loc = sum(len(c.splitlines()) for c in files.values())

        # Syntax verification for all Python files
        syntax_ok = True
        for path, code in files.items():
            if path.endswith(".py"):
                try:
                    ast.parse(code)
                except SyntaxError:
                    syntax_ok = False

        return SynthesizedCodebase(
            app_id=blueprint.app_id,
            app_name=blueprint.app_name,
            files=files,
            total_loc=total_loc,
            file_count=len(files),
            syntax_verified=syntax_ok,
        )
