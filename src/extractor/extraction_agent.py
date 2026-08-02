"""
LLM Extraction Agent.

Takes the structural parse output from Tree-sitter (ClassDetail with raw source
but empty functional fields) and enriches each class/method with business-level
functional summaries, business rules, database interaction descriptions, and
design pattern identification — using a Gemini model via the google-genai SDK.
"""

from __future__ import annotations

import json
import logging
import time
from typing import List

import httpx

from src.config import LLMConfig
from src.models.schema import ClassDetail, FileDetail, MethodDetail

logger = logging.getLogger(__name__)

# ── Prompt templates ─────────────────────────────────────────────────────────

_CLASS_SYSTEM_PROMPT = """\
You are an expert software architect performing functional code analysis.

Given a class / module with its methods and source code, you must produce
a JSON object that enriches the provided structural skeleton with:

1. `purpose`        — 1-3 sentence business-level purpose of the class.
2. `design_patterns`— design patterns you detect (e.g. Repository, Factory, Strategy).
3. For each method:
   a. `functional_summary`      — what the method does in business terms.
   b. `business_rules`          — explicit rules (e.g. "order total must exceed $0").
   c. `return_description`      — what the return value represents.
   d. `database_interactions`   — tables read/written and operation type.
   e. `external_services`       — external APIs or services invoked.

IMPORTANT:
- Return ONLY valid JSON matching the provided schema.
- Do NOT hallucinate method names or classes that are not present.
- If information cannot be determined, use empty string or empty list.
"""

_CLASS_USER_TEMPLATE = """\
Analyze the following class and produce a functional enrichment JSON.

**Class name:** {class_name}
**File:** {filepath}
**Language:** {language}
**Kind:** {kind}
**Superclass:** {superclass}
**Interfaces:** {interfaces}
**Annotations:** {annotations}

### Methods
{methods_section}

Respond with a JSON object having keys: "purpose", "design_patterns", and "methods"
(a list of objects with keys: "name", "functional_summary", "business_rules",
"return_description", "database_interactions", "external_services").
Each database_interaction is {{"table_name": "...", "operation": "SELECT|INSERT|UPDATE|DELETE|UNKNOWN"}}.
"""


def _build_methods_section(methods: List[MethodDetail]) -> str:
    """Format the methods for the prompt."""
    parts: List[str] = []
    for m in methods:
        code_snippet = m.source_code or "(source not available)"
        # Truncate very long method bodies to avoid exceeding context
        if len(code_snippet) > 3000:
            code_snippet = code_snippet[:3000] + "\n// ... truncated ..."
        parts.append(
            f"#### `{m.signature}`\n"
            f"- Visibility: {m.visibility}\n"
            f"- Return type: {m.return_type}\n"
            f"- Parameters: {', '.join(p.name + ': ' + p.type for p in m.parameters)}\n"
            f"- Calls: {', '.join(c.target_class + '.' + c.target_method for c in m.calls)}\n"
            f"```\n{code_snippet}\n```\n"
        )
    return "\n".join(parts) if parts else "(no methods)"


# ── Extraction result merging ────────────────────────────────────────────────

def _merge_extraction(cls: ClassDetail, llm_output: dict) -> ClassDetail:
    """
    Merge the LLM JSON output back into the existing ClassDetail,
    only filling in fields the LLM was asked to produce.
    """
    cls.purpose = llm_output.get("purpose", cls.purpose)
    cls.design_patterns = llm_output.get("design_patterns", cls.design_patterns)

    # Build a lookup by method name for the LLM enrichments
    enriched_methods = {m["name"]: m for m in llm_output.get("methods", [])}

    for method in cls.methods:
        if method.name in enriched_methods:
            em = enriched_methods[method.name]
            method.functional_summary = em.get("functional_summary", method.functional_summary)
            method.business_rules = em.get("business_rules", method.business_rules)
            method.return_description = em.get("return_description", method.return_description)
            method.external_services = em.get("external_services", method.external_services)

            # Database interactions
            db_raw = em.get("database_interactions", [])
            from src.models.schema import DatabaseInteraction
            method.database_interactions = [
                DatabaseInteraction(
                    table_name=d.get("table_name", "?"),
                    operation=d.get("operation", "UNKNOWN"),
                )
                for d in db_raw
            ]

    return cls


# ── Main Agent class ─────────────────────────────────────────────────────────

class ExtractionAgent:
    """
    Sends parsed class structures to an LLM and receives functional enrichment.
    """

    def __init__(self, config: LLMConfig) -> None:
        self._base_url = config.base_url.rstrip("/")
        self._model = config.model
        self._client = httpx.Client(timeout=120.0)
        self._rpm_delay = 0.1  # lower delay for local model execution

    def enrich_class(self, cls: ClassDetail) -> ClassDetail:
        """Enrich a single ClassDetail with LLM-generated functional fields."""
        prompt = _CLASS_USER_TEMPLATE.format(
            class_name=cls.name,
            filepath=cls.filepath,
            language=cls.language.value,
            kind=cls.kind,
            superclass=cls.superclass or "—",
            interfaces=", ".join(cls.interfaces) if cls.interfaces else "—",
            annotations=", ".join(cls.annotations) if cls.annotations else "—",
            methods_section=_build_methods_section(cls.methods),
        )

        logger.info("Extracting functional detail for class: %s", cls.name)

        try:
            resp = self._client.post(
                f"{self._base_url}/api/chat",
                json={
                    "model": self._model,
                    "messages": [
                        {"role": "system", "content": _CLASS_SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.2
                    }
                }
            )
            resp.raise_for_status()
            data = resp.json()
            raw_text = data.get("message", {}).get("content", "").strip()
            llm_json = json.loads(raw_text)
            cls = _merge_extraction(cls, llm_json)
            logger.info("  ✓ Enriched %s (%d methods)", cls.name, len(cls.methods))
        except json.JSONDecodeError as e:
            logger.warning("  ✗ JSON parse error for %s: %s", cls.name, e)
        except Exception as e:
            logger.warning("  ✗ LLM call failed for %s: %s", cls.name, e)

        time.sleep(self._rpm_delay)
        return cls

    def enrich_files(self, files: List[FileDetail]) -> List[FileDetail]:
        """
        Enrich all classes across all files.
        Standalone functions are wrapped in a synthetic class for processing.
        """
        for file_detail in files:
            for i, cls in enumerate(file_detail.classes):
                file_detail.classes[i] = self.enrich_class(cls)

            # Wrap standalone functions in a synthetic class for extraction
            if file_detail.standalone_functions:
                synthetic = ClassDetail(
                    name="<module>",
                    filepath=file_detail.filepath,
                    language=file_detail.language,
                    kind="module",
                    methods=file_detail.standalone_functions,
                )
                enriched = self.enrich_class(synthetic)
                file_detail.standalone_functions = enriched.methods

        return files
