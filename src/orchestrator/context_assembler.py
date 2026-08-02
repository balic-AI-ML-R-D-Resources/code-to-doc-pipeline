"""
Context assembler.

Merges retrieval results from the Dify Knowledge Base, PostgreSQL,
and Neo4j into unified, structured context strings optimized for
each document type (BRD, HLD, LLD).

Each assembler produces labeled Markdown sections that the LLM can
reason over to generate the target document.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List

from src.retrieval.kb_retriever import KBChunk
from src.retrieval.pg_retriever import PgContext
from src.retrieval.graph_retriever import GraphContext

logger = logging.getLogger(__name__)


def _json_field(value: Any) -> Any:
    """Parse a JSONB field if it's a string, otherwise return as-is."""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    return value


# ── BRD Context Assembly ─────────────────────────────────────────────────────

def assemble_brd_context(
    *,
    kb_chunks: List[KBChunk],
    pg_ctx: PgContext,
    graph_ctx: GraphContext,
    repo_name: str,
) -> str:
    """
    Assemble context optimized for Business Requirements Document generation.

    Sections:
    1. Repository overview & stats
    2. Functional summaries from KB
    3. Business rules
    4. External service integrations
    5. Database entities & data flow
    """
    sections: List[str] = []

    # ── Section 1: Overview ──────────────────────────────────────────────
    stats = pg_ctx.stats
    sections.append(f"""## Repository Overview
- **Name:** {repo_name}
- **Total files:** {stats.get('total_files', '?')}
- **Total modules:** {stats.get('total_modules', '?')}
- **Total classes:** {stats.get('total_classes', '?')}
- **Total methods:** {stats.get('total_methods', '?')}
""")

    # ── Section 2: KB functional summaries ───────────────────────────────
    if kb_chunks:
        sections.append("## Functional Documentation (from Knowledge Base)\n")
        for i, chunk in enumerate(kb_chunks[:15], 1):
            sections.append(f"### KB Chunk {i} (score: {chunk.score:.2f}, source: {chunk.document_name})")
            sections.append(chunk.content)
            sections.append("")

    # ── Section 3: Class purposes ────────────────────────────────────────
    if pg_ctx.classes:
        sections.append("## Class / Component Purposes\n")
        for cls in pg_ctx.classes:
            purpose = cls.get("purpose", "")
            if purpose:
                patterns = _json_field(cls.get("design_patterns", []))
                pattern_str = f" | Patterns: {', '.join(patterns)}" if patterns else ""
                sections.append(
                    f"- **{cls['name']}** ({cls.get('kind', 'class')}, "
                    f"module: `{cls.get('module_name', '?')}`){pattern_str}\n"
                    f"  {purpose}\n"
                )

    # ── Section 4: Business rules ────────────────────────────────────────
    rules_methods = [m for m in pg_ctx.methods if _json_field(m.get("business_rules", [])) ]
    if rules_methods:
        sections.append("## Business Rules\n")
        for m in rules_methods:
            rules = _json_field(m["business_rules"])
            if rules:
                sections.append(f"**{m.get('class_name', '?')}.{m['method_name']}:**")
                for rule in rules:
                    sections.append(f"  - {rule}")
                sections.append("")

    # ── Section 5: External services ─────────────────────────────────────
    ext_methods = [m for m in pg_ctx.methods if _json_field(m.get("external_services", []))]
    if ext_methods:
        sections.append("## External Service Integrations\n")
        for m in ext_methods:
            services = _json_field(m["external_services"])
            sections.append(
                f"- **{m.get('class_name', '?')}.{m['method_name']}** → "
                f"{', '.join(services)}"
            )
        sections.append("")

    # ── Section 6: Data entities (from graph) ────────────────────────────
    if graph_ctx.data_flow:
        sections.append("## Database Entities & Data Flow\n")
        # Group by table
        tables: Dict[str, List[str]] = {}
        for df in graph_ctx.data_flow:
            tbl = df.get("table_name", "?")
            op = df.get("operation", "ACCESSES")
            cls = df.get("class_name", "?")
            method = df.get("method_name", "?")
            tables.setdefault(tbl, []).append(f"{cls}.{method} ({op})")

        for tbl, ops in sorted(tables.items()):
            sections.append(f"### Table: `{tbl}`")
            for op in ops:
                sections.append(f"  - {op}")
            sections.append("")

    context = "\n".join(sections)
    logger.info("Assembled BRD context: %d chars", len(context))
    return context


# ── HLD Context Assembly ─────────────────────────────────────────────────────

def assemble_hld_context(
    *,
    kb_chunks: List[KBChunk],
    pg_ctx: PgContext,
    graph_ctx: GraphContext,
    repo_name: str,
) -> str:
    """
    Assemble context optimized for High-Level Design document generation.

    Sections:
    1. Repository overview & stats
    2. KB architectural documentation
    3. Module decomposition
    4. Class inventory with design patterns
    5. Inheritance & interface hierarchy
    6. Module coupling analysis
    7. Component dependency graph
    8. Data layer overview
    """
    sections: List[str] = []

    # ── Section 1: Overview ──────────────────────────────────────────────
    stats = pg_ctx.stats
    sections.append(f"""## Repository Overview
- **Name:** {repo_name}
- **Total files:** {stats.get('total_files', '?')}
- **Total modules:** {stats.get('total_modules', '?')}
- **Total classes:** {stats.get('total_classes', '?')}
- **Total methods:** {stats.get('total_methods', '?')}
""")

    # ── Section 2: KB documentation ──────────────────────────────────────
    if kb_chunks:
        sections.append("## Architecture Documentation (from Knowledge Base)\n")
        for i, chunk in enumerate(kb_chunks[:12], 1):
            sections.append(f"### KB Chunk {i} (score: {chunk.score:.2f})")
            sections.append(chunk.content)
            sections.append("")

    # ── Section 3: Module decomposition ──────────────────────────────────
    if pg_ctx.modules:
        sections.append("## Module Decomposition\n")
        for mod in pg_ctx.modules:
            class_names = mod.get("class_names", []) or []
            # Filter out None values
            class_names = [c for c in class_names if c]
            sections.append(
                f"### Module: `{mod.get('module_name', '?')}`\n"
                f"- Classes: {mod.get('class_count', 0)}\n"
                f"- Methods: {mod.get('method_count', 0)}\n"
                f"- Class list: {', '.join(f'`{c}`' for c in class_names)}\n"
            )

    # ── Section 4: Class inventory ───────────────────────────────────────
    if pg_ctx.classes:
        sections.append("## Class Inventory\n")
        sections.append("| Class | Kind | Module | Purpose | Design Patterns |")
        sections.append("|-------|------|--------|---------|-----------------|")
        for cls in pg_ctx.classes:
            patterns = _json_field(cls.get("design_patterns", []))
            pattern_str = ", ".join(patterns) if patterns else "—"
            purpose = (cls.get("purpose", "") or "—")[:120]
            sections.append(
                f"| `{cls['name']}` | {cls.get('kind', '?')} | "
                f"`{cls.get('module_name', '?')}` | {purpose} | {pattern_str} |"
            )
        sections.append("")

    # ── Section 5: Inheritance hierarchy ─────────────────────────────────
    if graph_ctx.inheritance:
        sections.append("## Inheritance & Interface Hierarchy\n")
        for rel in graph_ctx.inheritance:
            arrow = "extends" if rel.get("relationship") == "INHERITS_FROM" else "implements"
            sections.append(
                f"- `{rel.get('child_class', '?')}` {arrow} `{rel.get('parent_class', '?')}`"
            )
        sections.append("")

    # ── Section 6: Module coupling ───────────────────────────────────────
    if graph_ctx.module_coupling:
        sections.append("## Module Coupling (Cross-File Dependencies)\n")
        sections.append("| Source File | Target File | Call Count |")
        sections.append("|------------|------------|-----------|")
        for mc in graph_ctx.module_coupling[:30]:
            sections.append(
                f"| `{mc.get('source_file', '?')}` | "
                f"`{mc.get('target_file', '?')}` | "
                f"{mc.get('call_count', 0)} |"
            )
        sections.append("")

    # ── Section 7: Component dependency graph ────────────────────────────
    if graph_ctx.call_graph:
        sections.append("## Component Dependencies (Class-to-Class Calls)\n")
        sections.append("| Source Class | Target Class | Call Count |")
        sections.append("|-------------|-------------|-----------|")
        for cg in graph_ctx.call_graph[:40]:
            sections.append(
                f"| `{cg.get('source_class', '?')}` | "
                f"`{cg.get('target_class', '?')}` | "
                f"{cg.get('call_count', 0)} |"
            )
        sections.append("")

    # ── Section 8: Data layer ────────────────────────────────────────────
    if graph_ctx.data_flow:
        sections.append("## Data Layer Overview\n")
        tables: Dict[str, set] = {}
        for df in graph_ctx.data_flow:
            tbl = df.get("table_name", "?")
            cls = df.get("class_name", "?")
            op = df.get("operation", "ACCESSES")
            tables.setdefault(tbl, set()).add(f"{cls} ({op})")

        for tbl, accessors in sorted(tables.items()):
            sections.append(f"- **`{tbl}`** ← {', '.join(sorted(accessors))}")
        sections.append("")

    context = "\n".join(sections)
    logger.info("Assembled HLD context: %d chars", len(context))
    return context


# ── LLD Context Assembly ─────────────────────────────────────────────────────

def assemble_lld_context(
    *,
    kb_chunks: List[KBChunk],
    pg_ctx: PgContext,
    graph_ctx: GraphContext,
    repo_name: str,
) -> str:
    """
    Assemble context optimized for Low-Level Design document generation.

    Sections:
    1. Repository stats
    2. KB detailed documentation
    3. Per-class detailed design (methods, params, return types)
    4. Full call graph
    5. Full inheritance hierarchy
    6. Database interaction details
    """
    sections: List[str] = []

    # ── Section 1: Overview ──────────────────────────────────────────────
    stats = pg_ctx.stats
    sections.append(f"""## Repository Overview
- **Name:** {repo_name}
- **Total files:** {stats.get('total_files', '?')}
- **Total modules:** {stats.get('total_modules', '?')}
- **Total classes:** {stats.get('total_classes', '?')}
- **Total methods:** {stats.get('total_methods', '?')}
""")

    # ── Section 2: KB documentation ──────────────────────────────────────
    if kb_chunks:
        sections.append("## Detailed Documentation (from Knowledge Base)\n")
        for i, chunk in enumerate(kb_chunks[:20], 1):
            sections.append(f"### KB Chunk {i} (score: {chunk.score:.2f})")
            sections.append(chunk.content)
            sections.append("")

    # ── Section 3: Per-class detailed design ─────────────────────────────
    if pg_ctx.classes and pg_ctx.methods:
        # Group methods by class
        methods_by_class: Dict[str, List[Dict]] = {}
        for m in pg_ctx.methods:
            key = f"{m.get('module_name', '?')}/{m.get('class_name', '?')}"
            methods_by_class.setdefault(key, []).append(m)

        sections.append("## Class & Method Detailed Design\n")

        for cls in pg_ctx.classes:
            key = f"{cls.get('module_name', '?')}/{cls['name']}"
            sections.append(f"### Class: `{cls['name']}`")
            sections.append(f"- **File:** `{cls.get('filepath', '?')}`")
            sections.append(f"- **Module:** `{cls.get('module_name', '?')}`")
            sections.append(f"- **Kind:** {cls.get('kind', '?')}")

            if cls.get("purpose"):
                sections.append(f"- **Purpose:** {cls['purpose']}")
            if cls.get("superclass"):
                sections.append(f"- **Extends:** `{cls['superclass']}`")

            interfaces = _json_field(cls.get("interfaces", []))
            if interfaces:
                sections.append(f"- **Implements:** {', '.join(f'`{i}`' for i in interfaces)}")

            patterns = _json_field(cls.get("design_patterns", []))
            if patterns:
                sections.append(f"- **Design Patterns:** {', '.join(patterns)}")

            annotations = _json_field(cls.get("annotations", []))
            if annotations:
                sections.append(f"- **Annotations:** {', '.join(f'`{a}`' for a in annotations)}")

            sections.append("")

            # Methods for this class
            class_methods = methods_by_class.get(key, [])
            if class_methods:
                for m in class_methods:
                    sections.append(f"#### Method: `{m.get('signature', m['method_name'])}`")
                    sections.append(f"- **Visibility:** {m.get('visibility', '?')}")
                    sections.append(f"- **Return type:** `{m.get('return_type', '?')}`")
                    sections.append(f"- **Static:** {m.get('is_static', False)}")

                    if m.get("functional_summary"):
                        sections.append(f"- **Summary:** {m['functional_summary']}")
                    if m.get("return_description"):
                        sections.append(f"- **Returns:** {m['return_description']}")

                    params = _json_field(m.get("parameters", []))
                    if params:
                        sections.append("- **Parameters:**")
                        for p in params:
                            desc = p.get("description", "")
                            sections.append(f"  - `{p.get('name', '?')}`: `{p.get('type', '?')}` {desc}")

                    rules = _json_field(m.get("business_rules", []))
                    if rules:
                        sections.append("- **Business Rules:**")
                        for rule in rules:
                            sections.append(f"  - {rule}")

                    exceptions = _json_field(m.get("exceptions", []))
                    if exceptions:
                        sections.append(f"- **Exceptions:** {', '.join(f'`{e}`' for e in exceptions)}")

                    calls = _json_field(m.get("calls", []))
                    if calls:
                        sections.append("- **Calls:**")
                        for c in calls:
                            sections.append(f"  - `{c.get('target_class', '?')}.{c.get('target_method', '?')}()`")

                    db_ints = _json_field(m.get("database_interactions", []))
                    if db_ints:
                        sections.append("- **DB Interactions:**")
                        for d in db_ints:
                            sections.append(f"  - `{d.get('table_name', '?')}` ({d.get('operation', '?')})")

                    ext_svc = _json_field(m.get("external_services", []))
                    if ext_svc:
                        sections.append(f"- **External Services:** {', '.join(ext_svc)}")

                    if m.get("start_line"):
                        sections.append(f"- **Lines:** {m['start_line']}–{m.get('end_line', '?')}")

                    sections.append("")
            sections.append("---\n")

    # ── Section 4: Full call graph ───────────────────────────────────────
    if graph_ctx.call_graph:
        sections.append("## Call Graph\n")
        for cg in graph_ctx.call_graph:
            sections.append(
                f"- `{cg.get('source_class', '?')}.{cg.get('source_method', '?')}()` → "
                f"`{cg.get('target_class', '?')}.{cg.get('target_method', '?')}()`"
            )
        sections.append("")

    # ── Section 5: Inheritance ───────────────────────────────────────────
    if graph_ctx.inheritance:
        sections.append("## Inheritance Hierarchy\n")
        for rel in graph_ctx.inheritance:
            arrow = "extends" if rel.get("relationship") == "INHERITS_FROM" else "implements"
            sections.append(
                f"- `{rel.get('child_class', '?')}` {arrow} `{rel.get('parent_class', '?')}`"
            )
        sections.append("")

    # ── Section 6: Database interactions ─────────────────────────────────
    if graph_ctx.data_flow:
        sections.append("## Database Interaction Map\n")
        sections.append("| Class | Method | Table | Operation |")
        sections.append("|-------|--------|-------|-----------|")
        for df in graph_ctx.data_flow:
            sections.append(
                f"| `{df.get('class_name', '?')}` | `{df.get('method_name', '?')}` | "
                f"`{df.get('table_name', '?')}` | {df.get('operation', '?')} |"
            )
        sections.append("")

    context = "\n".join(sections)
    logger.info("Assembled LLD context: %d chars", len(context))
    return context
