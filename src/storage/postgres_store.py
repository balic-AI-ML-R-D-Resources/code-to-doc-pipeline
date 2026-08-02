"""
PostgreSQL storage layer.

Creates the relational schema and inserts parsed/enriched code structures
into files → classes → methods tables.
"""

from __future__ import annotations

import json
import logging
from typing import List

import psycopg2
from psycopg2.extras import execute_values

from src.config import PostgresConfig
from src.models.schema import FileDetail

logger = logging.getLogger(__name__)

# ── DDL ──────────────────────────────────────────────────────────────────────

_DDL = """\
CREATE TABLE IF NOT EXISTS files (
    id          SERIAL PRIMARY KEY,
    filepath    VARCHAR(512) UNIQUE NOT NULL,
    language    VARCHAR(20),
    module_name VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS classes (
    id              SERIAL PRIMARY KEY,
    file_id         INT REFERENCES files(id) ON DELETE CASCADE,
    name            VARCHAR(255) NOT NULL,
    qualified_name  VARCHAR(512),
    kind            VARCHAR(50),
    purpose         TEXT,
    superclass      VARCHAR(255),
    interfaces      JSONB DEFAULT '[]',
    annotations     JSONB DEFAULT '[]',
    design_patterns JSONB DEFAULT '[]',
    imports         JSONB DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS methods (
    id                    SERIAL PRIMARY KEY,
    class_id              INT REFERENCES classes(id) ON DELETE CASCADE,
    name                  VARCHAR(255) NOT NULL,
    signature             TEXT,
    visibility            VARCHAR(20),
    is_static             BOOLEAN DEFAULT FALSE,
    return_type           VARCHAR(255),
    functional_summary    TEXT,
    business_rules        JSONB DEFAULT '[]',
    parameters            JSONB DEFAULT '[]',
    return_description    TEXT,
    exceptions            JSONB DEFAULT '[]',
    calls                 JSONB DEFAULT '[]',
    database_interactions JSONB DEFAULT '[]',
    external_services     JSONB DEFAULT '[]',
    start_line            INT,
    end_line              INT
);

CREATE INDEX IF NOT EXISTS idx_classes_file_id ON classes(file_id);
CREATE INDEX IF NOT EXISTS idx_methods_class_id ON methods(class_id);
CREATE INDEX IF NOT EXISTS idx_files_module ON files(module_name);
"""


class PostgresStore:
    """Manages the PostgreSQL connection and data insertion."""

    def __init__(self, config: PostgresConfig) -> None:
        self._config = config
        self._conn = None

    # ── Lifecycle ────────────────────────────────────────────────────────

    def connect(self) -> None:
        """Open a connection to PostgreSQL."""
        self._conn = psycopg2.connect(self._config.dsn)
        self._conn.autocommit = False
        logger.info("Connected to PostgreSQL at %s:%s/%s",
                     self._config.host, self._config.port, self._config.database)

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._conn.rollback()
        self.close()

    # ── Schema management ────────────────────────────────────────────────

    def init_schema(self) -> None:
        """Create tables if they do not exist."""
        with self._conn.cursor() as cur:
            cur.execute(_DDL)
        self._conn.commit()
        logger.info("PostgreSQL schema initialized")

    def drop_all(self) -> None:
        """Drop all tables (for clean re-runs)."""
        with self._conn.cursor() as cur:
            cur.execute("DROP TABLE IF EXISTS methods CASCADE")
            cur.execute("DROP TABLE IF EXISTS classes CASCADE")
            cur.execute("DROP TABLE IF EXISTS files CASCADE")
        self._conn.commit()
        logger.info("PostgreSQL tables dropped")

    # ── Insertion ────────────────────────────────────────────────────────

    def insert_files(self, files: List[FileDetail]) -> None:
        """Insert all parsed file data into the database."""
        with self._conn.cursor() as cur:
            for fd in files:
                # Upsert file
                cur.execute(
                    """
                    INSERT INTO files (filepath, language, module_name)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (filepath) DO UPDATE
                        SET language = EXCLUDED.language,
                            module_name = EXCLUDED.module_name
                    RETURNING id
                    """,
                    (fd.filepath, fd.language.value, fd.module_name),
                )
                file_id = cur.fetchone()[0]

                # Insert classes
                all_classes = list(fd.classes)
                # Wrap standalone functions as a synthetic class
                if fd.standalone_functions:
                    from src.models.schema import ClassDetail, Language
                    synthetic = ClassDetail(
                        name="<module>",
                        filepath=fd.filepath,
                        language=fd.language,
                        kind="module",
                        purpose="Top-level functions",
                        methods=fd.standalone_functions,
                    )
                    all_classes.append(synthetic)

                for cls in all_classes:
                    cur.execute(
                        """
                        INSERT INTO classes
                            (file_id, name, qualified_name, kind, purpose,
                             superclass, interfaces, annotations,
                             design_patterns, imports)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (
                            file_id,
                            cls.name,
                            cls.qualified_name,
                            cls.kind,
                            cls.purpose,
                            cls.superclass,
                            json.dumps(cls.interfaces),
                            json.dumps(cls.annotations),
                            json.dumps(cls.design_patterns),
                            json.dumps(cls.imports),
                        ),
                    )
                    class_id = cur.fetchone()[0]

                    # Insert methods
                    if cls.methods:
                        method_rows = []
                        for m in cls.methods:
                            method_rows.append((
                                class_id,
                                m.name,
                                m.signature,
                                m.visibility,
                                m.is_static,
                                m.return_type,
                                m.functional_summary,
                                json.dumps(m.business_rules),
                                json.dumps([p.model_dump() for p in m.parameters]),
                                m.return_description,
                                json.dumps(m.exceptions),
                                json.dumps([c.model_dump() for c in m.calls]),
                                json.dumps([d.model_dump() for d in m.database_interactions]),
                                json.dumps(m.external_services),
                                m.start_line,
                                m.end_line,
                            ))
                        execute_values(
                            cur,
                            """
                            INSERT INTO methods
                                (class_id, name, signature, visibility, is_static,
                                 return_type, functional_summary, business_rules,
                                 parameters, return_description, exceptions,
                                 calls, database_interactions, external_services,
                                 start_line, end_line)
                            VALUES %s
                            """,
                            method_rows,
                        )

        self._conn.commit()
        logger.info("Inserted %d files into PostgreSQL", len(files))
