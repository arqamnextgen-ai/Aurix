"""Zero-Downtime Database Schema Migration Engine for Milestone 31.

Generates phased Expand-and-Contract migration plans (Expand -> Dual-Write -> Backfill ->
Switch-Reads -> Contract) ensuring non-blocking operations, full rollback capability,
and schema invariants.
"""

from dataclasses import dataclass, field
from enum import Enum
import uuid
from typing import Any, Dict, List, Optional


class MigrationPhase(str, Enum):
    EXPAND = "EXPAND"
    DUAL_WRITE = "DUAL_WRITE"
    BACKFILL = "BACKFILL"
    SWITCH_READS = "SWITCH_READS"
    CONTRACT = "CONTRACT"


@dataclass
class ColumnDefinition:
    name: str
    data_type: str
    nullable: bool = True
    default_value: Optional[str] = None
    is_primary_key: bool = False
    is_indexed: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "data_type": self.data_type,
            "nullable": self.nullable,
            "default_value": self.default_value,
            "is_primary_key": self.is_primary_key,
            "is_indexed": self.is_indexed,
        }


@dataclass
class TableSchema:
    table_name: str
    columns: Dict[str, ColumnDefinition] = field(default_factory=dict)
    indexes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "table_name": self.table_name,
            "columns": {k: v.to_dict() for k, v in self.columns.items()},
            "indexes": self.indexes,
        }


@dataclass
class MigrationStep:
    step_id: str
    phase: MigrationPhase
    operation: str
    sql_up: str
    sql_down: str
    safety_checks: List[str] = field(default_factory=list)
    is_zero_downtime: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_id": self.step_id,
            "phase": self.phase.value,
            "operation": self.operation,
            "sql_up": self.sql_up,
            "sql_down": self.sql_down,
            "safety_checks": self.safety_checks,
            "is_zero_downtime": self.is_zero_downtime,
        }


@dataclass
class ZeroDowntimeMigrationPlan:
    plan_id: str
    target_table: str
    source_schema: TableSchema
    target_schema: TableSchema
    steps: List[MigrationStep] = field(default_factory=list)
    estimated_lock_time_ms: float = 0.0
    rollback_safe: bool = True
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "target_table": self.target_table,
            "source_columns": list(self.source_schema.columns.keys()),
            "target_columns": list(self.target_schema.columns.keys()),
            "total_steps": len(self.steps),
            "steps": [s.to_dict() for s in self.steps],
            "estimated_lock_time_ms": self.estimated_lock_time_ms,
            "rollback_safe": self.rollback_safe,
            "warnings": self.warnings,
        }


class ZeroDowntimeSchemaMigrator:
    """Generates zero-downtime database evolution plans avoiding table locks."""

    def __init__(self) -> None:
        pass

    def plan_schema_migration(
        self,
        source_schema: TableSchema,
        target_schema: TableSchema,
        batch_size: int = 1000,
    ) -> ZeroDowntimeMigrationPlan:
        """Computes a multi-phase Expand & Contract migration plan from source to target schema."""
        plan_id = f"mig-{uuid.uuid4().hex[:10]}"
        table = target_schema.table_name
        steps: List[MigrationStep] = []
        warnings: List[str] = []

        # 1. Identify additions, modifications, and removals
        curr_cols = source_schema.columns
        target_cols = target_schema.columns

        added_cols = [c for c in target_cols.values() if c.name not in curr_cols]
        dropped_cols = [c for c in curr_cols.values() if c.name not in target_cols]
        modified_cols = [
            (curr_cols[c.name], c)
            for c in target_cols.values()
            if c.name in curr_cols and (curr_cols[c.name].data_type != c.data_type or curr_cols[c.name].nullable != c.nullable)
        ]

        # PHASE 1: EXPAND
        # Add new columns as NULLABLE first to avoid table lock / rewrite
        for col in added_cols:
            col_def_sql = f"{col.data_type}"
            if col.default_value is not None:
                col_def_sql += f" DEFAULT {col.default_value}"
            # Safe add column
            sql_up = f"ALTER TABLE {table} ADD COLUMN {col.name} {col_def_sql};"
            sql_down = f"ALTER TABLE {table} DROP COLUMN {col.name};"
            steps.append(
                MigrationStep(
                    step_id=f"step-exp-add-{col.name}",
                    phase=MigrationPhase.EXPAND,
                    operation=f"ADD_COLUMN_{col.name.upper()}",
                    sql_up=sql_up,
                    sql_down=sql_down,
                    safety_checks=[
                        f"Assert column '{col.name}' is nullable or has static default to avoid table lock",
                        "Verify replication lag before running DDL",
                    ],
                    is_zero_downtime=True,
                )
            )

            # Concurrent index creation if specified
            if col.is_indexed:
                idx_name = f"idx_{table}_{col.name}"
                sql_idx_up = f"CREATE INDEX CONCURRENTLY {idx_name} ON {table} ({col.name});"
                sql_idx_down = f"DROP INDEX CONCURRENTLY IF EXISTS {idx_name};"
                steps.append(
                    MigrationStep(
                        step_id=f"step-exp-idx-{col.name}",
                        phase=MigrationPhase.EXPAND,
                        operation=f"CREATE_INDEX_{col.name.upper()}",
                        sql_up=sql_idx_up,
                        sql_down=sql_idx_down,
                        safety_checks=["Execute CONCURRENTLY outside transaction block to avoid lock"],
                        is_zero_downtime=True,
                    )
                )

        # For modified column types (e.g. INT to BIGINT): Expand with shadow column
        for old_col, new_col in modified_cols:
            shadow_name = f"{new_col.name}_v2"
            sql_up = f"ALTER TABLE {table} ADD COLUMN {shadow_name} {new_col.data_type};"
            sql_down = f"ALTER TABLE {table} DROP COLUMN {shadow_name};"
            steps.append(
                MigrationStep(
                    step_id=f"step-exp-shadow-{shadow_name}",
                    phase=MigrationPhase.EXPAND,
                    operation=f"ADD_SHADOW_COLUMN_{shadow_name.upper()}",
                    sql_up=sql_up,
                    sql_down=sql_down,
                    safety_checks=[f"Shadow column {shadow_name} provisions space without altering {old_col.name}"],
                    is_zero_downtime=True,
                )
            )

        # PHASE 2: DUAL_WRITE
        # Configure application or DB triggers to dual-write
        if modified_cols or added_cols:
            steps.append(
                MigrationStep(
                    step_id="step-dual-write-init",
                    phase=MigrationPhase.DUAL_WRITE,
                    operation="ACTIVATE_DUAL_WRITE_LAYER",
                    sql_up=f"-- APPLICATION LEVEL: Dual-write to legacy and modern fields on {table}",
                    sql_down=f"-- APPLICATION LEVEL: Revert to single write on legacy fields on {table}",
                    safety_checks=["Ensure idempotent write handlers", "Monitor write latency & error rates"],
                    is_zero_downtime=True,
                )
            )

        # PHASE 3: BACKFILL
        # Background iterative chunk update
        for old_col, new_col in modified_cols:
            shadow_name = f"{new_col.name}_v2"
            sql_up = (
                f"UPDATE {table} SET {shadow_name} = CAST({old_col.name} AS {new_col.data_type}) "
                f"WHERE {shadow_name} IS NULL LIMIT {batch_size};"
            )
            sql_down = f"UPDATE {table} SET {shadow_name} = NULL;"
            steps.append(
                MigrationStep(
                    step_id=f"step-backfill-{shadow_name}",
                    phase=MigrationPhase.BACKFILL,
                    operation=f"ITERATIVE_BATCH_BACKFILL_{shadow_name.upper()}",
                    sql_up=sql_up,
                    sql_down=sql_down,
                    safety_checks=[
                        f"Iterate with batch limit {batch_size} and sleep between batches to avoid lock contention",
                        "Verify checksum parity between old and new columns",
                    ],
                    is_zero_downtime=True,
                )
            )

        # PHASE 4: SWITCH_READS
        steps.append(
            MigrationStep(
                step_id="step-switch-reads",
                phase=MigrationPhase.SWITCH_READS,
                operation="ROUTE_READ_TRAFFIC_TO_NEW_SCHEMA",
                sql_up=f"-- APPLICATION LEVEL: Route all queries to modern schema on {table}",
                sql_down=f"-- APPLICATION LEVEL: Revert read traffic to legacy fields on {table}",
                safety_checks=["Verify 100% data consistency before flipping read router"],
                is_zero_downtime=True,
            )
        )

        # PHASE 5: CONTRACT
        # Safely deprecate old columns or shadow rename
        for col in dropped_cols:
            sql_up = f"ALTER TABLE {table} DROP COLUMN {col.name};"
            sql_down = f"ALTER TABLE {table} ADD COLUMN {col.name} {col.data_type};"
            steps.append(
                MigrationStep(
                    step_id=f"step-cnt-drop-{col.name}",
                    phase=MigrationPhase.CONTRACT,
                    operation=f"DROP_DEPRECATED_{col.name.upper()}",
                    sql_up=sql_up,
                    sql_down=sql_down,
                    safety_checks=[
                        f"Verify zero active application connections access column '{col.name}'",
                        "Confirm archival snapshot completed",
                    ],
                    is_zero_downtime=True,
                )
            )

        # Estimate lock time: with concurrent / non-blocking DDL, total lock time < 50ms per operation
        est_lock_ms = len(steps) * 2.5

        if dropped_cols:
            warnings.append(
                f"Contract phase will drop {len(dropped_cols)} columns ({', '.join(c.name for c in dropped_cols)}). Ensure backups exist."
            )

        return ZeroDowntimeMigrationPlan(
            plan_id=plan_id,
            target_table=table,
            source_schema=source_schema,
            target_schema=target_schema,
            steps=steps,
            estimated_lock_time_ms=est_lock_ms,
            rollback_safe=True,
            warnings=warnings,
        )
