# Module: `lora`

*Repository: RAG-v1*

**Files in this module:** 2

---

> **Source file:** `lora/lora_manager.py` (python)

## Standalone Functions

### Method: `def get_file_hash(file_path) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `file_path` | `Any` |  |

**Calls:**
- `hashlib.md5()`
- `<module>.open()`
- `<module>.iter()`
- `f.read()`
- `hash_md5.update()`
- `hash_md5.hexdigest()`

*Lines 20–26*

---

### Method: `def is_file_processed(file_hash) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `file_hash` | `Any` |  |

**Calls:**
- `os.path.exists()`
- `<module>.open()`
- `json.load()`

*Lines 28–37*

---

### Method: `def mark_file_processed(file_hash, file_name) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `file_hash` | `Any` |  |
| `file_name` | `Any` |  |

**Calls:**
- `os.path.exists()`
- `<module>.open()`
- `json.load()`
- `time.time()`
- `<module>.open()`
- `json.dump()`

*Lines 39–52*

---

### Method: `def generate_training_data(text_content) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `text_content` | `Any` |  |

**Calls:**
- `<module>.get_llm()`
- `<module>.PromptTemplate()`
- `<module>.JsonOutputParser()`
- `chain.invoke()`
- `<module>.print()`
- `<module>.print()`

*Lines 54–88*

---

### Method: `def append_to_dataset(new_data) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `new_data` | `Any` |  |

**Calls:**
- `os.path.exists()`
- `<module>.open()`
- `json.load()`
- `new_data.get()`
- `item.get()`
- `item.get()`
- `item.get()`
- `formatted_data.append()`
- `dataset.extend()`
- `<module>.open()`
- `json.dump()`

*Lines 90–115*

---

### Method: `def train_model() -> Any`

**Calls:**
- `<module>.print()`
- `<module>.BitsAndBytesConfig()`
- `AutoModelForCausalLM.from_pretrained()`
- `AutoTokenizer.from_pretrained()`
- `<module>.prepare_model_for_kbit_training()`
- `<module>.LoraConfig()`
- `<module>.get_peft_model()`
- `os.path.exists()`
- `<module>.print()`
- `pd.DataFrame()`
- `<module>.load_dataset()`
- `<module>.len()`
- `dataset.train_test_split()`
- `<module>.TrainingArguments()`
- `<module>.SFTTrainer()`
- `<module>.zip()`
- `trainer.train()`
- `trainer.model.save_pretrained()`
- `tokenizer.save_pretrained()`
- `log.get()`
- `metrics_data.append()`
- `metrics_data.append()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `<module>.print()`
- `<module>.str()`
- `pd.DataFrame()`

*Lines 117–248*

---

### Method: `def process_file_for_lora(file_path) -> Any`

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| `file_path` | `Any` |  |

**Calls:**
- `<module>.get_file_hash()`
- `os.path.basename()`
- `<module>.is_file_processed()`
- `pd.DataFrame()`
- `pd.DataFrame()`
- `<module>.load_file()`
- `"\n".join()`
- `<module>.generate_training_data()`
- `<module>.append_to_dataset()`
- `<module>.mark_file_processed()`
- `pd.DataFrame()`
- `<module>.len()`
- `", ".join()`
- `<module>.train_model()`

*Lines 250–290*

---

### Method: `def clear_lora_data() -> Any`

**Calls:**
- `os.path.exists()`
- `os.remove()`
- `os.path.exists()`
- `os.remove()`
- `os.path.exists()`
- `shutil.rmtree()`

*Lines 294–305*

---

> **Source file:** `lora/train_lora.py` (python)
