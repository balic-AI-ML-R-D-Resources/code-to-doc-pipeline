# Module: `<root>`

*Repository: src*

**Files in this module:** 3

---

> **Source file:** `__init__.py` (python)

> **Source file:** `cli.py` (python)

## Standalone Functions

### Method: `def _setup_logging(verbose, bool) -> None`

**Summary:** Sets up the logging configuration based on the verbosity level.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `verbose` | `Any` |  |
| `bool` | `Any` |  |

**Calls:**
- `logging.basicConfig()`
- `<module>.RichHandler()`

*Lines 35–41*

---

> **Source file:** `config.py` (python)

## Class: `LLMConfig`

**File:** `config.py`
**Kind:** class

## Class: `PostgresConfig`

**File:** `config.py`
**Kind:** class

## Class: `Neo4jConfig`

**File:** `config.py`
**Kind:** class

## Class: `DifyConfig`

**File:** `config.py`
**Kind:** class

## Class: `AppConfig`

**File:** `config.py`
**Kind:** class

## Standalone Functions

### Method: `def load_config() -> AppConfig`

**Summary:** Loads and returns the application configuration.

**Returns:** An instance of AppConfig containing the application configuration settings.

**Calls:**
- `<module>.AppConfig()`

*Lines 60–62*

---
