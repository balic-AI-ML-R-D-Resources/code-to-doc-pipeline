# Code-Doc Pipeline

> Parse codebases → extract functional design with LLMs → store in PostgreSQL & Neo4j → generate Markdown docs → upload to Dify Knowledge Base → generate BRD / HLD / LLD documents.

## Architecture

```
GitHub Repository
        │
        ▼
Code Parser (Tree-sitter)
        │
        ▼
Extraction Agent (Gemini LLM)
        │
        ▼
Structured Functional JSON
        │
        ├──► PostgreSQL  (relational metadata)
        ├──► Neo4j       (code call-graph)
        └──► Markdown    (functional summaries)
                 │
                 ▼
         Dify Knowledge Base
                 │
                 ▼
        Document Orchestrator
                 │
      ┌──────────┼──────────┐
      │          │          │
 Retrieve KB  Query PG  Query Neo4j
      │          │          │
      └──────────┴──────────┘
                 │
            Context Assembly
                 │
                 ▼
                LLM
                 │
                 ▼
          BRD / HLD / LLD
```

## Quick Start

### 1. Infrastructure
```bash
docker-compose up -d
```

### 2. Install
```bash
cp .env.example .env
# Edit .env with your API keys

pip install -e .
```

### 3. Run the ingestion pipeline
```bash
# Full ingestion pipeline (parse → extract → store → generate → upload)
codedoc run /path/to/your/repo --dataset-name "My Project"

# Or run individual steps:
codedoc parse    /path/to/repo -o parsed.json
codedoc extract  /path/to/repo -o enriched.json
codedoc store    /path/to/repo --reset
codedoc generate /path/to/repo -o ./output
codedoc upload   --dataset-name "My Project"
```

### 4. Generate documents (BRD / HLD / LLD)
```bash
# Generate all three documents at once
codedoc generate-all "My Project"

# Or generate individually:
codedoc generate-brd "My Project"
codedoc generate-hld "My Project"
codedoc generate-lld "My Project"

# Options:
#   --output-dir, -o    Output directory (default: output/docs)
#   --skip-kb           Skip Dify KB retrieval (use PostgreSQL + Neo4j only)
#   --verbose, -v       Debug logging
```

## CLI Commands

### Ingestion Pipeline

| Command    | Description                                          |
|------------|------------------------------------------------------|
| `parse`    | Parse repo into structural JSON (no LLM)             |
| `extract`  | Parse + LLM functional enrichment                    |
| `store`    | Parse + enrich + insert into PostgreSQL & Neo4j       |
| `generate` | Parse + enrich + generate Markdown docs               |
| `upload`   | Upload existing Markdown docs to Dify KB              |
| `run`      | Full pipeline: all of the above in sequence           |

### Document Generation

| Command        | Description                                          |
|----------------|------------------------------------------------------|
| `generate-brd` | Generate a Business Requirements Document             |
| `generate-hld` | Generate a High-Level Design document                 |
| `generate-lld` | Generate a Low-Level Design document                  |
| `generate-all` | Generate all three (BRD + HLD + LLD)                  |

Document generation queries PostgreSQL, Neo4j, and the Dify Knowledge Base to assemble rich context, then uses an LLM to produce each document type.

## Supported Languages

- Java (via `tree-sitter-java`)
- Python (via `tree-sitter-python`)
- TypeScript (via `tree-sitter-typescript`)

## Configuration

All config is loaded from environment variables (see `.env.example`):

| Variable          | Purpose                          |
|-------------------|----------------------------------|
| `GOOGLE_API_KEY`  | Gemini API key for extraction    |
| `LLM_MODEL`       | Model name (default: gemini-2.0-flash) |
| `PG_*`            | PostgreSQL connection            |
| `NEO4J_*`         | Neo4j connection                 |
| `DIFY_*`          | Dify API connection              |
| `DOCS_OUTPUT_DIR` | Output dir for BRD/HLD/LLD docs  |

## Project Structure

```
code-doc-pipeline/
├── docker-compose.yml          # PostgreSQL + Neo4j
├── pyproject.toml              # Dependencies & CLI entry point
├── .env.example                # Config template
├── src/
│   ├── cli.py                  # Typer CLI (codedoc command)
│   ├── config.py               # Centralized configuration
│   ├── models/
│   │   └── schema.py           # Pydantic models (single source of truth)
│   ├── parser/
│   │   └── tree_sitter_parser.py  # Multi-language code parser
│   ├── extractor/
│   │   └── extraction_agent.py # LLM functional enrichment agent
│   ├── storage/
│   │   ├── postgres_store.py   # PostgreSQL insertion
│   │   └── neo4j_store.py      # Neo4j graph insertion
│   ├── generator/
│   │   └── markdown_generator.py  # Per-module Markdown output
│   ├── dify/
│   │   └── knowledge_uploader.py  # Dify KB API upload
│   ├── retrieval/              # ← NEW: Multi-source retrieval
│   │   ├── kb_retriever.py     # Dify KB semantic retrieval
│   │   ├── pg_retriever.py     # PostgreSQL structured queries
│   │   └── graph_retriever.py  # Neo4j graph queries
│   └── orchestrator/           # ← NEW: Document generation
│       ├── context_assembler.py   # Multi-source context merging
│       ├── doc_generator.py       # LLM prompts & generation
│       └── orchestrator.py        # Top-level coordinator
└── output/                     # Generated documents
    ├── *.md                    # Functional Markdown (ingestion)
    └── docs/                   # BRD, HLD, LLD documents
```

