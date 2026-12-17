"""Unit tests for Milestone 31: Project Resurrection Engine & Universal Migration."""

import pytest
from typing import Any, Dict

from aurix.migration.legacy_analyzer import (
    CodeLanguage,
    DeprecationSeverity,
    LegacyCodebaseAnalyzer,
)
from aurix.migration.code_transpiler import (
    CodeTranspiler,
)
from aurix.migration.schema_migrator import (
    ColumnDefinition,
    MigrationPhase,
    TableSchema,
    ZeroDowntimeSchemaMigrator,
)
from aurix.migration.test_parity_verifier import (
    TestParityVerifier,
)
from aurix.tools.migration_tool import ProjectResurrectionTool


class TestResurrectionAndMigration:
    """Test suite verifying legacy auditing, code transpilation, zero-downtime schemas, and test parity."""

    def test_legacy_codebase_analyzer(self) -> None:
        analyzer = LegacyCodebaseAnalyzer()

        legacy_code = """
import urllib2

def legacy_query(user_id):
    print "Fetching records for user"
    for i in xrange(10):
        pass
    data = {"user": unicode(user_id)}
    if data.has_key("user"):
        cursor.execute("SELECT * FROM users WHERE id = %s" % user_id)
    return data
"""
        report = analyzer.audit_codebase(
            files={"src/legacy_service.py": legacy_code},
            codebase_name="abandoned_crm",
        )

        assert report.codebase_name == "abandoned_crm"
        assert report.total_files == 1
        assert report.primary_language == CodeLanguage.PYTHON
        assert report.debt_score > 40.0
        assert report.abandonment_index > 0.4
        assert len(report.findings) >= 5

        # Check for critical raw SQL finding
        crit_findings = [f for f in report.findings if f.severity == DeprecationSeverity.CRITICAL]
        assert len(crit_findings) == 1
        assert crit_findings[0].pattern_name == "raw_sql_format_injection"

        assert any("CRITICAL security anti-patterns" in rec for rec in report.recommended_actions)
        assert report.estimated_effort_hours > 2.0

    def test_code_transpiler_python2_to_python3(self) -> None:
        transpiler = CodeTranspiler()

        legacy_code = """
import urllib2

def fetch_data(account_id):
    print "Fetching account info"
    items = []
    for idx in xrange(5):
        items.append(idx)
    mapping = {"id": unicode(account_id)}
    if mapping.has_key("id"):
        try:
            return mapping
        except ValueError, e:
            return None
"""
        res = transpiler.modernize_python(legacy_code)

        assert res.syntax_valid is True
        assert res.error_message is None
        assert "print(" in res.transformed_code
        assert "xrange(" not in res.transformed_code
        assert "range(" in res.transformed_code
        assert ".has_key(" not in res.transformed_code
        assert "'id' in mapping" in res.transformed_code
        assert "unicode(" not in res.transformed_code
        assert "str(" in res.transformed_code
        assert "except ValueError as e:" in res.transformed_code
        assert len(res.transformations) >= 5

    def test_code_transpiler_flask_to_fastapi(self) -> None:
        transpiler = CodeTranspiler()

        flask_code = """
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})

@app.route('/orders', methods=['POST'])
def create_order():
    return jsonify({"order_id": 101, "created": True})
"""
        res = transpiler.migrate_flask_to_fastapi(flask_code)

        assert res.syntax_valid is True
        assert res.error_message is None
        assert "from fastapi import FastAPI" in res.transformed_code
        assert "app = FastAPI(" in res.transformed_code
        assert "@app.get('/health')" in res.transformed_code
        assert "@app.post('/orders')" in res.transformed_code
        assert "async def health():" in res.transformed_code
        assert "async def create_order():" in res.transformed_code
        assert 'return {"status": "healthy"}' in res.transformed_code

    def test_code_transpiler_javascript(self) -> None:
        transpiler = CodeTranspiler()

        js_code = """
var express = require('express');
var axios = require('axios');

var port = 3000;
module.exports = app;
"""
        res = transpiler.modernize_javascript(js_code)

        assert res.syntax_valid is True
        assert "import express from 'express';" in res.transformed_code
        assert "import axios from 'axios';" in res.transformed_code
        assert "const port =" in res.transformed_code
        assert "export default app;" in res.transformed_code

    def test_zero_downtime_schema_migrator(self) -> None:
        migrator = ZeroDowntimeSchemaMigrator()

        source_schema = TableSchema(
            table_name="orders",
            columns={
                "id": ColumnDefinition(name="id", data_type="INTEGER", is_primary_key=True),
                "customer_id": ColumnDefinition(name="customer_id", data_type="VARCHAR(64)"),
                "legacy_notes": ColumnDefinition(name="legacy_notes", data_type="TEXT"),
            },
        )

        target_schema = TableSchema(
            table_name="orders",
            columns={
                "id": ColumnDefinition(name="id", data_type="BIGINT", is_primary_key=True),  # Modified type
                "customer_id": ColumnDefinition(name="customer_id", data_type="VARCHAR(64)"),
                "metadata_json": ColumnDefinition(name="metadata_json", data_type="JSONB", is_indexed=True),  # Added
            },
        )

        plan = migrator.plan_schema_migration(source_schema, target_schema, batch_size=500)

        assert plan.target_table == "orders"
        assert plan.rollback_safe is True
        assert len(plan.steps) >= 5

        # Verify phases are present
        phases = [s.phase for s in plan.steps]
        assert MigrationPhase.EXPAND in phases
        assert MigrationPhase.DUAL_WRITE in phases
        assert MigrationPhase.BACKFILL in phases
        assert MigrationPhase.SWITCH_READS in phases
        assert MigrationPhase.CONTRACT in phases

        # Verify concurrent index creation in Expand phase
        idx_step = next((s for s in plan.steps if "CREATE_INDEX" in s.operation), None)
        assert idx_step is not None
        assert "CONCURRENTLY" in idx_step.sql_up

        # Verify shadow column for modified type
        shadow_step = next((s for s in plan.steps if "ADD_SHADOW_COLUMN" in s.operation), None)
        assert shadow_step is not None
        assert "id_v2" in shadow_step.sql_up

        # Verify contract phase drops legacy_notes
        drop_step = next((s for s in plan.steps if s.phase == MigrationPhase.CONTRACT), None)
        assert drop_step is not None
        assert "DROP COLUMN legacy_notes" in drop_step.sql_up

    def test_test_parity_verifier(self) -> None:
        verifier = TestParityVerifier()

        # Legacy synchronous taxation algorithm
        def legacy_calculator(payload: Dict[str, Any]) -> Dict[str, Any]:
            subtotal = float(payload.get("amount", 0.0))
            tax = round(subtotal * 0.0825, 2)
            return {"subtotal": subtotal, "tax": tax, "total": round(subtotal + tax, 2)}

        # Modernized clean architecture implementation
        def modern_calculator(payload: Dict[str, Any]) -> Dict[str, Any]:
            subtotal = float(payload.get("amount", 0.0))
            tax = round(subtotal * 0.0825, 2)
            return {"subtotal": subtotal, "tax": tax, "total": round(subtotal + tax, 2)}

        test_inputs = [
            {"amount": 10.0},
            {"amount": 99.95},
            {"amount": 1250.50},
            {"amount": 0.0},
        ]

        cert = verifier.verify_differential(
            target_name="tax_service_modernization",
            legacy_fn=legacy_calculator,
            modern_fn=modern_calculator,
            test_inputs=test_inputs,
            pass_threshold=1.0,
        )

        assert cert.total_tests == 4
        assert cert.passed_tests == 4
        assert cert.equivalence_rate == 1.0
        assert cert.certified is True
        assert len(cert.sha256_hash) == 64

        # Test intentional discrepancy
        def faulty_modern(payload: Dict[str, Any]) -> Dict[str, Any]:
            return {"subtotal": 0.0, "tax": 0.0, "total": 0.0}

        divergent_cert = verifier.verify_differential(
            target_name="faulty_check",
            legacy_fn=legacy_calculator,
            modern_fn=faulty_modern,
            test_inputs=test_inputs,
            pass_threshold=1.0,
        )
        assert divergent_cert.certified is False
        assert divergent_cert.failed_tests > 0

    def test_project_resurrection_tool_gateway(self) -> None:
        tool = ProjectResurrectionTool()

        # 1. Dry run
        dry_res = tool.execute(action="audit_codebase", dry_run=True)
        assert dry_res.success is True
        assert dry_res.output["dry_run"] is True

        # 2. Audit codebase via gateway
        audit_res = tool.execute(
            action="audit_codebase",
            files={"app.py": "print 'Hello world'\nxrange(5)"},
            codebase_name="microservice_alpha",
        )
        assert audit_res.success is True
        assert audit_res.output["codebase_name"] == "microservice_alpha"
        assert audit_res.output["debt_score"] > 0

        # 3. Transpile Python via gateway
        transpile_res = tool.execute(
            action="modernize_python",
            source_code="print 'Modernize me'\nxrange(3)",
        )
        assert transpile_res.success is True
        assert "print('Modernize me')" in transpile_res.output["transformed_code"]

        # 4. Migrate Flask to FastAPI via gateway
        flask_res = tool.execute(
            action="migrate_flask_to_fastapi",
            source_code="@app.route('/test')\ndef test_route():\n    return jsonify({'ok': True})",
        )
        assert flask_res.success is True
        assert "@app.get('/test')" in flask_res.output["transformed_code"]

        # 5. Plan schema migration via gateway
        schema_res = tool.execute(
            action="plan_schema_migration",
            target_table="accounts",
            source_columns={"id": {"data_type": "INT"}},
            target_columns={"id": {"data_type": "INT"}, "balance": {"data_type": "NUMERIC(12,2)"}},
        )
        assert schema_res.success is True
        assert schema_res.output["target_table"] == "accounts"
        assert schema_res.output["total_steps"] >= 3

        # 6. Verify parity via gateway
        parity_res = tool.execute(
            action="verify_parity",
            target_system="pricing_engine",
            test_inputs=[{"qty": 2, "unit_price": 5.0}],
            legacy_callable=lambda p: {"total": p["qty"] * p["unit_price"]},
            modern_callable=lambda p: {"total": p["qty"] * p["unit_price"]},
        )
        assert parity_res.success is True
        assert parity_res.output["certified"] is True
        assert parity_res.output["equivalence_rate"] == 1.0
