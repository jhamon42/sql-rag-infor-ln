"""
💬 query.py — Chat interactif (question → SQL)
=================================================

Usage : python src/query.py
"""

import sys
from pathlib import Path

# Ajoute la racine au path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from src.retriever import search
from src.generator import generate_sql


console = Console()


def load_config():
    repo_root = Path(__file__).resolve().parent.parent
    config_path = repo_root / "config.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def format_context(results: list) -> str:
    """Formate les résultats du retriever en contexte pour le LLM."""
    parts = []
    seen = set()

    for doc, score in results:
        source = Path(doc.metadata.get("source", "inconnu")).stem
        if source in seen:
            continue
        seen.add(source)
        parts.append(f"## Table : {source}\n\n{doc.page_content}")

    return "\n\n".join(parts)


def print_results(sql: str, context_summary: str, sources: list):
    """Affiche le résultat dans un joli format."""
    console.print()

    # Tables trouvées
    table_names = []
    for doc, _ in sources:
        source = Path(doc.metadata.get("source", "inconnu")).stem
        if source not in table_names:
            table_names.append(source)

    console.print(
        Panel(
            f"[bold yellow]📊 Tables identifiées :[/bold yellow]\n"
            + "\n".join(f"  • `{t}`" for t in table_names),
            title="🔍 Retrieval",
            border_style="blue",
        )
    )

    # SQL généré
    console.print()
    console.print(
        Panel(
            f"[bold green]{sql}[/bold green]",
            title="🧠 SQL Généré",
            border_style="green",
        )
    )

    # Aide copie
    console.print()
    console.print(
        "[dim]💡 Tu peux copier la requête et l'exécuter dans ton client SQL.[/dim]"
    )


def interactive_loop(config: dict):
    """Boucle interactive question → SQL."""
    console.print()
    console.rule("[bold blue]SQL RAG — Infor LN[/bold blue]")
    console.print()
    console.print(
        "Pose une question en français, je génère la requête SQL 🔥"
    )
    console.print("Tape [bold red]/quit[/bold red] pour quitter.\n")

    while True:
        try:
            question = console.input("[bold cyan]❯ [/bold cyan]").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n👋 À plus !")
            break

        if not question:
            continue
        if question.lower() in ("/quit", "/exit", "quit", "exit"):
            console.print("👋 À plus !")
            break

        with console.status(
            "[bold yellow]🔍 Recherche des tables pertinentes...[/bold yellow]"
        ):
            results = search(question, k=config["k_results"])

        if not results:
            console.print(
                "[red]❌ Aucune table pertinente trouvée.[/red]"
            )
            continue

        context = format_context(results)

        with console.status(
            "[bold yellow]🧠 Génération de la requête SQL...[/bold yellow]"
        ):
            sql = generate_sql(context, question, config)

        print_results(sql, context, results)


def main():
    config = load_config()
    interactive_loop(config)


if __name__ == "__main__":
    main()
