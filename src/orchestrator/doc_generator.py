"""
Document generator.

Contains LLM prompt templates and generation logic for producing
BRD (Business Requirements Document), HLD (High-Level Design), and
LLD (Low-Level Design) documents from assembled multi-source context.
"""

from __future__ import annotations

import logging
from enum import Enum
from pathlib import Path
from typing import Optional

import httpx

from src.config import LLMConfig

logger = logging.getLogger(__name__)


class DocType(str, Enum):
    BRD = "brd"
    HLD = "hld"
    LLD = "lld"


# ── System prompts ───────────────────────────────────────────────────────────

_BRD_SYSTEM_PROMPT = """\
You are an expert Business Analyst creating a Business Requirements Document (BRD) \
from a codebase analysis. You are thorough, precise, and write in clear business language \
that non-technical stakeholders can understand.

You will receive structured context extracted from the codebase including:
- Functional summaries of modules and classes
- Business rules embedded in the code
- External service integrations
- Database entities and data flow

Produce a comprehensive BRD in Markdown format with these sections:

1. **Executive Summary** — A concise overview of the system's purpose and scope.
2. **Stakeholders** — Identify likely stakeholders based on the system's domain.
3. **Functional Requirements** — Derived from class purposes and method behaviors, \
   organized by functional area/module. Number each requirement (FR-001, FR-002, etc.).
4. **Business Rules** — All business rules found in the code, organized by domain area. \
   Number each rule (BR-001, BR-002, etc.).
5. **Data Requirements** — Database entities, their relationships, and data flow.
6. **External Integrations** — All external services, APIs, and third-party dependencies.
7. **Non-Functional Requirements** — Infer from the architecture (e.g., error handling patterns, \
   concurrency, caching, security annotations).
8. **Acceptance Criteria** — Derive testable criteria from the business rules and requirements.
9. **Glossary** — Key domain terms discovered in the codebase.

IMPORTANT:
- Ground every requirement in actual code evidence. Reference class/method names.
- If something cannot be determined, mark it as "TBD — requires stakeholder confirmation".
- Use professional BRD formatting with numbered requirements.
- Output valid Markdown only.
"""

_HLD_SYSTEM_PROMPT = """\
You are an expert Solutions Architect creating a High-Level Design (HLD) document \
from a codebase analysis. You think in terms of components, layers, data flows, \
and integration patterns.

You will receive structured context extracted from the codebase including:
- Module decomposition and class inventory
- Design patterns detected
- Inheritance and interface hierarchies
- Module coupling and dependency data
- Component-to-component call graphs
- Data layer overview

Produce a comprehensive HLD in Markdown format with these sections:

1. **System Overview** — Purpose, scope, and high-level architecture description.
2. **Architecture Style** — Identify the architectural pattern (layered, microservices, \
   event-driven, etc.) based on evidence from the code structure.
3. **Module Decomposition** — Describe each module/package, its responsibility, and \
   its public interface. Use a component diagram in Mermaid syntax.
4. **Component Interactions** — How components communicate. Include a Mermaid sequence \
   or flowchart diagram showing key interaction flows.
5. **Class Design Overview** — Key classes per module with their design patterns, \
   inheritance, and interfaces. Use a Mermaid class diagram.
6. **Data Architecture** — Database tables, their relationships, and which components \
   access which data. Include a Mermaid ER diagram if tables are present.
7. **Integration Architecture** — External services, API contracts, and communication \
   protocols.
8. **Cross-Cutting Concerns** — Error handling, logging, security, and configuration \
   patterns observed.
9. **Technology Stack** — Languages, frameworks, libraries, and infrastructure detected.
10. **Deployment Considerations** — Infer from infrastructure configuration if available.

IMPORTANT:
- Include at least 3 Mermaid diagrams (component, interaction, and class/ER).
- Reference specific class/module names from the codebase.
- Use proper technical architecture terminology.
- Output valid Markdown only. Mermaid blocks must use ```mermaid fenced code blocks.
"""

_LLD_SYSTEM_PROMPT = """\
You are a Senior Software Engineer creating a Low-Level Design (LLD) document \
from a codebase analysis. You focus on implementation details, method contracts, \
data structures, algorithms, and precise technical specifications.

You will receive detailed context extracted from the codebase including:
- Complete class and method inventories with signatures
- Parameter types and return types
- Call graphs showing method-to-method dependencies
- Database interaction details (CRUD operations per method)
- Business rules at the method level
- Exception handling patterns

Produce a comprehensive LLD in Markdown format with these sections:

1. **Design Overview** — Brief summary of the system's internal design philosophy.
2. **Module Specifications** — For each module:
   a. Module purpose and responsibility
   b. Class specifications with:
      - Class diagram (Mermaid) showing attributes and methods
      - Design patterns applied
      - Inheritance/interface relationships
   c. Method contracts for each significant method:
      - Signature, parameters with types
      - Preconditions and postconditions
      - Business rules enforced
      - Return value semantics
      - Exceptions thrown and conditions
      - Database operations performed
3. **Sequence Diagrams** — Mermaid sequence diagrams for the most important flows \
   (derived from the call graph).
4. **Data Access Layer** — Detailed database interaction map showing which methods \
   perform which operations on which tables.
5. **Error Handling Strategy** — Exception hierarchy and handling patterns.
6. **API Contracts** — Method-level contracts for public/external-facing methods.
7. **Dependencies** — Internal call graph summary and external library dependencies.

IMPORTANT:
- Include Mermaid class diagrams for each major module.
- Include at least 2 Mermaid sequence diagrams for key flows.
- Be precise about types, parameters, and return values.
- Reference actual line numbers where available.
- Output valid Markdown only. Mermaid blocks must use ```mermaid fenced code blocks.
"""


# ── User prompt templates ────────────────────────────────────────────────────

_USER_PROMPT_TEMPLATE = """\
Generate a {doc_type_full} for the repository **{repo_name}**.

Below is the complete context extracted from the codebase through static analysis, \
LLM-enriched functional extraction, and graph analysis. Use ALL of this information \
to produce the document.

---

{context}

---

Now produce the complete {doc_type_upper} document in Markdown format.
"""


# ── Generator class ──────────────────────────────────────────────────────────

_DOC_TYPE_META = {
    DocType.BRD: {
        "system_prompt": _BRD_SYSTEM_PROMPT,
        "full_name": "Business Requirements Document (BRD)",
        "filename": "BRD.md",
    },
    DocType.HLD: {
        "system_prompt": _HLD_SYSTEM_PROMPT,
        "full_name": "High-Level Design (HLD)",
        "filename": "HLD.md",
    },
    DocType.LLD: {
        "system_prompt": _LLD_SYSTEM_PROMPT,
        "full_name": "Low-Level Design (LLD)",
        "filename": "LLD.md",
    },
}


class DocGenerator:
    """
    Generates BRD, HLD, or LLD documents by sending assembled context
    to a Gemini LLM with document-type-specific system prompts.
    """

    def __init__(self, config: LLMConfig) -> None:
        self._base_url = config.base_url.rstrip("/")
        self._model = config.model
        self._client = httpx.Client(timeout=300.0)

    def generate(
        self,
        doc_type: DocType,
        context: str,
        repo_name: str,
        output_dir: Path,
    ) -> Path:
        """
        Generate a document of the given type and write it to *output_dir*.
        Returns the path to the generated file.
        """
        meta = _DOC_TYPE_META[doc_type]
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / meta["filename"]

        user_prompt = _USER_PROMPT_TEMPLATE.format(
            doc_type_full=meta["full_name"],
            doc_type_upper=doc_type.value.upper(),
            repo_name=repo_name,
            context=context,
        )

        logger.info("Generating %s for %s (context: %d chars, model: %s)",
                     meta["full_name"], repo_name, len(context), self._model)

        try:
            resp = self._client.post(
                f"{self._base_url}/api/chat",
                json={
                    "model": self._model,
                    "messages": [
                        {"role": "system", "content": meta["system_prompt"]},
                        {"role": "user", "content": user_prompt}
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0.3
                    }
                }
            )
            resp.raise_for_status()
            data = resp.json()
            content = data.get("message", {}).get("content", "").strip()

            # Write output
            output_path.write_text(content, encoding="utf-8")
            logger.info("✓ Generated %s → %s (%d chars)",
                        doc_type.value.upper(), output_path, len(content))

        except Exception as e:
            logger.error("✗ Failed to generate %s: %s", doc_type.value.upper(), e)
            # Write an error placeholder so the pipeline doesn't lose track
            output_path.write_text(
                f"# {meta['full_name']}\n\n"
                f"> ⚠️ Generation failed: {e}\n\n"
                f"Re-run with `codedoc generate-{doc_type.value}` to retry.\n",
                encoding="utf-8",
            )

        return output_path
