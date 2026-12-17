"""AURIX Project Resurrection Engine & Universal Migration Package for Milestone 31."""

from aurix.migration.legacy_analyzer import (
    CodeLanguage,
    DeprecationFinding,
    DeprecationSeverity,
    LegacyAuditReport,
    LegacyCodebaseAnalyzer,
)
from aurix.migration.code_transpiler import (
    CodeTranspiler,
    TransformationStep,
    TranspilationResult,
)
from aurix.migration.schema_migrator import (
    ColumnDefinition,
    MigrationPhase,
    MigrationStep,
    TableSchema,
    ZeroDowntimeMigrationPlan,
    ZeroDowntimeSchemaMigrator,
)
from aurix.migration.test_parity_verifier import (
    ParityCertificate,
    ParityComparisonResult,
    TestParityVerifier,
)

__all__ = [
    "CodeLanguage",
    "DeprecationFinding",
    "DeprecationSeverity",
    "LegacyAuditReport",
    "LegacyCodebaseAnalyzer",
    "CodeTranspiler",
    "TransformationStep",
    "TranspilationResult",
    "ColumnDefinition",
    "MigrationPhase",
    "MigrationStep",
    "TableSchema",
    "ZeroDowntimeMigrationPlan",
    "ZeroDowntimeSchemaMigrator",
    "ParityCertificate",
    "ParityComparisonResult",
    "TestParityVerifier",
]
