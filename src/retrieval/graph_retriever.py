"""
Neo4j graph retriever for document generation.

Runs Cypher queries against the code knowledge graph to extract
call chains, dependency trees, inheritance hierarchies, and
data-flow relationships for BRD, HLD, and LLD generation.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List

from neo4j import GraphDatabase

from src.config import Neo4jConfig

logger = logging.getLogger(__name__)


@dataclass
class GraphContext:
    """Structured context retrieved from Neo4j."""
    call_graph: List[Dict[str, Any]] = field(default_factory=list)
    inheritance: List[Dict[str, Any]] = field(default_factory=list)
    data_flow: List[Dict[str, Any]] = field(default_factory=list)
    module_coupling: List[Dict[str, Any]] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)


class GraphRetriever:
    """Queries the Neo4j code knowledge graph."""

    def __init__(self, config: Neo4jConfig) -> None:
        self._driver = GraphDatabase.driver(
            config.uri, auth=(config.user, config.password)
        )
        logger.info("GraphRetriever connected to Neo4j at %s", config.uri)

    # ── Lifecycle ────────────────────────────────────────────────────────

    def close(self) -> None:
        self._driver.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    # ── BRD-oriented queries ─────────────────────────────────────────────

    def retrieve_for_brd(self) -> GraphContext:
        """
        Retrieve business-oriented graph data:
        - Data flow (which methods read/write which tables)
        - External service touchpoints
        - High-level call chains for business processes
        """
        ctx = GraphContext()

        # Data flow: methods ↔ tables
        ctx.data_flow = self._query("""
            MATCH (m:Method)-[r]->(t:Table)
            RETURN m.class_name AS class_name,
                   m.name AS method_name,
                   type(r) AS operation,
                   t.name AS table_name
            ORDER BY t.name, class_name
        """)

        # Top-level call chains (depth 1-2 for business flow overview)
        ctx.call_graph = self._query("""
            MATCH (m1:Method)-[:CALLS]->(m2:Method)
            WHERE m1.class_name <> m2.class_name
            RETURN m1.class_name AS source_class,
                   m1.name AS source_method,
                   m2.class_name AS target_class,
                   m2.name AS target_method
            ORDER BY source_class, source_method
            LIMIT 200
        """)

        # Stats
        ctx.stats = self._query_one("""
            MATCH (t:Table)
            WITH COUNT(t) AS tables
            MATCH (m:Method)
            WITH tables, COUNT(m) AS methods
            MATCH ()-[c:CALLS]->()
            RETURN tables, methods, COUNT(c) AS call_edges
        """) or {}

        logger.info("GraphRetriever BRD: %d data flows, %d cross-class calls",
                     len(ctx.data_flow), len(ctx.call_graph))
        return ctx

    # ── HLD-oriented queries ─────────────────────────────────────────────

    def retrieve_for_hld(self) -> GraphContext:
        """
        Retrieve architecture-oriented graph data:
        - Inheritance tree
        - Module coupling (cross-module calls)
        - Component dependency summary
        """
        ctx = GraphContext()

        # Inheritance / implementation
        ctx.inheritance = self._query("""
            MATCH (c:Class)-[r:INHERITS_FROM|IMPLEMENTS]->(parent:Class)
            RETURN c.name AS child_class,
                   c.filepath AS child_file,
                   type(r) AS relationship,
                   parent.name AS parent_class
            ORDER BY parent_class, child_class
        """)

        # Module coupling: cross-file calls
        ctx.module_coupling = self._query("""
            MATCH (m1:Method)-[:CALLS]->(m2:Method)
            WHERE m1.filepath IS NOT NULL AND m2.filepath IS NOT NULL
                  AND m1.filepath <> m2.filepath
            RETURN m1.filepath AS source_file,
                   m2.filepath AS target_file,
                   COUNT(*) AS call_count
            ORDER BY call_count DESC
            LIMIT 100
        """)

        # Cross-class call graph for component diagram
        ctx.call_graph = self._query("""
            MATCH (m1:Method)-[:CALLS]->(m2:Method)
            WHERE m1.class_name <> m2.class_name
            RETURN m1.class_name AS source_class,
                   m2.class_name AS target_class,
                   COUNT(*) AS call_count
            ORDER BY call_count DESC
            LIMIT 100
        """)

        # Data flow for architecture overview
        ctx.data_flow = self._query("""
            MATCH (m:Method)-[r]->(t:Table)
            RETURN m.class_name AS class_name,
                   type(r) AS operation,
                   t.name AS table_name
            ORDER BY class_name
        """)

        logger.info("GraphRetriever HLD: %d inheritance, %d coupling edges",
                     len(ctx.inheritance), len(ctx.module_coupling))
        return ctx

    # ── LLD-oriented queries ─────────────────────────────────────────────

    def retrieve_for_lld(self) -> GraphContext:
        """
        Retrieve detailed implementation graph data:
        - Full call graph with all edges
        - Complete inheritance hierarchy
        - All data flow operations
        """
        ctx = GraphContext()

        # Full call graph
        ctx.call_graph = self._query("""
            MATCH (m1:Method)-[:CALLS]->(m2:Method)
            RETURN m1.class_name AS source_class,
                   m1.name AS source_method,
                   m1.filepath AS source_file,
                   m2.class_name AS target_class,
                   m2.name AS target_method
            ORDER BY source_class, source_method
        """)

        # Full inheritance
        ctx.inheritance = self._query("""
            MATCH (c:Class)-[r:INHERITS_FROM|IMPLEMENTS]->(parent:Class)
            RETURN c.name AS child_class,
                   c.filepath AS child_file,
                   type(r) AS relationship,
                   parent.name AS parent_class
            ORDER BY parent_class, child_class
        """)

        # Full data flow
        ctx.data_flow = self._query("""
            MATCH (m:Method)-[r]->(t:Table)
            RETURN m.class_name AS class_name,
                   m.name AS method_name,
                   m.filepath AS filepath,
                   type(r) AS operation,
                   t.name AS table_name
            ORDER BY class_name, method_name
        """)

        logger.info("GraphRetriever LLD: %d call edges, %d data flows",
                     len(ctx.call_graph), len(ctx.data_flow))
        return ctx

    # ── Internal helpers ─────────────────────────────────────────────────

    def _query(self, cypher: str) -> List[Dict[str, Any]]:
        """Run a Cypher query and return list of dicts."""
        with self._driver.session() as session:
            result = session.run(cypher)
            return [dict(record) for record in result]

    def _query_one(self, cypher: str) -> Dict[str, Any] | None:
        """Run a Cypher query and return the first record."""
        with self._driver.session() as session:
            result = session.run(cypher)
            record = result.single()
            return dict(record) if record else None
