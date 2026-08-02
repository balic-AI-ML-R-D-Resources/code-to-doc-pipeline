"""
Pydantic models for structured code extraction output.

These models define the schema that the LLM Extraction Agent must produce.
They also serve as the canonical data shape for PostgreSQL / Neo4j insertion
and Markdown generation.
"""

from __future__ import annotations

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


# ── Enums ────────────────────────────────────────────────────────────────────

class Language(str, Enum):
    JAVA = "java"
    PYTHON = "python"
    TYPESCRIPT = "typescript"
    UNKNOWN = "unknown"


# ── Leaf-level models ────────────────────────────────────────────────────────

class ParameterInfo(BaseModel):
    """Describes a single method/function parameter."""
    name: str = Field(description="Parameter name")
    type: str = Field(description="Declared or inferred type")
    description: str = Field(default="", description="Business-level description of the parameter")


class MethodCall(BaseModel):
    """A reference to another method called from within a method body."""
    target_class: str = Field(description="The class or module that owns the target method")
    target_method: str = Field(description="Name of the called method")


class DatabaseInteraction(BaseModel):
    """Captures a read or write to a database table detected in the method."""
    table_name: str = Field(description="Name of the database table")
    operation: str = Field(description="Type of operation: SELECT, INSERT, UPDATE, DELETE, or UNKNOWN")


# ── Method model ─────────────────────────────────────────────────────────────

class MethodDetail(BaseModel):
    """Full functional extraction for a single method / function."""
    name: str = Field(description="Name of the method or function")
    signature: str = Field(description="Complete signature including return type and parameters")
    visibility: str = Field(default="public", description="Access modifier: public, private, protected, package-private")
    is_static: bool = Field(default=False)
    return_type: str = Field(default="void", description="Return type of the method")

    # Functional fields (populated by LLM extraction agent)
    functional_summary: str = Field(
        default="",
        description="High-level, business-functional summary of what this method does"
    )
    business_rules: List[str] = Field(
        default_factory=list,
        description="Business rules enforced by this method (e.g. 'Payment must be completed within 30s')"
    )
    parameters: List[ParameterInfo] = Field(default_factory=list)
    return_description: str = Field(default="", description="What the return value represents")
    exceptions: List[str] = Field(
        default_factory=list,
        description="Exceptions thrown and under what conditions"
    )

    # Dependency fields
    calls: List[MethodCall] = Field(
        default_factory=list,
        description="Other methods/functions called from this method"
    )
    database_interactions: List[DatabaseInteraction] = Field(
        default_factory=list,
        description="Database tables read from or written to"
    )
    external_services: List[str] = Field(
        default_factory=list,
        description="External APIs or services invoked (e.g. 'Stripe Payment API')"
    )

    # Raw source (optional, can be large)
    source_code: Optional[str] = Field(
        default=None,
        description="Raw source code of the method body (may be omitted for very large methods)"
    )
    start_line: Optional[int] = None
    end_line: Optional[int] = None


# ── Class / Module model ─────────────────────────────────────────────────────

class ClassDetail(BaseModel):
    """Full functional extraction for a single class, interface, or module."""
    name: str = Field(description="Name of the class or module")
    qualified_name: str = Field(default="", description="Fully qualified name (e.g. com.app.order.OrderService)")
    filepath: str = Field(description="Relative path of the source file in the repository")
    language: Language = Field(default=Language.UNKNOWN)
    kind: str = Field(default="class", description="Kind: class, interface, enum, abstract_class, module")

    # Structural
    superclass: Optional[str] = Field(default=None, description="Parent class, if any")
    interfaces: List[str] = Field(default_factory=list, description="Implemented interfaces")
    annotations: List[str] = Field(default_factory=list, description="Decorators or annotations on the class")
    imports: List[str] = Field(default_factory=list, description="Import statements in the file")

    # Functional (populated by LLM)
    purpose: str = Field(
        default="",
        description="Overall business purpose of this class (1-3 sentences)"
    )
    design_patterns: List[str] = Field(
        default_factory=list,
        description="Design patterns detected (e.g. 'Repository', 'Singleton', 'Strategy')"
    )

    methods: List[MethodDetail] = Field(default_factory=list)


# ── File model ───────────────────────────────────────────────────────────────

class FileDetail(BaseModel):
    """Represents a single parsed source file."""
    filepath: str = Field(description="Relative path from the repository root")
    language: Language = Field(default=Language.UNKNOWN)
    module_name: str = Field(default="", description="Logical module or package name")
    classes: List[ClassDetail] = Field(default_factory=list)
    standalone_functions: List[MethodDetail] = Field(
        default_factory=list,
        description="Top-level functions not belonging to any class (e.g. in Python)"
    )


# ── Repository model ────────────────────────────────────────────────────────

class RepositoryExtraction(BaseModel):
    """Top-level container: the full extraction result for a repository."""
    repo_name: str = Field(description="Name of the repository")
    repo_url: str = Field(default="", description="Git remote URL if available")
    files: List[FileDetail] = Field(default_factory=list)

    @property
    def total_classes(self) -> int:
        return sum(len(f.classes) for f in self.files)

    @property
    def total_methods(self) -> int:
        return sum(
            len(c.methods)
            for f in self.files
            for c in f.classes
        ) + sum(len(f.standalone_functions) for f in self.files)
