"""
PostgreSQL retriever for document generation.

Runs structured SQL queries against the codedoc schema to extract
metadata for BRD, HLD, and LLD generation contexts.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List

import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import PostgresConfig

logger = logging.getLogger(__name__)


@dataclass
class PgContext:
    """Structured context retrieved from PostgreSQL."""
    modules: List[Dict[str, Any]] = field(default_factory=list)
    classes: List[Dict[str, Any]] = field(default_factory=list)
    methods: List[Dict[str, Any]] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)


class PgRetriever:
    """Queries PostgreSQL for structured code metadata."""

    def __init__(self, config: PostgresConfig) -> None:
        self._config = config
        self._conn = None

    # ── Lifecycle ────────────────────────────────────────────────────────

    def connect(self) -> None:
        self._conn = psycopg2.connect(self._config.dsn)
        self._conn.autocommit = True
        logger.info("PgRetriever connected to PostgreSQL")

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, *args):
        self.close()

    # ── BRD-oriented queries ─────────────────────────────────────────────

    def retrieve_for_brd(self) -> PgContext:
        """
        Retrieve business-oriented data:
        - Class purposes and business rules
        - External service integrations
        - Database table interactions
        - High-level stats
        """
        ctx = PgContext()

        # Class-level business summaries
        ctx.classes = self._query("""
            SELECT c.name, c.kind, c.purpose, c.design_patterns,
                   f.filepath, f.module_name
            FROM classes c
            JOIN files f ON c.file_id = f.id
            WHERE c.purpose IS NOT NULL AND c.purpose != ''
            ORDER BY f.module_name, c.name
        """)

        # All business rules across methods
        ctx.methods = self._query("""
            SELECT m.name AS method_name, m.functional_summary,
                   m.business_rules, m.external_services,
                   m.database_interactions,
                   c.name AS class_name, f.module_name
            FROM methods m
            JOIN classes c ON m.class_id = c.id
            JOIN files f ON c.file_id = f.id
            WHERE m.business_rules != '[]'
               OR m.external_services != '[]'
               OR m.database_interactions != '[]'
               OR (m.functional_summary IS NOT NULL AND m.functional_summary != '')
            ORDER BY f.module_name, c.name, m.name
        """)

        # Stats
        ctx.stats = self._query_one("""
            SELECT
                (SELECT COUNT(*) FROM files) AS total_files,
                (SELECT COUNT(*) FROM classes) AS total_classes,
                (SELECT COUNT(*) FROM methods) AS total_methods,
                (SELECT COUNT(DISTINCT module_name) FROM files) AS total_modules
        """) or {}

        logger.info("PgRetriever BRD: %d classes, %d methods with business context",
                     len(ctx.classes), len(ctx.methods))
        return ctx

    # ── HLD-oriented queries ─────────────────────────────────────────────

    def retrieve_for_hld(self) -> PgContext:
        """
        Retrieve architecture-oriented data:
        - Module summaries with class counts
        - Class summaries with design patterns
        - Dependency stats
        """
        ctx = PgContext()

        # Module overview
        ctx.modules = self._query("""
            SELECT f.module_name,
                   COUNT(DISTINCT c.id) AS class_count,
                   COUNT(DISTINCT m.id) AS method_count,
                   ARRAY_AGG(DISTINCT c.name) AS class_names,
                   ARRAY_AGG(DISTINCT c.kind) AS class_kinds
            FROM files f
            LEFT JOIN classes c ON c.file_id = f.id
            LEFT JOIN methods m ON m.class_id = c.id
            GROUP BY f.module_name
            ORDER BY f.module_name
        """)

        # Classes with design patterns and purposes
        ctx.classes = self._query("""
            SELECT c.name, c.qualified_name, c.kind, c.purpose,
                   c.superclass, c.interfaces, c.design_patterns,
                   c.annotations, f.module_name, f.filepath
            FROM classes c
            JOIN files f ON c.file_id = f.id
            ORDER BY f.module_name, c.name
        """)

        # Stats
        ctx.stats = self._query_one("""
            SELECT
                (SELECT COUNT(*) FROM files) AS total_files,
                (SELECT COUNT(*) FROM classes) AS total_classes,
                (SELECT COUNT(*) FROM methods) AS total_methods,
                (SELECT COUNT(DISTINCT module_name) FROM files) AS total_modules
        """) or {}

        logger.info("PgRetriever HLD: %d modules, %d classes",
                     len(ctx.modules), len(ctx.classes))
        return ctx

    # ── LLD-oriented queries ─────────────────────────────────────────────

    def retrieve_for_lld(self) -> PgContext:
        """
        Retrieve detailed implementation data:
        - Full method details (signatures, params, calls, exceptions)
        - All class details
        - Database interactions
        """
        ctx = PgContext()

        # Full class details
        ctx.classes = self._query("""
            SELECT c.name, c.qualified_name, c.kind, c.purpose,
                   c.superclass, c.interfaces, c.design_patterns,
                   c.annotations, c.imports, f.module_name, f.filepath
            FROM classes c
            JOIN files f ON c.file_id = f.id
            ORDER BY f.module_name, c.name
        """)

        # Full method details
        ctx.methods = self._query("""
            SELECT m.name AS method_name, m.signature, m.visibility,
                   m.is_static, m.return_type, m.functional_summary,
                   m.business_rules, m.parameters, m.return_description,
                   m.exceptions, m.calls, m.database_interactions,
                   m.external_services, m.start_line, m.end_line,
                   c.name AS class_name, f.module_name, f.filepath
            FROM methods m
            JOIN classes c ON m.class_id = c.id
            JOIN files f ON c.file_id = f.id
            ORDER BY f.module_name, c.name, m.start_line
        """)

        # Stats
        ctx.stats = self._query_one("""
            SELECT
                (SELECT COUNT(*) FROM files) AS total_files,
                (SELECT COUNT(*) FROM classes) AS total_classes,
                (SELECT COUNT(*) FROM methods) AS total_methods,
                (SELECT COUNT(DISTINCT module_name) FROM files) AS total_modules
        """) or {}

        logger.info("PgRetriever LLD: %d classes, %d methods",
                     len(ctx.classes), len(ctx.methods))
        return ctx

    # ── Internal helpers ─────────────────────────────────────────────────

    def _query(self, sql: str) -> List[Dict[str, Any]]:
        """Run a query and return a list of dicts."""
        with self._conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql)
            rows = cur.fetchall()
        return [dict(r) for r in rows]

    def _query_one(self, sql: str) -> Dict[str, Any] | None:
        """Run a query and return the first row as a dict."""
        with self._conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql)
            row = cur.fetchone()
        return dict(row) if row else None
