# Module: `orchestrator`

*Repository: src*

**Files in this module:** 4

---

> **Source file:** `orchestrator/__init__.py` (python)

> **Source file:** `orchestrator/context_assembler.py` (python)

## Standalone Functions

### Method: `def _json_field(?, value, Any) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `Any` |  |
| `value` | `Any` |  |
| `Any` | `Any` |  |

**Calls:**
- `<module>.isinstance()`
- `json.loads()`

*Lines 25–32*

---

### Method: `def assemble_brd_context(?, kb_chunks, List, KBChunk, ?, pg_ctx, PgContext, ?, graph_ctx, GraphContext, ?, repo_name, str) -> str`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `List[KBChunk]` |  |
| `kb_chunks` | `Any` |  |
| `List` | `Any` |  |
| `KBChunk` | `Any` |  |
| `?` | `PgContext` |  |
| `pg_ctx` | `Any` |  |
| `PgContext` | `Any` |  |
| `?` | `GraphContext` |  |
| `graph_ctx` | `Any` |  |
| `GraphContext` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `sections.append()`
- `stats.get()`
- `stats.get()`
- `stats.get()`
- `stats.get()`
- `sections.append()`
- `<module>.enumerate()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `cls.get()`
- `<module>._json_field()`
- `cls.get()`
- `', '.join()`
- `sections.append()`
- `cls.get()`
- `cls.get()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `<module>._json_field()`
- `sections.append()`
- `m.get()`
- `sections.append()`
- `sections.append()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `<module>._json_field()`
- `sections.append()`
- `m.get()`
- `', '.join()`
- `sections.append()`
- `sections.append()`
- `df.get()`
- `df.get()`
- `df.get()`
- `df.get()`
- `tables.setdefault(tbl, []).append()`
- `tables.setdefault()`
- `<module>.sorted()`
- `tables.items()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `"\n".join()`
- `logger.info()`
- `<module>.len()`

*Lines 37–132*

---

### Method: `def assemble_hld_context(?, kb_chunks, List, KBChunk, ?, pg_ctx, PgContext, ?, graph_ctx, GraphContext, ?, repo_name, str) -> str`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `List[KBChunk]` |  |
| `kb_chunks` | `Any` |  |
| `List` | `Any` |  |
| `KBChunk` | `Any` |  |
| `?` | `PgContext` |  |
| `pg_ctx` | `Any` |  |
| `PgContext` | `Any` |  |
| `?` | `GraphContext` |  |
| `graph_ctx` | `Any` |  |
| `GraphContext` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `sections.append()`
- `stats.get()`
- `stats.get()`
- `stats.get()`
- `stats.get()`
- `sections.append()`
- `<module>.enumerate()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `mod.get()`
- `sections.append()`
- `mod.get()`
- `mod.get()`
- `mod.get()`
- `', '.join()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `<module>._json_field()`
- `cls.get()`
- `", ".join()`
- `cls.get()`
- `sections.append()`
- `cls.get()`
- `cls.get()`
- `sections.append()`
- `sections.append()`
- `rel.get()`
- `sections.append()`
- `rel.get()`
- `rel.get()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `mc.get()`
- `mc.get()`
- `mc.get()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `cg.get()`
- `cg.get()`
- `cg.get()`
- `sections.append()`
- `sections.append()`
- `df.get()`
- `df.get()`
- `df.get()`
- `tables.setdefault(tbl, set()).add()`
- `tables.setdefault()`
- `<module>.set()`
- `<module>.sorted()`
- `tables.items()`
- `sections.append()`
- `', '.join()`
- `<module>.sorted()`
- `sections.append()`
- `"\n".join()`
- `logger.info()`
- `<module>.len()`

*Lines 137–258*

---

### Method: `def assemble_lld_context(?, kb_chunks, List, KBChunk, ?, pg_ctx, PgContext, ?, graph_ctx, GraphContext, ?, repo_name, str) -> str`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `?` | `List[KBChunk]` |  |
| `kb_chunks` | `Any` |  |
| `List` | `Any` |  |
| `KBChunk` | `Any` |  |
| `?` | `PgContext` |  |
| `pg_ctx` | `Any` |  |
| `PgContext` | `Any` |  |
| `?` | `GraphContext` |  |
| `graph_ctx` | `Any` |  |
| `GraphContext` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `sections.append()`
- `stats.get()`
- `stats.get()`
- `stats.get()`
- `stats.get()`
- `sections.append()`
- `<module>.enumerate()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `m.get()`
- `m.get()`
- `methods_by_class.setdefault(key, []).append()`
- `methods_by_class.setdefault()`
- `sections.append()`
- `cls.get()`
- `sections.append()`
- `sections.append()`
- `cls.get()`
- `sections.append()`
- `cls.get()`
- `sections.append()`
- `cls.get()`
- `cls.get()`
- `sections.append()`
- `cls.get()`
- `sections.append()`
- `<module>._json_field()`
- `cls.get()`
- `sections.append()`
- `', '.join()`
- `<module>._json_field()`
- `cls.get()`
- `sections.append()`
- `', '.join()`
- `<module>._json_field()`
- `cls.get()`
- `sections.append()`
- `', '.join()`
- `sections.append()`
- `methods_by_class.get()`
- `sections.append()`
- `m.get()`
- `sections.append()`
- `m.get()`
- `sections.append()`
- `m.get()`
- `sections.append()`
- `m.get()`
- `m.get()`
- `sections.append()`
- `m.get()`
- `sections.append()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `p.get()`
- `sections.append()`
- `p.get()`
- `p.get()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `sections.append()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `', '.join()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `sections.append()`
- `c.get()`
- `c.get()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `sections.append()`
- `d.get()`
- `d.get()`
- `<module>._json_field()`
- `m.get()`
- `sections.append()`
- `', '.join()`
- `m.get()`
- `sections.append()`
- `m.get()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `cg.get()`
- `cg.get()`
- `cg.get()`
- `cg.get()`
- `sections.append()`
- `sections.append()`
- `rel.get()`
- `sections.append()`
- `rel.get()`
- `rel.get()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `sections.append()`
- `df.get()`
- `df.get()`
- `df.get()`
- `df.get()`
- `sections.append()`
- `"\n".join()`
- `logger.info()`
- `<module>.len()`

*Lines 263–424*

---

> **Source file:** `orchestrator/doc_generator.py` (python)

## Class: `DocType`

**File:** `orchestrator/doc_generator.py`
**Kind:** class
**Extends:** `str, Enum`

## Class: `DocGenerator`

**File:** `orchestrator/doc_generator.py`
**Kind:** class
**Design Patterns:** Strategy

**Purpose:** The `DocGenerator` class is responsible for generating documents of various types based on user input and writing them to a specified output directory. It interacts with an external language model via an API to generate the content.

### Method: `def __init__(self, ?, config, LLMConfig) -> None`

**Summary:** Initializes the `DocGenerator` instance with configuration settings for the base URL and model, and sets up an HTTP client for making requests.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `LLMConfig` |  |
| `config` | `Any` |  |
| `LLMConfig` | `Any` |  |

**Calls:**
- `config.base_url.rstrip()`
- `httpx.Client()`

**External Services:** httpx.Client

*Lines 196–199*

---

### Method: `def generate(self, ?, doc_type, DocType, ?, context, str, ?, repo_name, str, ?, output_dir, Path) -> Path`

**Summary:** Generates a document of the specified type based on user context and writes it to the output directory. It uses an external language model API to fetch the generated content.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `DocType` |  |
| `doc_type` | `Any` |  |
| `DocType` | `Any` |  |
| `?` | `str` |  |
| `context` | `Any` |  |
| `str` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |
| `?` | `Path` |  |
| `output_dir` | `Any` |  |
| `Path` | `Any` |  |

**Returns:** The path to the generated file.

**Calls:**
- `output_dir.mkdir()`
- `_USER_PROMPT_TEMPLATE.format()`
- `doc_type.value.upper()`
- `logger.info()`
- `<module>.len()`
- `self._client.post()`
- `resp.raise_for_status()`
- `resp.json()`
- `data.get("message", {}).get("content", "").strip()`
- `data.get("message", {}).get()`
- `data.get()`
- `output_path.write_text()`
- `logger.info()`
- `doc_type.value.upper()`
- `<module>.len()`
- `logger.error()`
- `doc_type.value.upper()`
- `output_path.write_text()`

**External Services:** httpx.Client

*Lines 201–260*

---

> **Source file:** `orchestrator/orchestrator.py` (python)

## Class: `DocOrchestrator`

**File:** `orchestrator/orchestrator.py`
**Kind:** class

### Method: `def __init__(self, ?, config, AppConfig, skip_kb, bool, output_dir, Optional, Path) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `AppConfig` |  |
| `config` | `Any` |  |
| `AppConfig` | `Any` |  |
| `skip_kb` | `Any` |  |
| `bool` | `Any` |  |
| `output_dir` | `Any` |  |
| `Optional` | `Any` |  |
| `Path` | `Any` |  |

**Calls:**
- `<module>.DocGenerator()`

*Lines 42–52*

---

### Method: `def generate_brd(self, ?, repo_name, str) -> Path`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `logger.info()`
- `self._retrieve_kb()`
- `self._retrieve_pg()`
- `self._retrieve_graph()`
- `<module>.assemble_brd_context()`
- `self._generator.generate()`

*Lines 56–73*

---

### Method: `def generate_hld(self, ?, repo_name, str) -> Path`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `logger.info()`
- `self._retrieve_kb()`
- `self._retrieve_pg()`
- `self._retrieve_graph()`
- `<module>.assemble_hld_context()`
- `self._generator.generate()`

*Lines 75–92*

---

### Method: `def generate_lld(self, ?, repo_name, str) -> Path`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `logger.info()`
- `self._retrieve_kb()`
- `self._retrieve_pg()`
- `self._retrieve_graph()`
- `<module>.assemble_lld_context()`
- `self._generator.generate()`

*Lines 94–111*

---

### Method: `def generate_all(self, ?, repo_name, str) -> List[Path]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `logger.info()`
- `self.generate_brd()`
- `self.generate_hld()`
- `self.generate_lld()`

*Lines 113–120*

---

### Method: `def _retrieve_kb(self, ?, doc_type, str, ?, repo_name, str) -> List[KBChunk]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `doc_type` | `Any` |  |
| `str` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `logger.info()`
- `<module>.KBRetriever()`
- `retriever.retrieve_for_brd()`
- `retriever.retrieve_for_hld()`
- `retriever.retrieve_for_lld()`
- `logger.warning()`

*Lines 124–140*

---

### Method: `def _retrieve_pg(self, ?, doc_type, str) -> PgContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `doc_type` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `<module>.PgRetriever()`
- `retriever.retrieve_for_brd()`
- `retriever.retrieve_for_hld()`
- `retriever.retrieve_for_lld()`
- `logger.warning()`
- `<module>.PgContext()`

*Lines 142–154*

---

### Method: `def _retrieve_graph(self, ?, doc_type, str) -> GraphContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `doc_type` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `<module>.GraphRetriever()`
- `retriever.retrieve_for_brd()`
- `retriever.retrieve_for_hld()`
- `retriever.retrieve_for_lld()`
- `logger.warning()`
- `<module>.GraphContext()`

*Lines 156–168*

---
