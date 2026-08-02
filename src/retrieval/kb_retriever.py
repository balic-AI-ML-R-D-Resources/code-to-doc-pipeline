"""
Dify Knowledge Base retriever.

Queries the Dify retrieval API to fetch semantically relevant document
chunks from the Knowledge Base. These chunks contain the functional
Markdown documentation generated during the ingestion pipeline.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import List, Optional

import httpx

from src.config import DifyConfig

logger = logging.getLogger(__name__)


@dataclass
class KBChunk:
    """A single chunk returned from the Dify KB retrieval API."""
    content: str
    score: float
    document_name: str = ""
    segment_id: str = ""


class KBRetriever:
    """
    Retrieves semantically relevant chunks from a Dify Knowledge Base
    dataset using the retrieval API.
    """

    def __init__(self, config: DifyConfig) -> None:
        self._base_url = config.api_base.rstrip("/")
        self._api_key = config.api_key
        self._dataset_id = config.dataset_id
        self._client = httpx.Client(
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=30.0,
        )

    # ── Public API ───────────────────────────────────────────────────────

    def retrieve(
        self,
        query: str,
        *,
        top_k: int = 10,
        score_threshold: float = 0.3,
    ) -> List[KBChunk]:
        """
        Retrieve relevant chunks for *query* from the Dify KB.

        Returns an empty list (with a warning) if the KB is unavailable,
        allowing the pipeline to degrade gracefully.
        """
        if not self._dataset_id or not self._api_key:
            logger.warning("Dify KB not configured — skipping KB retrieval")
            return []

        url = f"{self._base_url}/datasets/{self._dataset_id}/retrieve"

        try:
            resp = self._client.post(
                url,
                json={
                    "query": query,
                    "retrieval_model": {
                        "search_method": "semantic_search",
                        "reranking_enable": False,
                        "top_k": top_k,
                        "score_threshold_enabled": True,
                        "score_threshold": score_threshold,
                    },
                },
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPStatusError as e:
            logger.warning("Dify KB retrieval HTTP error: %s", e)
            return []
        except httpx.ConnectError:
            logger.warning("Cannot connect to Dify — skipping KB retrieval")
            return []
        except Exception as e:
            logger.warning("Dify KB retrieval failed: %s", e)
            return []

        records = data.get("records", [])
        chunks: List[KBChunk] = []
        for rec in records:
            segment = rec.get("segment", {})
            chunks.append(KBChunk(
                content=segment.get("content", ""),
                score=rec.get("score", 0.0),
                document_name=rec.get("document", {}).get("name", ""),
                segment_id=segment.get("id", ""),
            ))

        logger.info("KB retrieval for %r → %d chunks", query[:60], len(chunks))
        return chunks

    def retrieve_for_brd(self, repo_name: str) -> List[KBChunk]:
        """Retrieve KB chunks relevant to BRD generation."""
        queries = [
            f"{repo_name} business requirements functional purpose",
            f"{repo_name} business rules validation constraints",
            f"{repo_name} external services integrations APIs",
            f"{repo_name} database tables data entities",
        ]
        return self._multi_query(queries)

    def retrieve_for_hld(self, repo_name: str) -> List[KBChunk]:
        """Retrieve KB chunks relevant to HLD generation."""
        queries = [
            f"{repo_name} modules components architecture",
            f"{repo_name} design patterns service layer",
            f"{repo_name} class purpose summary overview",
            f"{repo_name} dependencies integrations data flow",
        ]
        return self._multi_query(queries)

    def retrieve_for_lld(self, repo_name: str) -> List[KBChunk]:
        """Retrieve KB chunks relevant to LLD generation."""
        queries = [
            f"{repo_name} method signature parameters return type",
            f"{repo_name} class methods implementation details",
            f"{repo_name} database interactions CRUD operations",
            f"{repo_name} exceptions error handling calls",
        ]
        return self._multi_query(queries)

    # ── Internal ─────────────────────────────────────────────────────────

    def _multi_query(self, queries: List[str], top_k: int = 5) -> List[KBChunk]:
        """Run multiple queries and merge + deduplicate results."""
        seen_ids: set[str] = set()
        all_chunks: List[KBChunk] = []

        for q in queries:
            for chunk in self.retrieve(q, top_k=top_k):
                if chunk.segment_id not in seen_ids:
                    seen_ids.add(chunk.segment_id)
                    all_chunks.append(chunk)

        # Sort by score descending
        all_chunks.sort(key=lambda c: c.score, reverse=True)
        return all_chunks

    # ── Cleanup ──────────────────────────────────────────────────────────

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
