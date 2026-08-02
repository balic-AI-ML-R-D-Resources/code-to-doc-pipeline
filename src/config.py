"""
Centralized configuration loaded from environment variables.
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    base_url: str = field(default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "qwen2.5-coder:7b"))


@dataclass
class PostgresConfig:
    host: str = field(default_factory=lambda: os.getenv("PG_HOST", "localhost"))
    port: int = field(default_factory=lambda: int(os.getenv("PG_PORT", "5433")))
    user: str = field(default_factory=lambda: os.getenv("PG_USER", "postgres"))
    password: str = field(default_factory=lambda: os.getenv("PG_PASSWORD", "postgres"))
    database: str = field(default_factory=lambda: os.getenv("PG_DATABASE", "codedoc"))

    @property
    def dsn(self) -> str:
        return f"host={self.host} port={self.port} dbname={self.database} user={self.user} password={self.password}"


@dataclass
class Neo4jConfig:
    uri: str = field(default_factory=lambda: os.getenv("NEO4J_URI", "bolt://localhost:7687"))
    user: str = field(default_factory=lambda: os.getenv("NEO4J_USER", "neo4j"))
    password: str = field(default_factory=lambda: os.getenv("NEO4J_PASSWORD", "password"))


@dataclass
class DifyConfig:
    api_base: str = field(default_factory=lambda: os.getenv("DIFY_API_BASE", "http://localhost/v1"))
    api_key: str = field(default_factory=lambda: os.getenv("DIFY_API_KEY", ""))
    dataset_id: str = field(default_factory=lambda: os.getenv("DIFY_DATASET_ID", ""))


@dataclass
class AppConfig:
    llm: LLMConfig = field(default_factory=LLMConfig)
    postgres: PostgresConfig = field(default_factory=PostgresConfig)
    neo4j: Neo4jConfig = field(default_factory=Neo4jConfig)
    dify: DifyConfig = field(default_factory=DifyConfig)
    output_dir: Path = field(
        default_factory=lambda: Path(os.getenv("OUTPUT_DIR", "output"))
    )
    docs_output_dir: Path = field(
        default_factory=lambda: Path(os.getenv("DOCS_OUTPUT_DIR", "output/docs"))
    )


def load_config() -> AppConfig:
    """Load and return the application configuration."""
    return AppConfig()
