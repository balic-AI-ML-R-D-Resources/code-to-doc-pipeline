"""
CLI entry point for the code-doc-pipeline.

Usage:
    codedoc parse       <repo_path>                 Parse a repository into structured JSON
    codedoc extract     <repo_path>                 Parse + LLM enrich
    codedoc store       <repo_path>  [--pg] [--neo4j]  Parse + enrich + store
    codedoc generate    <repo_path>                 Parse + enrich + generate Markdown
    codedoc upload      [--output-dir <dir>]        Upload Markdown to Dify KB
    codedoc run         <repo_path>                 Full pipeline: parse → extract → store → generate → upload
"""

from __future__ import annotations

import json
import logging
import sys

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.logging import RichHandler

from src.config import load_config

app = typer.Typer(
    name="codedoc",
    help="Parse codebases → extract functional design → store & generate docs.",
    add_completion=False,
)
console = Console()


def _setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        handlers=[RichHandler(rich_tracebacks=True, show_path=False)],
    )


# ── Commands ─────────────────────────────────────────────────────────────────

@app.command()
def parse(
    repo_path: str = typer.Argument(..., help="Path to the repository root"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Write JSON output to file"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Parse a repository and output structural JSON (no LLM call)."""
    _setup_logging(verbose)
    from src.parser import TreeSitterParser

    parser = TreeSitterParser()
    files = parser.parse_directory(repo_path)

    from src.models.schema import FileDetail
    data = [f.model_dump() for f in files]

    if output:
        Path(output).write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        console.print(f"[green]✓[/green] Wrote {len(files)} files to {output}")
    else:
        console.print_json(json.dumps(data, indent=2, default=str))

    console.print(f"\n[bold]Parsed {len(files)} files, "
                  f"{sum(len(f.classes) for f in files)} classes, "
                  f"{sum(len(c.methods) for f in files for c in f.classes)} methods[/bold]")


@app.command()
def extract(
    repo_path: str = typer.Argument(..., help="Path to the repository root"),
    output: Optional[str] = typer.Option(None, "--output", "-o"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Parse a repository and enrich with LLM functional extraction."""
    _setup_logging(verbose)
    config = load_config()

    from src.parser import TreeSitterParser
    from src.extractor import ExtractionAgent

    parser = TreeSitterParser()
    files = parser.parse_directory(repo_path)
    console.print(f"[cyan]Parsed {len(files)} files. Starting LLM enrichment…[/cyan]")

    agent = ExtractionAgent(config.llm)
    files = agent.enrich_files(files)

    data = [f.model_dump() for f in files]
    if output:
        Path(output).write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        console.print(f"[green]✓[/green] Wrote enriched JSON to {output}")
    else:
        console.print_json(json.dumps(data, indent=2, default=str))


@app.command()
def store(
    repo_path: str = typer.Argument(..., help="Path to the repository root"),
    pg: bool = typer.Option(True, "--pg/--no-pg", help="Store in PostgreSQL"),
    neo4j: bool = typer.Option(True, "--neo4j/--no-neo4j", help="Store in Neo4j"),
    reset: bool = typer.Option(False, "--reset", help="Drop/clear existing data first"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Parse, enrich, and store in PostgreSQL and/or Neo4j."""
    _setup_logging(verbose)
    config = load_config()

    from src.parser import TreeSitterParser
    from src.extractor import ExtractionAgent

    parser = TreeSitterParser()
    files = parser.parse_directory(repo_path)
    console.print(f"[cyan]Parsed {len(files)} files. Starting LLM enrichment…[/cyan]")

    agent = ExtractionAgent(config.llm)
    files = agent.enrich_files(files)

    if pg:
        from src.storage import PostgresStore
        with PostgresStore(config.postgres) as pg_store:
            if reset:
                pg_store.drop_all()
            pg_store.init_schema()
            pg_store.insert_files(files)
            console.print("[green]✓[/green] Stored in PostgreSQL")

    if neo4j:
        from src.storage import Neo4jStore
        with Neo4jStore(config.neo4j) as neo4j_store:
            if reset:
                neo4j_store.clear_all()
            neo4j_store.init_constraints()
            neo4j_store.insert_files(files)
            console.print("[green]✓[/green] Stored in Neo4j")


@app.command()
def generate(
    repo_path: str = typer.Argument(..., help="Path to the repository root"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Parse, enrich, and generate Markdown documentation."""
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.output_dir

    from src.parser import TreeSitterParser
    from src.extractor import ExtractionAgent
    from src.generator import MarkdownGenerator

    parser = TreeSitterParser()
    files = parser.parse_directory(repo_path)
    console.print(f"[cyan]Parsed {len(files)} files. Starting LLM enrichment…[/cyan]")

    agent = ExtractionAgent(config.llm)
    files = agent.enrich_files(files)

    gen = MarkdownGenerator(out)
    paths = gen.generate(files, repo_name=Path(repo_path).name)
    console.print(f"[green]✓[/green] Generated {len(paths)} Markdown documents in {out}")


@app.command()
def upload(
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    dataset_name: Optional[str] = typer.Option(None, "--dataset-name"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Upload generated Markdown documents to a Dify Knowledge Base."""
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.output_dir

    import httpx
    from src.dify import DifyKnowledgeUploader

    try:
        with DifyKnowledgeUploader(config.dify) as uploader:
            if dataset_name:
                uploader.create_dataset(dataset_name, "Auto-generated code documentation")
            doc_ids = uploader.upload_all(out)
            console.print(f"[green]✓[/green] Uploaded {len(doc_ids)} documents to Dify")
    except httpx.RequestError as e:
        console.print(f"[red]Error: Cannot connect to Dify API ({config.dify.api_base}).[/red]")
        console.print("[yellow]Please ensure your Dify instance is running and DIFY_API_BASE/DIFY_API_KEY are correctly configured in your .env file.[/yellow]")
        if verbose:
            console.print(f"[dim]{e}[/dim]")
        raise typer.Exit(code=1)


@app.command()
def run(
    repo_path: str = typer.Argument(..., help="Path to the repository root"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    pg: bool = typer.Option(True, "--pg/--no-pg"),
    neo4j_flag: bool = typer.Option(True, "--neo4j/--no-neo4j"),
    reset: bool = typer.Option(False, "--reset"),
    skip_upload: bool = typer.Option(False, "--skip-upload"),
    dataset_name: Optional[str] = typer.Option(None, "--dataset-name"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """
    Full pipeline: parse → extract → store → generate → upload.
    """
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.output_dir

    # ── Step 1: Parse ────────────────────────────────────────────────────
    console.rule("[bold blue]Step 1: Parsing repository")
    from src.parser import TreeSitterParser
    parser = TreeSitterParser()
    files = parser.parse_directory(repo_path)
    console.print(f"  Parsed {len(files)} files")

    # ── Step 2: Extract ──────────────────────────────────────────────────
    console.rule("[bold blue]Step 2: LLM functional extraction")
    from src.extractor import ExtractionAgent
    agent = ExtractionAgent(config.llm)
    files = agent.enrich_files(files)
    console.print("  Enrichment complete")

    # ── Step 3: Store ────────────────────────────────────────────────────
    console.rule("[bold blue]Step 3: Database storage")
    if pg:
        from src.storage import PostgresStore
        with PostgresStore(config.postgres) as pg_store:
            if reset:
                pg_store.drop_all()
            pg_store.init_schema()
            pg_store.insert_files(files)
        console.print("  [green]✓[/green] PostgreSQL")

    if neo4j_flag:
        from src.storage import Neo4jStore
        with Neo4jStore(config.neo4j) as neo4j_store:
            if reset:
                neo4j_store.clear_all()
            neo4j_store.init_constraints()
            neo4j_store.insert_files(files)
        console.print("  [green]✓[/green] Neo4j")

    # ── Step 4: Generate Markdown ────────────────────────────────────────
    console.rule("[bold blue]Step 4: Markdown generation")
    from src.generator import MarkdownGenerator
    gen = MarkdownGenerator(out)
    paths = gen.generate(files, repo_name=Path(repo_path).name)
    console.print(f"  Generated {len(paths)} documents")

    # ── Step 5: Upload to Dify ───────────────────────────────────────────
    if not skip_upload:
        console.rule("[bold blue]Step 5: Dify Knowledge Base upload")
        import httpx
        from src.dify import DifyKnowledgeUploader
        try:
            with DifyKnowledgeUploader(config.dify) as uploader:
                if dataset_name:
                    uploader.create_dataset(dataset_name, "Auto-generated code documentation")
                doc_ids = uploader.upload_all(out)
                console.print(f"  Uploaded {len(doc_ids)} documents")
        except httpx.RequestError as e:
            console.print(f"  [red]Error: Cannot connect to Dify API ({config.dify.api_base}).[/red]")
            console.print("  [yellow]Please check your .env file configurations (DIFY_API_BASE, DIFY_API_KEY) and ensure Dify is running.[/yellow]")
            if verbose:
                console.print(f"  [dim]{e}[/dim]")
            raise typer.Exit(code=1)
    else:
        console.print("[dim]  Skipping Dify upload (--skip-upload)[/dim]")

    # ── Done ─────────────────────────────────────────────────────────────
    console.rule("[bold green]Pipeline complete")
    console.print(f"  Files parsed:       {len(files)}")
    console.print(f"  Classes extracted:  {sum(len(f.classes) for f in files)}")
    console.print(f"  Markdown docs:      {len(paths)}")
    console.print(f"  Output directory:   {out.resolve()}")


# ── Document generation commands ─────────────────────────────────────────────

@app.command("generate-brd")
def generate_brd(
    repo_name: str = typer.Argument(..., help="Name of the repository (used in document title)"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    skip_kb: bool = typer.Option(False, "--skip-kb", help="Skip Dify KB retrieval"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Generate a Business Requirements Document (BRD) from stored code data."""
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.docs_output_dir

    from src.orchestrator import DocOrchestrator

    console.rule("[bold blue]Generating BRD")
    orch = DocOrchestrator(config, skip_kb=skip_kb, output_dir=out)
    path = orch.generate_brd(repo_name)
    console.print(f"[green]✓[/green] BRD written to {path.resolve()}")


@app.command("generate-hld")
def generate_hld(
    repo_name: str = typer.Argument(..., help="Name of the repository (used in document title)"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    skip_kb: bool = typer.Option(False, "--skip-kb", help="Skip Dify KB retrieval"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Generate a High-Level Design (HLD) document from stored code data."""
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.docs_output_dir

    from src.orchestrator import DocOrchestrator

    console.rule("[bold blue]Generating HLD")
    orch = DocOrchestrator(config, skip_kb=skip_kb, output_dir=out)
    path = orch.generate_hld(repo_name)
    console.print(f"[green]✓[/green] HLD written to {path.resolve()}")


@app.command("generate-lld")
def generate_lld(
    repo_name: str = typer.Argument(..., help="Name of the repository (used in document title)"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    skip_kb: bool = typer.Option(False, "--skip-kb", help="Skip Dify KB retrieval"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Generate a Low-Level Design (LLD) document from stored code data."""
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.docs_output_dir

    from src.orchestrator import DocOrchestrator

    console.rule("[bold blue]Generating LLD")
    orch = DocOrchestrator(config, skip_kb=skip_kb, output_dir=out)
    path = orch.generate_lld(repo_name)
    console.print(f"[green]✓[/green] LLD written to {path.resolve()}")


@app.command("generate-all")
def generate_all(
    repo_name: str = typer.Argument(..., help="Name of the repository (used in document title)"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o"),
    skip_kb: bool = typer.Option(False, "--skip-kb", help="Skip Dify KB retrieval"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
):
    """Generate BRD, HLD, and LLD documents from stored code data."""
    _setup_logging(verbose)
    config = load_config()
    out = Path(output_dir) if output_dir else config.docs_output_dir

    from src.orchestrator import DocOrchestrator

    console.rule("[bold blue]Generating BRD + HLD + LLD")
    orch = DocOrchestrator(config, skip_kb=skip_kb, output_dir=out)
    paths = orch.generate_all(repo_name)
    console.rule("[bold green]Document generation complete")
    for p in paths:
        console.print(f"  [green]✓[/green] {p.name} → {p.resolve()}")


if __name__ == "__main__":
    app()

