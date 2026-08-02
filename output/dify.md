# Module: `dify`

*Repository: src*

**Files in this module:** 2

---

> **Source file:** `dify/__init__.py` (python)

> **Source file:** `dify/knowledge_uploader.py` (python)

## Class: `DifyKnowledgeUploader`

**File:** `dify/knowledge_uploader.py`
**Kind:** class

### Method: `def __init__(self, ?, config, DifyConfig) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `DifyConfig` |  |
| `config` | `Any` |  |
| `DifyConfig` | `Any` |  |

**Calls:**
- `config.api_base.rstrip()`
- `httpx.Client()`

*Lines 30–39*

---

### Method: `def create_dataset(self, ?, name, str, description, str) -> str`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `name` | `Any` |  |
| `str` | `Any` |  |
| `description` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `logger.info()`
- `self._client.post()`
- `resp.raise_for_status()`
- `resp.json()`
- `logger.info()`

*Lines 43–65*

---

### Method: `def upload_document(self, ?, file_path, Path, chunk_separator, str, chunk_max_tokens, int) -> Optional[str]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `Path` |  |
| `file_path` | `Any` |  |
| `Path` | `Any` |  |
| `chunk_separator` | `Any` |  |
| `str` | `Any` |  |
| `chunk_max_tokens` | `Any` |  |
| `int` | `Any` |  |

**Calls:**
- `<module>.ValueError()`
- `<module>.open()`
- `self._client.post()`
- `str(process_rule).replace()`
- `<module>.str()`
- `resp.json()`
- `doc_data.get("document", {}).get()`
- `doc_data.get()`
- `logger.info()`
- `logger.error()`

*Lines 67–112*

---

### Method: `def upload_all(self, ?, markdown_dir, Path) -> List[str]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `Path` |  |
| `markdown_dir` | `Any` |  |
| `Path` | `Any` |  |

**Calls:**
- `<module>.sorted()`
- `markdown_dir.glob()`
- `logger.warning()`
- `logger.info()`
- `<module>.len()`
- `self.upload_document()`
- `doc_ids.append()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 114–132*

---

### Method: `def close(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._client.close()`

*Lines 136–137*

---

### Method: `def __enter__(self) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

*Lines 139–140*

---

### Method: `def __exit__(self, args) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `args` | `Any` |  |

**Calls:**
- `self.close()`

*Lines 142–143*

---
