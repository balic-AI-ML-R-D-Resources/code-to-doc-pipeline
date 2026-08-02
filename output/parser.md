# Module: `parser`

*Repository: src*

**Files in this module:** 2

---

> **Source file:** `parser/__init__.py` (python)

> **Source file:** `parser/tree_sitter_parser.py` (python)

## Class: `TreeSitterParser`

**File:** `parser/tree_sitter_parser.py`
**Kind:** class
**Design Patterns:** Strategy

**Purpose:** The TreeSitterParser class is responsible for parsing source code files in a directory using the Tree-sitter library. It identifies supported file types, extracts classes and functions from them, and returns detailed information about each file.

### Method: `def __init__(self) -> None`

**Summary:** Initializes the parser with necessary configurations or languages.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>._init_languages()`

*Lines 405–406*

---

### Method: `def parse_directory(self, ?, root_dir, str, Path) -> List[FileDetail]`

**Summary:** Recursively scans a directory for supported source files and parses them to extract class and function details.

**Business Rules:**
- T
- h
- e
-  
- d
- i
- r
- e
- c
- t
- o
- r
- y
-  
- m
- u
- s
- t
-  
- b
- e
-  
- v
- a
- l
- i
- d
- ,
-  
- a
- n
- d
-  
- o
- n
- l
- y
-  
- s
- u
- p
- p
- o
- r
- t
- e
- d
-  
- f
- i
- l
- e
-  
- t
- y
- p
- e
- s
-  
- s
- h
- o
- u
- l
- d
-  
- b
- e
-  
- p
- r
- o
- c
- e
- s
- s
- e
- d
- .

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str | Path` |  |
| `root_dir` | `Any` |  |
| `str` | `Any` |  |
| `Path` | `Any` |  |

**Returns:** A list of FileDetail objects containing parsed information about each file.

**Calls:**
- `<module>.Path()`
- `root.is_dir()`
- `<module>.ValueError()`
- `<module>.sorted()`
- `root.rglob()`
- `path.is_file()`
- `<module>.any()`
- `_EXT_TO_LANG.get()`
- `path.suffix.lower()`
- `self._parse_file()`
- `results.append()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`
- `logger.exception()`
- `logger.info()`
- `<module>.len()`

*Lines 410–440*

---

### Method: `def _parse_file(self, ?, path, Path, ?, repo_root, Path, ?, lang, Language) -> Optional[FileDetail]`

**Summary:** Parses a single source code file to extract class and function details using the Tree-sitter library.

**Business Rules:**
- T
- h
- e
-  
- f
- i
- l
- e
-  
- m
- u
- s
- t
-  
- c
- o
- n
- t
- a
- i
- n
-  
- v
- a
- l
- i
- d
-  
- s
- o
- u
- r
- c
- e
-  
- c
- o
- d
- e
- ,
-  
- a
- n
- d
-  
- o
- n
- l
- y
-  
- s
- u
- p
- p
- o
- r
- t
- e
- d
-  
- l
- a
- n
- g
- u
- a
- g
- e
- s
-  
- s
- h
- o
- u
- l
- d
-  
- b
- e
-  
- p
- r
- o
- c
- e
- s
- s
- e
- d
- .

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `Path` |  |
| `path` | `Any` |  |
| `Path` | `Any` |  |
| `?` | `Path` |  |
| `repo_root` | `Any` |  |
| `Path` | `Any` |  |
| `?` | `Language` |  |
| `lang` | `Any` |  |
| `Language` | `Any` |  |

**Returns:** A FileDetail object containing parsed information about the file, or None if the file is empty.

**Calls:**
- `path.read_bytes()`
- `source.strip()`
- `<module>.Parser()`
- `parser.parse()`
- `str(path.relative_to(repo_root)).replace()`
- `<module>.str()`
- `path.relative_to()`
- `<module>.list()`
- `path.relative_to()`
- `".".join()`
- `<module>._extract_java_classes()`
- `<module>._extract_python_classes()`
- `<module>._extract_ts_classes()`
- `<module>.FileDetail()`

*Lines 444–477*

---

## Standalone Functions

### Method: `def _init_languages() -> None`

**Calls:**
- `<module>.TSLanguage()`
- `ts_java.language()`
- `<module>.TSLanguage()`
- `ts_python.language()`
- `<module>.TSLanguage()`
- `ts_typescript.language_typescript()`

*Lines 39–48*

---

### Method: `def _text(?, node, Node, ?, source, bytes) -> str`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `node` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |

**Calls:**
- `source[node.start_byte:node.end_byte].decode()`

*Lines 61–63*

---

### Method: `def _children_of_type(?, node, Node, ?, types, str) -> List[Node]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `node` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `str` |  |
| `types` | `Any` |  |
| `str` | `Any` |  |

*Lines 66–68*

---

### Method: `def _find_all(?, node, Node, ?, types, str) -> List[Node]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `node` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `str` |  |
| `types` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `stack.pop()`
- `results.append()`
- `stack.extend()`
- `<module>.reversed()`

*Lines 71–80*

---

### Method: `def _extract_java_methods(?, class_node, Node, ?, source, bytes) -> List[MethodDetail]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `class_node` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |

**Calls:**
- `<module>._find_all()`
- `method_node.child_by_field_name()`
- `<module>._text()`
- `method_node.child_by_field_name()`
- `<module>._text()`
- `method_node.child_by_field_name()`
- `<module>._children_of_type()`
- `param.child_by_field_name()`
- `param.child_by_field_name()`
- `params.append()`
- `<module>.ParameterInfo()`
- `<module>._text()`
- `<module>._text()`
- `<module>._children_of_type()`
- `<module>._text()`
- `<module>._find_all()`
- `inv.child_by_field_name()`
- `inv.child_by_field_name()`
- `calls.append()`
- `<module>.MethodCall()`
- `<module>._text()`
- `<module>._text()`
- `<module>._children_of_type()`
- `exceptions.extend()`
- `_text(throws, source).replace("throws", "").strip().split()`
- `_text(throws, source).replace("throws", "").strip()`
- `_text(throws, source).replace()`
- `<module>._text()`
- `method_node.child_by_field_name()`
- `<module>._text()`
- `methods.append()`
- `<module>.MethodDetail()`
- `_text(method_node, source).split("{")[0].strip()`
- `_text(method_node, source).split()`
- `<module>._text()`
- `e.strip()`
- `e.strip()`

*Lines 85–156*

---

### Method: `def _extract_java_classes(?, root, Node, ?, source, bytes, ?, filepath, str) -> List[ClassDetail]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `root` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |
| `?` | `str` |  |
| `filepath` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `<module>._find_all()`
- `class_node.child_by_field_name()`
- `<module>._text()`
- `kind_map.get()`
- `class_node.child_by_field_name()`
- `_text(super_node, source).replace("extends", "").strip()`
- `_text(super_node, source).replace()`
- `<module>._text()`
- `class_node.child_by_field_name()`
- `<module>._text()`
- `<module>._find_all()`
- `<module>._find_all()`
- `annotations.append()`
- `<module>._text()`
- `_text(imp, source).replace("import ", "").rstrip(";").strip()`
- `_text(imp, source).replace("import ", "").rstrip()`
- `_text(imp, source).replace()`
- `<module>._text()`
- `<module>._find_all()`
- `<module>._extract_java_methods()`
- `classes.append()`
- `<module>.ClassDetail()`

*Lines 159–213*

---

### Method: `def _extract_python_methods(?, parent, Node, ?, source, bytes) -> List[MethodDetail]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `parent` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |

**Calls:**
- `<module>._children_of_type()`
- `func_node.child_by_field_name()`
- `<module>._text()`
- `func_node.child_by_field_name()`
- `<module>._find_all()`
- `params.append()`
- `<module>.ParameterInfo()`
- `<module>._text()`
- `param.child_by_field_name()`
- `param.child_by_field_name()`
- `params.append()`
- `<module>.ParameterInfo()`
- `<module>._text()`
- `<module>._text()`
- `func_node.child_by_field_name()`
- `_text(ret_node, source).lstrip("->").strip()`
- `_text(ret_node, source).lstrip()`
- `<module>._text()`
- `<module>._find_all()`
- `call.child_by_field_name()`
- `<module>._text()`
- `fn_text.rsplit()`
- `calls.append()`
- `<module>.MethodCall()`
- `calls.append()`
- `<module>.MethodCall()`
- `<module>._text()`
- `<module>._children_of_type()`
- `name.startswith()`
- `<module>.any()`
- `func_node.child_by_field_name()`
- `<module>._text()`
- `methods.append()`
- `<module>.MethodDetail()`
- `', '.join()`

*Lines 218–278*

---

### Method: `def _extract_python_classes(?, root, Node, ?, source, bytes, ?, filepath, str) -> tuple[List[ClassDetail], List[MethodDetail]]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `root` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |
| `?` | `str` |  |
| `filepath` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `<module>._find_all()`
- `imports.append()`
- `<module>._text()`
- `<module>._find_all()`
- `class_node.child_by_field_name()`
- `<module>._text()`
- `class_node.child_by_field_name()`
- `_text(bases, source).strip()`
- `<module>._text()`
- `<module>._text()`
- `<module>._children_of_type()`
- `class_node.child_by_field_name()`
- `<module>._extract_python_methods()`
- `classes.append()`
- `<module>.ClassDetail()`
- `<module>._extract_python_methods()`

*Lines 281–320*

---

### Method: `def _extract_ts_methods(?, parent, Node, ?, source, bytes) -> List[MethodDetail]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `parent` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |

**Calls:**
- `<module>._find_all()`
- `func_node.child_by_field_name()`
- `<module>._text()`
- `func_node.child_by_field_name()`
- `<module>._find_all()`
- `param.child_by_field_name()`
- `param.child_by_field_name()`
- `param.child_by_field_name()`
- `params.append()`
- `<module>.ParameterInfo()`
- `<module>._text()`
- `_text(p_type, source).lstrip(":").strip()`
- `_text(p_type, source).lstrip()`
- `<module>._text()`
- `func_node.child_by_field_name()`
- `_text(ret_node, source).lstrip(":").strip()`
- `_text(ret_node, source).lstrip()`
- `<module>._text()`
- `func_node.child_by_field_name()`
- `<module>._text()`
- `methods.append()`
- `<module>.MethodDetail()`
- `', '.join()`

*Lines 325–362*

---

### Method: `def _extract_ts_classes(?, root, Node, ?, source, bytes, ?, filepath, str) -> tuple[List[ClassDetail], List[MethodDetail]]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Node` |  |
| `root` | `Any` |  |
| `Node` | `Any` |  |
| `?` | `bytes` |  |
| `source` | `Any` |  |
| `bytes` | `Any` |  |
| `?` | `str` |  |
| `filepath` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `<module>._text()`
- `<module>._find_all()`
- `<module>._find_all()`
- `class_node.child_by_field_name()`
- `<module>._text()`
- `class_node.child_by_field_name()`
- `<module>._extract_ts_methods()`
- `classes.append()`
- `<module>.ClassDetail()`
- `<module>._extract_ts_methods()`

*Lines 365–389*

---
