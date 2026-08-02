# Module: `ingestion`

*Repository: RAG-v1*

**Files in this module:** 3

---

> **Source file:** `ingestion/chunker.py` (python)

## Standalone Functions

### Method: `def chunk_documents(docs, chunk_size, chunk_size, chunk_overlap, chunk_overlap) -> Any`

**Summary:** Splits a collection of documents into smaller, manageable chunks based on specified chunk size and overlap.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `docs` | `Any` |  |
| `chunk_size` | `Any` |  |
| `chunk_size` | `Any` |  |
| `chunk_overlap` | `Any` |  |
| `chunk_overlap` | `Any` |  |

**Returns:** A list of document chunks.

**Calls:**
- `CharacterTextSplitter.from_tiktoken_encoder()`
- `text_splitter.split_documents()`

*Lines 3–11*

---

> **Source file:** `ingestion/embeddings.py` (python)

## Standalone Functions

### Method: `def get_embedding_model(model_name, model_name) -> Any`

**Summary:** Retrieves the specified embedding model using the OllamaEmbeddings class.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `model_name` | `Any` |  |
| `model_name` | `Any` |  |

**Returns:** The embedding model object.

**Calls:**
- `<module>.OllamaEmbeddings()`

*Lines 3–7*

---

> **Source file:** `ingestion/loader.py` (python)

## Standalone Functions

### Method: `def load_file(file_path) -> Any`

**Summary:** Loads a document from the given file path based on its extension. Supports .pdf and .docx files.

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `file_path` | `Any` |  |

**Returns:** The loaded document content, which could be of any type depending on the loader used.

**Calls:**
- `file_path.lower().endswith()`
- `file_path.lower()`
- `<module>.PyPDFLoader()`
- `file_path.lower().endswith()`
- `file_path.lower()`
- `<module>.Docx2txtLoader()`
- `<module>.ValueError()`
- `loader.load()`

*Lines 3–15*

---
