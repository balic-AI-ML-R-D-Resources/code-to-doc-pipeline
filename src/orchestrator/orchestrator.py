"""
Document Orchestrator.

Top-level coordinator that drives the full document generation pipeline:
    Retrieve (KB + PostgreSQL + Neo4j)  →  Assemble Context  →  Generate Document

Handles graceful degradation when individual data sources are unavailable.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional

from src.config import AppConfig
from src.orchestrator.context_assembler import (
    assemble_brd_context,
    assemble_hld_context,
    assemble_lld_context,
)
from src.orchestrator.doc_generator import DocGenerator, DocType
from src.retrieval.kb_retriever import KBRetriever, KBChunk
from src.retrieval.pg_retriever import PgRetriever, PgContext
from src.retrieval.graph_retriever import GraphRetriever, GraphContext

logger = logging.getLogger(__name__)


class DocOrchestrator:
    """
    Coordinates multi-source retrieval, context assembly, and LLM-driven
    document generation for BRD, HLD, and LLD documents.

    Usage::

        config = load_config()
        orch = DocOrchestrator(config)
        path = orch.generate_brd("my-repo")
    """

    def __init__(
        self,
        config: AppConfig,
        *,
        skip_kb: bool = False,
        output_dir: Optional[Path] = None,
    ) -> None:
        self._config = config
        self._skip_kb = skip_kb
        self._output_dir = output_dir or config.docs_output_dir
        self._generator = DocGenerator(config.llm)

    # ── Public API ───────────────────────────────────────────────────────

    def generate_brd(self, repo_name: str) -> Path:
        """Generate a Business Requirements Document."""
        logger.info("━━ Generating BRD for %s ━━", repo_name)

        kb_chunks = self._retrieve_kb("brd", repo_name)
        pg_ctx = self._retrieve_pg("brd")
        graph_ctx = self._retrieve_graph("brd")

        context = assemble_brd_context(
            kb_chunks=kb_chunks,
            pg_ctx=pg_ctx,
            graph_ctx=graph_ctx,
            repo_name=repo_name,
        )

        return self._generator.generate(
            DocType.BRD, context, repo_name, self._output_dir
        )

    def generate_hld(self, repo_name: str) -> Path:
        """Generate a High-Level Design document."""
        logger.info("━━ Generating HLD for %s ━━", repo_name)

        kb_chunks = self._retrieve_kb("hld", repo_name)
        pg_ctx = self._retrieve_pg("hld")
        graph_ctx = self._retrieve_graph("hld")

        context = assemble_hld_context(
            kb_chunks=kb_chunks,
            pg_ctx=pg_ctx,
            graph_ctx=graph_ctx,
            repo_name=repo_name,
        )

        return self._generator.generate(
            DocType.HLD, context, repo_name, self._output_dir
        )

    def generate_lld(self, repo_name: str) -> Path:
        """Generate a Low-Level Design document."""
        logger.info("━━ Generating LLD for %s ━━", repo_name)

        kb_chunks = self._retrieve_kb("lld", repo_name)
        pg_ctx = self._retrieve_pg("lld")
        graph_ctx = self._retrieve_graph("lld")

        context = assemble_lld_context(
            kb_chunks=kb_chunks,
            pg_ctx=pg_ctx,
            graph_ctx=graph_ctx,
            repo_name=repo_name,
        )

        return self._generator.generate(
            DocType.LLD, context, repo_name, self._output_dir
        )

    def generate_all(self, repo_name: str) -> List[Path]:
        """Generate BRD, HLD, and LLD in sequence."""
        logger.info("━━ Generating ALL documents for %s ━━", repo_name)
        return [
            self.generate_brd(repo_name),
            self.generate_hld(repo_name),
            self.generate_lld(repo_name),
        ]

    # ── Retrieval helpers (with graceful degradation) ────────────────────

    def _retrieve_kb(self, doc_type: str, repo_name: str) -> List[KBChunk]:
        """Retrieve from Dify KB, returning empty list on failure."""
        if self._skip_kb:
            logger.info("Skipping KB retrieval (--skip-kb)")
            return []

        try:
            with KBRetriever(self._config.dify) as retriever:
                if doc_type == "brd":
                    return retriever.retrieve_for_brd(repo_name)
                elif doc_type == "hld":
                    return retriever.retrieve_for_hld(repo_name)
                else:
                    return retriever.retrieve_for_lld(repo_name)
        except Exception as e:
            logger.warning("KB retrieval failed (continuing without KB): %s", e)
            return []

    def _retrieve_pg(self, doc_type: str) -> PgContext:
        """Retrieve from PostgreSQL, returning empty context on failure."""
        try:
            with PgRetriever(self._config.postgres) as retriever:
                if doc_type == "brd":
                    return retriever.retrieve_for_brd()
                elif doc_type == "hld":
                    return retriever.retrieve_for_hld()
                else:
                    return retriever.retrieve_for_lld()
        except Exception as e:
            logger.warning("PostgreSQL retrieval failed (continuing without PG): %s", e)
            return PgContext()

    def _retrieve_graph(self, doc_type: str) -> GraphContext:
        """Retrieve from Neo4j, returning empty context on failure."""
        try:
            with GraphRetriever(self._config.neo4j) as retriever:
                if doc_type == "brd":
                    return retriever.retrieve_for_brd()
                elif doc_type == "hld":
                    return retriever.retrieve_for_hld()
                else:
                    return retriever.retrieve_for_lld()
        except Exception as e:
            logger.warning("Neo4j retrieval failed (continuing without graph): %s", e)
            return GraphContext()
