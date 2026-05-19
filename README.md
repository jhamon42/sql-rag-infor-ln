# SQL RAG — Infor LN

Générateur de requêtes SQL contextuel pour **Infor LN 10.7** sur base des descriptions de tables au format Markdown.

## Concept

Pipeline RAG (Retrieval Augmented Generation) à deux temps :

1. **Indexation** — les fichiers Markdown de description des tables sont encodés en embeddings et stockés dans une base vectorielle (ChromaDB).
2. **Requête** — une question utilisateur → recherche sémantique des tables pertinentes → contexte injecté dans un prompt → LLM local génère la requête SQL.

## Architecture

```
📁 sql-rag-infor-ln/
├── data/tables/        ← Mets tes fichiers .md de description de tables ici
├── src/
│   ├── index.py        ⚡ Pipeline d'indexation (embeddings → vectorstore)
│   ├── retriever.py    🔍 Recherche sémantique dans la base vectorielle
│   ├── generator.py    🧠 Génération SQL via Ollama
│   └── query.py        💬 CLI interactive complète (question → SQL)
├── config.yaml         Configuration (modèles, paths, etc.)
└── requirements.txt    Dépendances Python
```

## Prérequis

- Python 3.10+
- [Ollama](https://ollama.ai) installé
- Modèles téléchargés (voir config.yaml par défaut)

## Installation

```bash
cd sql-rag-infor-ln
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

### 1. Indexer les descriptions de tables

Place les fichiers `.md` dans `data/tables/`, puis :

```bash
python src/index.py
```

### 2. Lancer le chat interactif

```bash
python src/query.py
```

Exemple :

```
> Donne-moi toutes les commandes clients créées ce mois-ci avec leurs lignes

🔍 Tables récupérées : tdsls400, tdsls401, tdsls041
🧠 Génération...
────────────────────────────────────────
SELECT ...
────────────────────────────────────────
```

## Configuration

Voir `config.yaml`. Modèles et paramètres ajustables :

- **embedding_model** : modèle pour les embeddings (défaut: `nomic-embed-text`)
- **llm_model** : modèle pour la génération SQL (défaut: `qwen2.5-coder:7b`)
- **chunk_size** / **k_results** : paramètres de chunking et retrieval

## Licence

MIT
