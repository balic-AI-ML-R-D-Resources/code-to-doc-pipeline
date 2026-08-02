"""
Dify Knowledge Base uploader.

Uploads generated Markdown documents to a Dify Knowledge Base dataset
via the Dify API. Each Markdown file becomes a document in the dataset,
chunked by headings for optimal retrieval.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import List, Optional

import httpx

from src.config import DifyConfig

logger = logging.getLogger(__name__)


class DifyKnowledgeUploader:
    """
    Uploads Markdown files to a Dify Knowledge Base dataset using the
    Dify REST API (v1).

    API reference: https://docs.dify.ai/guides/knowledge-base/maintain-dataset-via-api
    """

    def __init__(self, config: DifyConfig) -> None:
        self._base_url = config.api_base.rstrip("/")
        self._api_key = config.api_key
        self._dataset_id = config.dataset_id
        self._client = httpx.Client(
            headers={
                "Authorization": f"Bearer {self._api_key}",
            },
            timeout=60.0,
        )

    # ── Public API ───────────────────────────────────────────────────────

    def create_dataset(self, name: str, description: str = "") -> str:
        """
        Create a new Knowledge Base dataset and return its ID.
        If self._dataset_id is already set, this is a no-op.
        """
        if self._dataset_id:
            logger.info("Using existing dataset: %s", self._dataset_id)
            return self._dataset_id

        resp = self._client.post(
            f"{self._base_url}/datasets",
            json={
                "name": name,
                "description": description,
                "indexing_technique": "high_quality",
                "permission": "only_me",
            },
        )
        resp.raise_for_status()
        data = resp.json()
        self._dataset_id = data["id"]
        logger.info("Created dataset: %s (id=%s)", name, self._dataset_id)
        return self._dataset_id

    def upload_document(
        self,
        file_path: Path,
        *,
        chunk_separator: str = "\\n## ",
        chunk_max_tokens: int = 800,
    ) -> Optional[str]:
        """
        Upload a single Markdown file as a document to the dataset.
        Returns the document ID on success.
        """
        if not self._dataset_id:
            raise ValueError("No dataset_id configured. Call create_dataset() first.")

        url = f"{self._base_url}/datasets/{self._dataset_id}/document/create-by-file"

        process_rule = {
            "mode": "custom",
            "rules": {
                "pre_processing_rules": [
                    {"id": "remove_extra_spaces", "enabled": True},
                    {"id": "remove_urls_emails", "enabled": False},
                ],
                "segmentation": {
                    "separator": chunk_separator,
                    "max_tokens": chunk_max_tokens,
                },
            },
        }

        data_payload = {
            "indexing_technique": "high_quality",
            "process_rule": process_rule,
        }

        with open(file_path, "rb") as f:
            files = {
                "file": (file_path.name, f, "text/markdown"),
                "data": (None, json.dumps(data_payload), "application/json"),
            }
            resp = self._client.post(url, files=files)

        if resp.status_code in (200, 201):
            doc_data = resp.json()
            doc_id = doc_data.get("document", {}).get("id", "unknown")
            logger.info("  ✓ Uploaded %s → document %s", file_path.name, doc_id)
            return doc_id
        else:
            logger.error("  ✗ Failed to upload %s: %s %s",
                         file_path.name, resp.status_code, resp.text)
            return None

    def upload_all(self, markdown_dir: Path) -> List[str]:
        """
        Upload all .md files in a directory to the dataset.
        Returns list of successfully uploaded document IDs.
        """
        md_files = sorted(markdown_dir.glob("*.md"))
        if not md_files:
            logger.warning("No Markdown files found in %s", markdown_dir)
            return []

        logger.info("Uploading %d documents to dataset %s …", len(md_files), self._dataset_id)
        doc_ids: List[str] = []
        for md_path in md_files:
            doc_id = self.upload_document(md_path)
            if doc_id:
                doc_ids.append(doc_id)

        logger.info("Uploaded %d / %d documents", len(doc_ids), len(md_files))
        return doc_ids

    # ── Cleanup ──────────────────────────────────────────────────────────

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
