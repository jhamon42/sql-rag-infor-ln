"""
🧠 generator.py — Génération SQL via Ollama
==============================================

Prend un contexte (descriptions de tables) + une question
et génère la requête SQL via un LLM local.

Usage :
    from generator import generate_sql
    sql = generate_sql(contexte, question)
"""

import json
import yaml
from pathlib import Path

import requests


def load_config():
    repo_root = Path(__file__).resolve().parent.parent
    config_path = repo_root / "config.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


SYSTEM_PROMPT = """Tu es un expert SQL sur l'ERP Infor LN 10.7.

Tu connais parfaitement le schéma de la base de données.
Tu génères UNIQUEMENT la requête SQL, sans explications superflues.
Tu réponds en SQL pur, directement exécutable.

Règles :
- Utilise les noms de tables et colonnes exacts fournis dans le contexte.
- Privilégie des requêtes optimisées (index, pas de SELECT *).
- Si la question n'est pas claire, fais la supposition la plus probable.
- Ajoute des commentaires en français si la requête est complexe.
- N'invente jamais de tables ou colonnes qui ne sont pas dans le contexte."""


def generate_sql(context: str, question: str, config: dict = None) -> str:
    """
    Génère une requête SQL à partir d'un contexte et d'une question.

    Args:
        context: Descriptions des tables pertinentes
        question: Question utilisateur en langage naturel
        config: Configuration (optionnel, chargée auto sinon)

    Returns:
        Requête SQL générée
    """
    if config is None:
        config = load_config()

    user_prompt = f"""# Contexte — Tables disponibles

{context}

# Question

{question}

# Requête SQL"""
    ollama_url = "http://localhost:11434/api/generate"
    payload = {
        "model": config["llm_model"],
        "system": SYSTEM_PROMPT,
        "prompt": user_prompt,
        "stream": False,
        "options": {
            "temperature": config.get("temperature", 0.1),
            "num_predict": config.get("max_tokens", 2048),
        },
    }

    try:
        resp = requests.post(ollama_url, json=payload, timeout=120)
        resp.raise_for_status()
        result = resp.json()
        return result["response"].strip()
    except requests.exceptions.ConnectionError:
        return f"❌ Impossible de contacter Ollama sur {ollama_url}\n   Vérifie qu'il est lancé : ollama serve"
    except Exception as e:
        return f"❌ Erreur lors de la génération : {e}"


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage : python src/generator.py '<question>'")
        sys.exit(1)

    question = sys.argv[1]
    context = sys.argv[2] if len(sys.argv) > 2 else ""

    sql = generate_sql(context, question)
    print(sql)
