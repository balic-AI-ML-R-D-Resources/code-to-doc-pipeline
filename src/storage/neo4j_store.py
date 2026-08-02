"""
Neo4j graph storage layer.

Creates graph nodes (File, Class, Method, Table) and relationships
(DEFINES, CALLS, WRITES_TO, READS_FROM, INHERITS_FROM, IMPLEMENTS)
from enriched code extraction data.
"""

from __future__ import annotations

import logging
from typing import List

from neo4j import GraphDatabase

from src.config import Neo4jConfig
from src.models.schema import FileDetail

logger = logging.getLogger(__name__)


class Neo4jStore:
    """Manages Neo4j connection and graph data insertion."""

    def __init__(self, config: Neo4jConfig) -> None:
        self._driver = GraphDatabase.driver(
            config.uri, auth=(config.user, config.password)
        )
        logger.info("Connected to Neo4j at %s", config.uri)

    # ── Lifecycle ────────────────────────────────────────────────────────

    def close(self) -> None:
        self._driver.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # ── Schema management ────────────────────────────────────────────────

    def init_constraints(self) -> None:
        """Create uniqueness constraints and indexes."""
        constraints = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (f:File) REQUIRE f.filepath IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Class) REQUIRE (c.name, c.filepath) IS UNIQUE",
            "CREATE INDEX IF NOT EXISTS FOR (m:Method) ON (m.name)",
            "CREATE INDEX IF NOT EXISTS FOR (t:Table) ON (t.name)",
        ]
        with self._driver.session() as session:
            for stmt in constraints:
                try:
                    session.run(stmt)
                except Exception as e:
                    logger.warning("Constraint/index creation note: %s", e)
        logger.info("Neo4j constraints initialized")

    def clear_all(self) -> None:
        """Delete all nodes and relationships (for clean re-runs)."""
        with self._driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        logger.info("Neo4j graph cleared")

    # ── Insertion ────────────────────────────────────────────────────────

    def insert_files(self, files: List[FileDetail]) -> None:
        """
        Insert the full extraction into Neo4j as a property graph.
        """
        with self._driver.session() as session:
            for fd in files:
                # ── File node ────────────────────────────────────────
                session.run(
                    """
                    MERGE (f:File {filepath: $filepath})
                    SET f.language = $language,
                        f.module   = $module
                    """,
                    filepath=fd.filepath,
                    language=fd.language.value,
                    module=fd.module_name,
                )

                all_classes = list(fd.classes)
                # Include standalone functions as a synthetic module node
                if fd.standalone_functions:
                    from src.models.schema import ClassDetail
                    all_classes.append(ClassDetail(
                        name="<module>",
                        filepath=fd.filepath,
                        language=fd.language,
                        kind="module",
                        methods=fd.standalone_functions,
                    ))

                for cls in all_classes:
                    # ── Class node ────────────────────────────────────
                    session.run(
                        """
                        MERGE (c:Class {name: $name, filepath: $filepath})
                        SET c.kind           = $kind,
                            c.purpose        = $purpose,
                            c.qualified_name = $qname
                        WITH c
                        MATCH (f:File {filepath: $filepath})
                        MERGE (f)-[:CONTAINS]->(c)
                        """,
                        name=cls.name,
                        filepath=cls.filepath,
                        kind=cls.kind,
                        purpose=cls.purpose,
                        qname=cls.qualified_name,
                    )

                    # ── Inheritance ───────────────────────────────────
                    if cls.superclass:
                        session.run(
                            """
                            MERGE (c:Class {name: $name, filepath: $filepath})
                            MERGE (parent:Class {name: $parent_name})
                            MERGE (c)-[:INHERITS_FROM]->(parent)
                            """,
                            name=cls.name,
                            filepath=cls.filepath,
                            parent_name=cls.superclass,
                        )

                    for iface in cls.interfaces:
                        session.run(
                            """
                            MERGE (c:Class {name: $name, filepath: $filepath})
                            MERGE (iface:Class {name: $iface_name})
                            MERGE (c)-[:IMPLEMENTS]->(iface)
                            """,
                            name=cls.name,
                            filepath=cls.filepath,
                            iface_name=iface,
                        )

                    # ── Methods ───────────────────────────────────────
                    for method in cls.methods:
                        session.run(
                            """
                            MERGE (c:Class {name: $class_name, filepath: $filepath})
                            MERGE (m:Method {
                                name: $method_name,
                                class_name: $class_name,
                                filepath: $filepath
                            })
                            SET m.signature          = $signature,
                                m.return_type        = $return_type,
                                m.visibility         = $visibility,
                                m.functional_summary = $summary
                            MERGE (c)-[:DEFINES]->(m)
                            """,
                            class_name=cls.name,
                            filepath=cls.filepath,
                            method_name=method.name,
                            signature=method.signature,
                            return_type=method.return_type,
                            visibility=method.visibility,
                            summary=method.functional_summary,
                        )

                        # ── Method calls → CALLS relationship ────────
                        for call in method.calls:
                            session.run(
                                """
                                MERGE (m1:Method {
                                    name: $caller_method,
                                    class_name: $caller_class,
                                    filepath: $filepath
                                })
                                MERGE (target_class:Class {name: $target_class})
                                MERGE (m2:Method {
                                    name: $target_method,
                                    class_name: $target_class
                                })
                                MERGE (target_class)-[:DEFINES]->(m2)
                                MERGE (m1)-[:CALLS]->(m2)
                                """,
                                caller_method=method.name,
                                caller_class=cls.name,
                                filepath=cls.filepath,
                                target_class=call.target_class,
                                target_method=call.target_method,
                            )

                        # ── Database interactions → Table nodes ──────
                        for db_int in method.database_interactions:
                            rel_type = {
                                "SELECT": "READS_FROM",
                                "INSERT": "WRITES_TO",
                                "UPDATE": "WRITES_TO",
                                "DELETE": "DELETES_FROM",
                            }.get(db_int.operation.upper(), "ACCESSES")

                            session.run(
                                f"""
                                MERGE (m:Method {{
                                    name: $method_name,
                                    class_name: $class_name,
                                    filepath: $filepath
                                }})
                                MERGE (t:Table {{name: $table_name}})
                                MERGE (m)-[:{rel_type}]->(t)
                                """,
                                method_name=method.name,
                                class_name=cls.name,
                                filepath=cls.filepath,
                                table_name=db_int.table_name,
                            )

        logger.info("Inserted %d files into Neo4j graph", len(files))
