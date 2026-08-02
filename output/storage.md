# Module: `storage`

*Repository: src*

**Files in this module:** 3

---

> **Source file:** `storage/__init__.py` (python)

> **Source file:** `storage/neo4j_store.py` (python)

## Class: `Neo4jStore`

**File:** `storage/neo4j_store.py`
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

*Lines 25–29*

---

### Method: `def close(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._driver.close()`

*Lines 33–34*

---

### Method: `def __enter__(self) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

*Lines 36–37*

---

### Method: `def __exit__(self, exc_type, exc_val, exc_tb) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `exc_type` | `Any` |  |
| `exc_val` | `Any` |  |
| `exc_tb` | `Any` |  |

**Calls:**
- `self.close()`

*Lines 39–40*

---

### Method: `def init_constraints(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._driver.session()`
- `session.run()`
- `logger.warning()`
- `logger.info()`

*Lines 44–58*

---

### Method: `def clear_all(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._driver.session()`
- `session.run()`
- `logger.info()`

*Lines 60–64*

---

### Method: `def insert_files(self, ?, files, List, FileDetail) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `List[FileDetail]` |  |
| `files` | `Any` |  |
| `List` | `Any` |  |
| `FileDetail` | `Any` |  |

**Calls:**
- `self._driver.session()`
- `session.run()`
- `<module>.list()`
- `all_classes.append()`
- `<module>.ClassDetail()`
- `session.run()`
- `session.run()`
- `session.run()`
- `session.run()`
- `session.run()`
- `{
                                "SELECT": "READS_FROM",
                                "INSERT": "WRITES_TO",
                                "UPDATE": "WRITES_TO",
                                "DELETE": "DELETES_FROM",
                            }.get()`
- `db_int.operation.upper()`
- `session.run()`
- `logger.info()`
- `<module>.len()`

*Lines 68–216*

---

> **Source file:** `storage/postgres_store.py` (python)

## Class: `PostgresStore`

**File:** `storage/postgres_store.py`
**Kind:** class

### Method: `def __init__(self, ?, config, PostgresConfig) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `PostgresConfig` |  |
| `config` | `Any` |  |
| `PostgresConfig` | `Any` |  |

*Lines 75–77*

---

### Method: `def connect(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `psycopg2.connect()`
- `logger.info()`

*Lines 81–86*

---

### Method: `def close(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._conn.close()`

*Lines 88–91*

---

### Method: `def __enter__(self) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self.connect()`

*Lines 93–95*

---

### Method: `def __exit__(self, exc_type, exc_val, exc_tb) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `exc_type` | `Any` |  |
| `exc_val` | `Any` |  |
| `exc_tb` | `Any` |  |

**Calls:**
- `self._conn.rollback()`
- `self.close()`

*Lines 97–100*

---

### Method: `def init_schema(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._conn.cursor()`
- `cur.execute()`
- `self._conn.commit()`
- `logger.info()`

*Lines 104–109*

---

### Method: `def drop_all(self) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |

**Calls:**
- `self._conn.cursor()`
- `cur.execute()`
- `cur.execute()`
- `cur.execute()`
- `self._conn.commit()`
- `logger.info()`

*Lines 111–118*

---

### Method: `def insert_files(self, ?, files, List, FileDetail) -> None`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `self` | `Any` |  |
| `?` | `List[FileDetail]` |  |
| `files` | `Any` |  |
| `List` | `Any` |  |
| `FileDetail` | `Any` |  |

**Calls:**
- `self._conn.cursor()`
- `cur.execute()`
- `cur.fetchone()`
- `<module>.list()`
- `<module>.ClassDetail()`
- `all_classes.append()`
- `cur.execute()`
- `json.dumps()`
- `json.dumps()`
- `json.dumps()`
- `json.dumps()`
- `cur.fetchone()`
- `method_rows.append()`
- `json.dumps()`
- `json.dumps()`
- `p.model_dump()`
- `json.dumps()`
- `json.dumps()`
- `c.model_dump()`
- `json.dumps()`
- `d.model_dump()`
- `json.dumps()`
- `<module>.execute_values()`
- `self._conn.commit()`
- `logger.info()`
- `<module>.len()`

*Lines 122–217*

---
