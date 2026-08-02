# Module: `retrieval`

*Repository: src*

**Files in this module:** 4

---

> **Source file:** `retrieval/__init__.py` (python)

> **Source file:** `retrieval/graph_retriever.py` (python)

## Class: `GraphContext`

**File:** `retrieval/graph_retriever.py`
**Kind:** class

## Class: `GraphRetriever`

**File:** `retrieval/graph_retriever.py`
**Kind:** class

### Method: `def __init__(self, ?, config, Neo4jConfig) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `Neo4jConfig` |  |
| `config` | `Any` |  |
| `Neo4jConfig` | `Any` |  |

**Calls:**
- `GraphDatabase.driver()`
- `logger.info()`

*Lines 35–39*

---

### Method: `def close(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._driver.close()`

*Lines 43–44*

---

### Method: `def __enter__(self) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

*Lines 46–47*

---

### Method: `def __exit__(self, args) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `args` | `Any` |  |

**Calls:**
- `self.close()`

*Lines 49–50*

---

### Method: `def retrieve_for_brd(self) -> GraphContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>.GraphContext()`
- `self._query()`
- `self._query()`
- `self._query_one()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 54–97*

---

### Method: `def retrieve_for_hld(self) -> GraphContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>.GraphContext()`
- `self._query()`
- `self._query()`
- `self._query()`
- `self._query()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 101–154*

---

### Method: `def retrieve_for_lld(self) -> GraphContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>.GraphContext()`
- `self._query()`
- `self._query()`
- `self._query()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 158–201*

---

### Method: `def _query(self, ?, cypher, str) -> List[Dict[str, Any]]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `cypher` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._driver.session()`
- `session.run()`
- `<module>.dict()`

*Lines 205–209*

---

### Method: `def _query_one(self, ?, cypher, str) -> Dict[str, Any] | None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `cypher` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._driver.session()`
- `session.run()`
- `result.single()`
- `<module>.dict()`

*Lines 211–216*

---

> **Source file:** `retrieval/kb_retriever.py` (python)

## Class: `KBChunk`

**File:** `retrieval/kb_retriever.py`
**Kind:** class

## Class: `KBRetriever`

**File:** `retrieval/kb_retriever.py`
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

*Lines 37–44*

---

### Method: `def retrieve(self, ?, query, str, top_k, int, score_threshold, float) -> List[KBChunk]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `query` | `Any` |  |
| `str` | `Any` |  |
| `top_k` | `Any` |  |
| `int` | `Any` |  |
| `score_threshold` | `Any` |  |
| `float` | `Any` |  |

**Calls:**
- `logger.warning()`
- `self._client.post()`
- `resp.raise_for_status()`
- `resp.json()`
- `logger.warning()`
- `logger.warning()`
- `logger.warning()`
- `data.get()`
- `rec.get()`
- `chunks.append()`
- `<module>.KBChunk()`
- `segment.get()`
- `rec.get()`
- `rec.get("document", {}).get()`
- `rec.get()`
- `segment.get()`
- `logger.info()`
- `<module>.len()`

*Lines 48–105*

---

### Method: `def retrieve_for_brd(self, ?, repo_name, str) -> List[KBChunk]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._multi_query()`

*Lines 107–115*

---

### Method: `def retrieve_for_hld(self, ?, repo_name, str) -> List[KBChunk]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._multi_query()`

*Lines 117–125*

---

### Method: `def retrieve_for_lld(self, ?, repo_name, str) -> List[KBChunk]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `repo_name` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._multi_query()`

*Lines 127–135*

---

### Method: `def _multi_query(self, ?, queries, List, str, top_k, int) -> List[KBChunk]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `List[str]` |  |
| `queries` | `Any` |  |
| `List` | `Any` |  |
| `str` | `Any` |  |
| `top_k` | `Any` |  |
| `int` | `Any` |  |

**Calls:**
- `<module>.set()`
- `self.retrieve()`
- `seen_ids.add()`
- `all_chunks.append()`
- `all_chunks.sort()`

*Lines 139–152*

---

### Method: `def close(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._client.close()`

*Lines 156–157*

---

### Method: `def __enter__(self) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

*Lines 159–160*

---

### Method: `def __exit__(self, args) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `args` | `Any` |  |

**Calls:**
- `self.close()`

*Lines 162–163*

---

> **Source file:** `retrieval/pg_retriever.py` (python)

## Class: `PgContext`

**File:** `retrieval/pg_retriever.py`
**Kind:** class

## Class: `PgRetriever`

**File:** `retrieval/pg_retriever.py`
**Kind:** class

### Method: `def __init__(self, ?, config, PostgresConfig) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `PostgresConfig` |  |
| `config` | `Any` |  |
| `PostgresConfig` | `Any` |  |

*Lines 35–37*

---

### Method: `def connect(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `psycopg2.connect()`
- `logger.info()`

*Lines 41–44*

---

### Method: `def close(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._conn.close()`

*Lines 46–49*

---

### Method: `def __enter__(self) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self.connect()`

*Lines 51–53*

---

### Method: `def __exit__(self, args) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `args` | `Any` |  |

**Calls:**
- `self.close()`

*Lines 55–56*

---

### Method: `def retrieve_for_brd(self) -> PgContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>.PgContext()`
- `self._query()`
- `self._query()`
- `self._query_one()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 60–107*

---

### Method: `def retrieve_for_hld(self) -> PgContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>.PgContext()`
- `self._query()`
- `self._query()`
- `self._query_one()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 111–155*

---

### Method: `def retrieve_for_lld(self) -> PgContext`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `<module>.PgContext()`
- `self._query()`
- `self._query()`
- `self._query_one()`
- `logger.info()`
- `<module>.len()`
- `<module>.len()`

*Lines 159–203*

---

### Method: `def _query(self, ?, sql, str) -> List[Dict[str, Any]]`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `sql` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._conn.cursor()`
- `cur.execute()`
- `cur.fetchall()`
- `<module>.dict()`

*Lines 207–212*

---

### Method: `def _query_one(self, ?, sql, str) -> Dict[str, Any] | None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `str` |  |
| `sql` | `Any` |  |
| `str` | `Any` |  |

**Calls:**
- `self._conn.cursor()`
- `cur.execute()`
- `cur.fetchone()`
- `<module>.dict()`

*Lines 214–219*

---
