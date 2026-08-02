# Module: `api`

*Repository: RAG-v1*

**Files in this module:** 1

---

> **Source file:** `api/main.py` (python)

## Standalone Functions

### Method: `def process_and_ask(file_obj, question) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `file_obj` | `Any` |  |
| `question` | `Any` |  |

**Calls:**
- `time.time()`
- `<module>.load_file()`
- `<module>.chunk_documents()`
- `<module>.get_embedding_model()`
- `<module>.setup_vectorstore()`
- `time.time()`
- `time.time()`
- `<module>.get_retriever()`
- `retriever.invoke()`
- `<module>.print()`
- `time.time()`
- `time.time()`
- `<module>.get_llm()`
- `<module>.get_generation_chain()`
- `<module>.format_docs()`
- `generation_chain.invoke()`
- `time.time()`
- `<module>.enumerate()`
- `doc.metadata.get()`
- `doc.page_content[:200].replace()`
- `vectorstore.get()`
- `data.get()`
- `data.get()`
- `pd.DataFrame()`
- `<module>.str()`
- `<module>.list()`
- `pd.DataFrame()`
- `<module>.round()`
- `<module>.round()`
- `<module>.round()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `<module>.process_file_for_lora()`
- `<module>.str()`
- `<module>.print()`
- `traceback.print_exc()`
- `<module>.print()`
- `<module>.type()`
- `<module>.str()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `<module>.str()`
- `pd.DataFrame()`
- `pd.DataFrame()`

*Lines 25–150*

---

### Method: `def clear_all_data() -> Any`

**Calls:**
- `<module>.clear_vectorstore()`
- `<module>.clear_lora_data()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `pd.DataFrame()`

*Lines 152–158*

---

### Method: `def check_ollama_service() -> Any`

**Calls:**
- `<module>.print()`
- `socket.socket()`
- `sock.connect_ex()`
- `sock.close()`
- `<module>.print()`
- `<module>.print()`
- `subprocess.Popen()`
- `<module>.print()`
- `<module>.range()`
- `socket.socket()`
- `sock.connect_ex()`
- `sock.close()`
- `<module>.print()`
- `time.sleep()`
- `<module>.print()`
- `<module>.print()`
- `<module>.print()`

*Lines 244–283*

---

### Method: `def check_dependencies() -> Any`

**Calls:**
- `<module>.print()`
- `<module>.print()`
- `<module>.print()`

*Lines 285–296*

---
