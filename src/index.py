"""
⚡ index.py — Pipeline d'indexation
======================================

Scanne tous les fichiers .md dans data/tables/,
génère les embeddings et les stocke dans ChromaDB.

Usage : python src/index.py
"""

import os
import sys
import yaml
from pathlib import Path

from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_config():
    repo_root = Path(__file__).resolve().parent.parent
    config_path = repo_root / "config.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_markdown_files(tables_dir: str):
    """Charge tous les fichiers .md du dossier tables_dir."""
    docs = []
    path = Path(tables_dir)
    if not path.exists():
        print(f"❌ Dossier introuvable : {tables_dir}")
        print(f"   Crée-le et mets-y tes fichiers .md de description de tables.")
        sys.exit(1)

    md_files = list(path.glob("*.md"))
    if not md_files:
        print(f"❌ Aucun fichier .md trouvé dans {tables_dir}")
        sys.exit(1)

    print(f"📄 {len(md_files)} fichiers .md trouvés dans {tables_dir}")
    for md_file in md_files:
        loader = TextLoader(str(md_file))
        docs.extend(loader.load())

    print(f"📚 {len(docs)} documents chargés")
    return docs


def main():
    config = load_config()
    repo_root = Path(__file__).resolve().parent.parent

    tables_dir = repo_root / config["tables_dir"]
    persist_dir = repo_root / config["persist_dir"]

    # ── 1. Chargement ──
    documents = load_markdown_files(str(tables_dir))

    # ── 2. Chunking ──
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        separators=["\n## ", "\n### ", "\n---\n", "\n\n", "\n", " "],
    )
    chunks = text_splitter.split_documents(documents)
    print(f"🧩 {len(chunks)} chunks après split")

    # ── 3. Embedding → ChromaDB ──
    print(f"🧠 Génération des embeddings avec '{config['embedding_model']}'...")
    embeddings = OllamaEmbeddings(model=config["embedding_model"])

    # Petit hack pour le nom du modèle d'embedding dans les métadonnées
    for chunk in chunks:
        chunk.metadata["embedding_model"] = config["embedding_model"]

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(persist_dir),
    )
    vectorstore.persist()

    print(f"✅ Indexation terminée — {len(chunks)} chunks dans {persist_dir}")
    print(f"   Tu peux maintenant lancer : python src/query.py")


if __name__ == "__main__":
    main()
