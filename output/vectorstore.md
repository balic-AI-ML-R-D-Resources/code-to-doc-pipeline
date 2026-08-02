# Module: `vectorstore`

*Repository: RAG-v1*

**Files in this module:** 1

---

> **Source file:** `vectorstore/chroma_client.py` (python)

## Standalone Functions

### Method: `def setup_vectorstore(docs_splits, embedding_model, collection_name, collection_name, persist_directory, persist_directory) -> Any`

**Summary:** Sets up the Chroma vector store with persistence by adding new documents to it, avoiding duplicates based on 'source' metadata.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `docs_splits` | `Any` |  |
| `embedding_model` | `Any` |  |
| `collection_name` | `Any` |  |
| `collection_name` | `Any` |  |
| `persist_directory` | `Any` |  |
| `persist_directory` | `Any` |  |

**Returns:** The initialized and updated Chroma vector store object.

**Calls:**
- `<module>.Chroma()`
- `vectorstore.get()`
- `<module>.set()`
- `existing_sources.add()`
- `doc.metadata.get()`
- `new_docs.append()`
- `<module>.print()`
- `<module>.len()`
- `vectorstore.add_documents()`
- `<module>.print()`

**Database Interactions:**
| Table | Operation |
|-------|-----------|
| `UNKNOWN` | SELECT |
| `UNKNOWN` | INSERT |

*Lines 3–38*

---

### Method: `def clear_vectorstore(collection_name, collection_name, persist_directory, persist_directory) -> Any`

**Summary:** Clears the entire Chroma vector store.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `collection_name` | `Any` |  |
| `collection_name` | `Any` |  |
| `persist_directory` | `Any` |  |
| `persist_directory` | `Any` |  |

**Returns:** A tuple indicating success or failure and a message describing the result.

**Calls:**
- `chromadb.PersistentClient()`
- `client.delete_collection()`
- `<module>.print()`
- `<module>.print()`
- `<module>.str()`

**Database Interactions:**
| Table | Operation |
|-------|-----------|
| `UNKNOWN` | DELETE |

*Lines 42–53*

---
