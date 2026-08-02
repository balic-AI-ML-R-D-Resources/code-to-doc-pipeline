"""
Tree-sitter based code parser.

Scans a repository directory, parses source files for supported languages
(Java, Python, TypeScript), and extracts structural information into
the canonical Pydantic models — without running the LLM.

The LLM Extraction Agent enriches these structures with business-functional
meaning in a subsequent step.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional, Dict

import tree_sitter_java as ts_java
import tree_sitter_python as ts_python
import tree_sitter_typescript as ts_typescript
from tree_sitter import Language as TSLanguage, Parser, Node

from src.models.schema import (
    Language,
    MethodDetail,
    ParameterInfo,
    MethodCall,
    ClassDetail,
    FileDetail,
)

logger = logging.getLogger(__name__)

# ── Language registry ────────────────────────────────────────────────────────

_LANG_REGISTRY: Dict[Language, TSLanguage] = {}


def _init_languages() -> None:
    """Lazily initialise tree-sitter Language objects."""
    global _LANG_REGISTRY
    if _LANG_REGISTRY:
        return
    _LANG_REGISTRY = {
        Language.JAVA: TSLanguage(ts_java.language()),
        Language.PYTHON: TSLanguage(ts_python.language()),
        Language.TYPESCRIPT: TSLanguage(ts_typescript.language_typescript()),
    }


_EXT_TO_LANG: Dict[str, Language] = {
    ".java": Language.JAVA,
    ".py": Language.PYTHON,
    ".ts": Language.TYPESCRIPT,
    ".tsx": Language.TYPESCRIPT,
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def _text(node: Node, source: bytes) -> str:
    """Extract UTF-8 text for a node."""
    return source[node.start_byte:node.end_byte].decode("utf-8", errors="replace")


def _children_of_type(node: Node, *types: str) -> List[Node]:
    """Return immediate children matching any of the given node types."""
    return [c for c in node.children if c.type in types]


def _find_all(node: Node, *types: str) -> List[Node]:
    """Recursively find all descendant nodes matching any of the given types."""
    results: List[Node] = []
    stack = [node]
    while stack:
        current = stack.pop()
        if current.type in types:
            results.append(current)
        stack.extend(reversed(current.children))
    return results


# ── Java-specific extraction ─────────────────────────────────────────────────

def _extract_java_methods(class_node: Node, source: bytes) -> List[MethodDetail]:
    """Extract methods from a Java class/interface node."""
    methods: List[MethodDetail] = []
    for method_node in _find_all(class_node, "method_declaration", "constructor_declaration"):
        name_node = method_node.child_by_field_name("name")
        name = _text(name_node, source) if name_node else "<anonymous>"

        # Return type
        ret_type = "void"
        type_node = method_node.child_by_field_name("type")
        if type_node:
            ret_type = _text(type_node, source)

        # Parameters
        params: List[ParameterInfo] = []
        params_node = method_node.child_by_field_name("parameters")
        if params_node:
            for param in _children_of_type(params_node, "formal_parameter", "spread_parameter"):
                p_type_node = param.child_by_field_name("type")
                p_name_node = param.child_by_field_name("name")
                params.append(ParameterInfo(
                    name=_text(p_name_node, source) if p_name_node else "?",
                    type=_text(p_type_node, source) if p_type_node else "?",
                ))

        # Visibility
        modifiers = _children_of_type(method_node, "modifiers")
        visibility = "package-private"
        is_static = False
        for mod_node in modifiers:
            mod_text = _text(mod_node, source)
            if "public" in mod_text:
                visibility = "public"
            elif "private" in mod_text:
                visibility = "private"
            elif "protected" in mod_text:
                visibility = "protected"
            if "static" in mod_text:
                is_static = True

        # Method calls (shallow: method_invocation nodes)
        calls: List[MethodCall] = []
        for inv in _find_all(method_node, "method_invocation"):
            obj_node = inv.child_by_field_name("object")
            inv_name_node = inv.child_by_field_name("name")
            calls.append(MethodCall(
                target_class=_text(obj_node, source) if obj_node else "this",
                target_method=_text(inv_name_node, source) if inv_name_node else "?",
            ))

        # Exceptions (throws clause)
        exceptions: List[str] = []
        for throws in _children_of_type(method_node, "throws"):
            exceptions.extend(_text(throws, source).replace("throws", "").strip().split(","))

        body_node = method_node.child_by_field_name("body")
        source_code = _text(body_node, source) if body_node else None

        methods.append(MethodDetail(
            name=name,
            signature=_text(method_node, source).split("{")[0].strip(),
            visibility=visibility,
            is_static=is_static,
            return_type=ret_type,
            parameters=params,
            calls=calls,
            exceptions=[e.strip() for e in exceptions if e.strip()],
            source_code=source_code,
            start_line=method_node.start_point[0] + 1,
            end_line=method_node.end_point[0] + 1,
        ))
    return methods


def _extract_java_classes(root: Node, source: bytes, filepath: str) -> List[ClassDetail]:
    """Extract class-level detail from a Java file's root node."""
    classes: List[ClassDetail] = []
    for class_node in _find_all(root, "class_declaration", "interface_declaration", "enum_declaration"):
        name_node = class_node.child_by_field_name("name")
        name = _text(name_node, source) if name_node else "<anonymous>"

        # Kind
        kind_map = {
            "class_declaration": "class",
            "interface_declaration": "interface",
            "enum_declaration": "enum",
        }
        kind = kind_map.get(class_node.type, "class")

        # Superclass
        superclass: Optional[str] = None
        super_node = class_node.child_by_field_name("superclass")
        if super_node:
            superclass = _text(super_node, source).replace("extends", "").strip()

        # Interfaces
        interfaces: List[str] = []
        impl_node = class_node.child_by_field_name("interfaces")
        if impl_node:
            interfaces = [
                _text(t, source)
                for t in _find_all(impl_node, "type_identifier")
            ]

        # Annotations
        annotations: List[str] = []
        for ann in _find_all(class_node, "marker_annotation", "annotation"):
            annotations.append(_text(ann, source))

        # Imports (file level, not class level)
        imports: List[str] = [
            _text(imp, source).replace("import ", "").rstrip(";").strip()
            for imp in _find_all(root, "import_declaration")
        ]

        methods = _extract_java_methods(class_node, source)

        classes.append(ClassDetail(
            name=name,
            filepath=filepath,
            language=Language.JAVA,
            kind=kind,
            superclass=superclass,
            interfaces=interfaces,
            annotations=annotations,
            imports=imports,
            methods=methods,
        ))
    return classes


# ── Python-specific extraction ───────────────────────────────────────────────

def _extract_python_methods(parent: Node, source: bytes) -> List[MethodDetail]:
    """Extract functions/methods from a Python class or module node."""
    methods: List[MethodDetail] = []
    for func_node in _children_of_type(parent, "function_definition"):
        name_node = func_node.child_by_field_name("name")
        name = _text(name_node, source) if name_node else "<lambda>"

        # Parameters
        params: List[ParameterInfo] = []
        params_node = func_node.child_by_field_name("parameters")
        if params_node:
            for param in _find_all(params_node, "identifier", "typed_parameter", "default_parameter"):
                if param.type == "identifier":
                    params.append(ParameterInfo(name=_text(param, source), type="Any"))
                else:
                    p_name = param.child_by_field_name("name")
                    p_type = param.child_by_field_name("type")
                    params.append(ParameterInfo(
                        name=_text(p_name, source) if p_name else "?",
                        type=_text(p_type, source) if p_type else "Any",
                    ))

        # Return type annotation
        ret_type = "Any"
        ret_node = func_node.child_by_field_name("return_type")
        if ret_node:
            ret_type = _text(ret_node, source).lstrip("->").strip()

        # Calls
        calls: List[MethodCall] = []
        for call in _find_all(func_node, "call"):
            fn = call.child_by_field_name("function")
            if fn:
                fn_text = _text(fn, source)
                if "." in fn_text:
                    parts = fn_text.rsplit(".", 1)
                    calls.append(MethodCall(target_class=parts[0], target_method=parts[1]))
                else:
                    calls.append(MethodCall(target_class="<module>", target_method=fn_text))

        # Decorators
        decorators = [_text(d, source) for d in _children_of_type(func_node, "decorator")]
        visibility = "private" if name.startswith("_") else "public"
        is_static = any("@staticmethod" in d for d in decorators)

        body_node = func_node.child_by_field_name("body")
        source_code = _text(body_node, source) if body_node else None

        methods.append(MethodDetail(
            name=name,
            signature=f"def {name}({', '.join(p.name for p in params)}) -> {ret_type}",
            visibility=visibility,
            is_static=is_static,
            return_type=ret_type,
            parameters=params,
            calls=calls,
            source_code=source_code,
            start_line=func_node.start_point[0] + 1,
            end_line=func_node.end_point[0] + 1,
        ))
    return methods


def _extract_python_classes(root: Node, source: bytes, filepath: str) -> tuple[List[ClassDetail], List[MethodDetail]]:
    """Extract class and top-level function detail from a Python file."""
    classes: List[ClassDetail] = []

    # Imports
    imports: List[str] = []
    for imp in _find_all(root, "import_statement", "import_from_statement"):
        imports.append(_text(imp, source))

    for class_node in _find_all(root, "class_definition"):
        name_node = class_node.child_by_field_name("name")
        name = _text(name_node, source) if name_node else "<anonymous>"

        # Superclass(es)
        superclass: Optional[str] = None
        bases = class_node.child_by_field_name("superclasses")
        if bases:
            superclass = _text(bases, source).strip("()")

        # Decorators
        decorators = [_text(d, source) for d in _children_of_type(class_node, "decorator")]

        body = class_node.child_by_field_name("body")
        methods = _extract_python_methods(body, source) if body else []

        classes.append(ClassDetail(
            name=name,
            filepath=filepath,
            language=Language.PYTHON,
            kind="class",
            superclass=superclass,
            annotations=decorators,
            imports=imports,
            methods=methods,
        ))

    # Top-level functions (not inside a class)
    standalone = _extract_python_methods(root, source)

    return classes, standalone


# ── TypeScript-specific extraction ───────────────────────────────────────────

def _extract_ts_methods(parent: Node, source: bytes) -> List[MethodDetail]:
    """Extract methods from a TypeScript class or top-level functions."""
    methods: List[MethodDetail] = []
    for func_node in _find_all(parent, "method_definition", "function_declaration", "arrow_function"):
        name_node = func_node.child_by_field_name("name")
        name = _text(name_node, source) if name_node else "<anonymous>"

        # Parameters
        params: List[ParameterInfo] = []
        params_node = func_node.child_by_field_name("parameters")
        if params_node:
            for param in _find_all(params_node, "required_parameter", "optional_parameter"):
                p_name = param.child_by_field_name("pattern") or param.child_by_field_name("name")
                p_type = param.child_by_field_name("type")
                params.append(ParameterInfo(
                    name=_text(p_name, source) if p_name else "?",
                    type=_text(p_type, source).lstrip(":").strip() if p_type else "any",
                ))

        # Return type
        ret_type = "any"
        ret_node = func_node.child_by_field_name("return_type")
        if ret_node:
            ret_type = _text(ret_node, source).lstrip(":").strip()

        body_node = func_node.child_by_field_name("body")
        source_code = _text(body_node, source) if body_node else None

        methods.append(MethodDetail(
            name=name,
            signature=f"{name}({', '.join(p.name for p in params)}): {ret_type}",
            return_type=ret_type,
            parameters=params,
            source_code=source_code,
            start_line=func_node.start_point[0] + 1,
            end_line=func_node.end_point[0] + 1,
        ))
    return methods


def _extract_ts_classes(root: Node, source: bytes, filepath: str) -> tuple[List[ClassDetail], List[MethodDetail]]:
    """Extract classes and standalone functions from a TypeScript file."""
    classes: List[ClassDetail] = []
    imports: List[str] = [
        _text(imp, source) for imp in _find_all(root, "import_statement")
    ]

    for class_node in _find_all(root, "class_declaration"):
        name_node = class_node.child_by_field_name("name")
        name = _text(name_node, source) if name_node else "<anonymous>"

        body = class_node.child_by_field_name("body")
        methods = _extract_ts_methods(body, source) if body else []

        classes.append(ClassDetail(
            name=name,
            filepath=filepath,
            language=Language.TYPESCRIPT,
            kind="class",
            imports=imports,
            methods=methods,
        ))

    standalone = _extract_ts_methods(root, source)
    return classes, standalone


# ── Main parser class ────────────────────────────────────────────────────────

class TreeSitterParser:
    """
    Scans a directory tree and uses tree-sitter grammars to produce
    a list of ``FileDetail`` objects containing structural code information.
    """

    SKIP_DIRS = {
        ".git", "node_modules", "__pycache__", ".idea", ".vscode",
        "build", "dist", "target", ".gradle", "venv", ".venv",
    }

    def __init__(self) -> None:
        _init_languages()

    # ── Public API ───────────────────────────────────────────────────────

    def parse_directory(self, root_dir: str | Path) -> List[FileDetail]:
        """
        Recursively scan *root_dir* and return ``FileDetail`` for every
        supported source file found.
        """
        root = Path(root_dir)
        if not root.is_dir():
            raise ValueError(f"Not a directory: {root}")

        results: List[FileDetail] = []
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if any(skip in path.parts for skip in self.SKIP_DIRS):
                continue

            lang = _EXT_TO_LANG.get(path.suffix.lower())
            if lang is None:
                continue

            try:
                fd = self._parse_file(path, root, lang)
                if fd:
                    results.append(fd)
                    logger.info("Parsed %s (%d classes, %d standalone functions)",
                                fd.filepath, len(fd.classes), len(fd.standalone_functions))
            except Exception:
                logger.exception("Failed to parse %s", path)

        logger.info("Parsed %d files total", len(results))
        return results

    # ── Internal ─────────────────────────────────────────────────────────

    def _parse_file(self, path: Path, repo_root: Path, lang: Language) -> Optional[FileDetail]:
        """Parse a single file and return a FileDetail."""
        source = path.read_bytes()
        if not source.strip():
            return None

        ts_lang = _LANG_REGISTRY[lang]
        parser = Parser(ts_lang)
        tree = parser.parse(source)
        root_node = tree.root_node

        rel_path = str(path.relative_to(repo_root)).replace("\\", "/")

        # Derive module name from directory structure
        module_parts = list(path.relative_to(repo_root).parent.parts)
        module_name = ".".join(module_parts) if module_parts else "<root>"

        classes: List[ClassDetail] = []
        standalone: List[MethodDetail] = []

        if lang == Language.JAVA:
            classes = _extract_java_classes(root_node, source, rel_path)
        elif lang == Language.PYTHON:
            classes, standalone = _extract_python_classes(root_node, source, rel_path)
        elif lang == Language.TYPESCRIPT:
            classes, standalone = _extract_ts_classes(root_node, source, rel_path)

        return FileDetail(
            filepath=rel_path,
            language=lang,
            module_name=module_name,
            classes=classes,
            standalone_functions=standalone,
        )
