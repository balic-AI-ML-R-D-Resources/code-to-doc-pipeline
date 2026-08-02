"""
Markdown document generator.

Produces rich, human-readable functional documentation from enriched
FileDetail / ClassDetail structures. Generates one Markdown file per
module (directory), aggregating all classes within that module.

These Markdown files are the primary input for the Dify Knowledge Base.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from pathlib import Path
from typing import List

from src.models.schema import ClassDetail, FileDetail, MethodDetail

logger = logging.getLogger(__name__)


def _to_string(item: Any) -> str:
    """Safely convert any metadata item to a string representation."""
    if isinstance(item, dict):
        for key in ("name", "rule", "description", "value"):
            if key in item:
                return str(item[key])
        if item:
            return str(next(iter(item.values())))
        return ""
    return str(item)


def _render_method(m: MethodDetail) -> str:
    """Render a single method as Markdown."""
    lines = [
        f"### Method: `{m.signature}`",
        "",
    ]

    if m.functional_summary:
        lines.append(f"**Summary:** {m.functional_summary}")
        lines.append("")

    if m.business_rules:
        lines.append("**Business Rules:**")
        for rule in m.business_rules:
            lines.append(f"- {_to_string(rule)}")
        lines.append("")

    if m.parameters:
        lines.append("**Parameters:**")
        lines.append("| Name | Type | Description |")
        lines.append("|------|------|-------------|")
        for p in m.parameters:
            lines.append(f"| `{p.name}` | `{p.type}` | {p.description} |")
        lines.append("")

    if m.return_description:
        lines.append(f"**Returns:** {m.return_description}")
        lines.append("")

    if m.exceptions:
        lines.append("**Exceptions:** " + ", ".join(f"`{_to_string(e)}`" for e in m.exceptions))
        lines.append("")

    if m.calls:
        lines.append("**Calls:**")
        for c in m.calls:
            lines.append(f"- `{c.target_class}.{c.target_method}()`")
        lines.append("")

    if m.database_interactions:
        lines.append("**Database Interactions:**")
        lines.append("| Table | Operation |")
        lines.append("|-------|-----------|")
        for db in m.database_interactions:
            lines.append(f"| `{db.table_name}` | {db.operation} |")
        lines.append("")

    if m.external_services:
        lines.append("**External Services:** " + ", ".join(_to_string(s) for s in m.external_services))
        lines.append("")

    lines.append(f"*Lines {m.start_line}–{m.end_line}*" if m.start_line else "")
    lines.append("")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def _render_class(cls: ClassDetail) -> str:
    """Render a single class as Markdown."""
    lines = [
        f"## Class: `{cls.name}`",
        "",
        f"**File:** `{cls.filepath}`",
        f"**Kind:** {cls.kind}",
    ]

    if cls.superclass:
        lines.append(f"**Extends:** `{cls.superclass}`")
    if cls.interfaces:
        lines.append(f"**Implements:** {', '.join(f'`{_to_string(i)}`' for i in cls.interfaces)}")
    if cls.annotations:
        lines.append(f"**Annotations:** {', '.join(f'`{_to_string(a)}`' for a in cls.annotations)}")
    if cls.design_patterns:
        lines.append(f"**Design Patterns:** {', '.join(_to_string(p) for p in cls.design_patterns)}")

    lines.append("")

    if cls.purpose:
        lines.append(f"**Purpose:** {cls.purpose}")
        lines.append("")

    for m in cls.methods:
        lines.append(_render_method(m))

    return "\n".join(lines)


class MarkdownGenerator:
    """
    Generates per-module Markdown files from enriched FileDetail objects.
    """

    def __init__(self, output_dir: str | Path) -> None:
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, files: List[FileDetail], repo_name: str = "Repository") -> List[Path]:
        """
        Group files by module and generate one Markdown document per module.
        Returns the list of generated file paths.
        """
        # Group by module_name
        by_module: dict[str, List[FileDetail]] = defaultdict(list)
        for fd in files:
            by_module[fd.module_name].append(fd)

        generated: List[Path] = []

        for module_name, module_files in sorted(by_module.items()):
            safe_name = module_name.replace(".", "_").replace("<", "").replace(">", "") or "root"
            md_path = self._output_dir / f"{safe_name}.md"

            lines = [
                f"# Module: `{module_name}`",
                "",
                f"*Repository: {repo_name}*",
                "",
                f"**Files in this module:** {len(module_files)}",
                "",
                "---",
                "",
            ]

            for fd in module_files:
                lines.append(f"> **Source file:** `{fd.filepath}` ({fd.language.value})")
                lines.append("")

                for cls in fd.classes:
                    lines.append(_render_class(cls))

                if fd.standalone_functions:
                    lines.append("## Standalone Functions")
                    lines.append("")
                    for m in fd.standalone_functions:
                        lines.append(_render_method(m))

            md_path.write_text("\n".join(lines), encoding="utf-8")
            generated.append(md_path)
            logger.info("Generated %s", md_path)

        logger.info("Generated %d Markdown documents in %s", len(generated), self._output_dir)
        return generated
