# Module: `generator`

*Repository: src*

**Files in this module:** 2

---

> **Source file:** `generator/__init__.py` (python)

> **Source file:** `generator/markdown_generator.py` (python)

## Class: `MarkdownGenerator`

**File:** `generator/markdown_generator.py`
**Kind:** class
**Design Patterns:** Strategy

**Purpose:** The `MarkdownGenerator` class is responsible for generating Markdown documentation from a list of file details, grouping them by module and writing the documentation to files in an output directory.

### Method: `def __init__(self, ?, output_dir, str, Path) -> None`

**Summary:** Initializes the `MarkdownGenerator` with an output directory and creates it if it doesn't exist.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str | Path` |  |
| `output_dir` | `Any` |  |
| `str` | `Any` |  |
| `Path` | `Any` |  |

**Calls:**
- `<module>.Path()`
- `self._output_dir.mkdir()`

*Lines 128–130*

---

### Method: `def generate(self, ?, files, List, FileDetail, repo_name, str) -> List[Path]`

**Summary:** Groups files by module, generates Markdown documentation for each module, and writes the documentation to files in the output directory.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `List[FileDetail]` |  |
| `files` | `Any` |  |
| `List` | `Any` |  |
| `FileDetail` | `Any` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Returns:** A list of paths to the generated Markdown files.

**Calls:**
- `<module>.defaultdict()`
- `by_module[fd.module_name].append()`
- `<module>.sorted()`
- `by_module.items()`
- `module_name.replace(".", "_").replace("<", "").replace()`
- `module_name.replace(".", "_").replace()`
- `module_name.replace()`
- `<module>.len()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `<module>._render_class()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `<module>._render_method()`
- `md_path.write_text()`
- `"\n".join()`
- `generated.append()`
- `logger.info()`
- `logger.info()`
- `<module>.len()`

*Lines 132–177*

---

## Standalone Functions

### Method: `def _to_string(?, item, Any) -> str`

**Summary:** Converts any metadata item to a string representation.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Any` |  |
| `item` | `Any` |  |
| `Any` | `Any` |  |

**Returns:** A string representation of the input item.

**Calls:**
- `<module>.isinstance()`
- `<module>.str()`
- `<module>.str()`
- `<module>.next()`
- `<module>.iter()`
- `item.values()`
- `<module>.str()`

*Lines 23–32*

---

### Method: `def _render_method(?, m, MethodDetail) -> str`

**Summary:** Renders a single method as Markdown.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `MethodDetail` |  |
| `m` | `Any` |  |
| `MethodDetail` | `Any` |  |

**Returns:** Markdown formatted string representing the method.

**Calls:**
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `<module>._to_string()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `", ".join()`
- `<module>._to_string()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `", ".join()`
- `<module>._to_string()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `"\n".join()`

*Lines 35–90*

---

### Method: `def _render_class(?, cls, ClassDetail) -> str`

**Summary:** Renders a single class as Markdown.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `ClassDetail` |  |
| `cls` | `Any` |  |
| `ClassDetail` | `Any` |  |

**Returns:** Markdown formatted string representing the class.

**Calls:**
- `lines.append()`
- `lines.append()`
- `', '.join()`
- `<module>._to_string()`
- `lines.append()`
- `', '.join()`
- `<module>._to_string()`
- `lines.append()`
- `', '.join()`
- `<module>._to_string()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `lines.append()`
- `<module>._render_method()`
- `"\n".join()`

*Lines 93–120*

---
