"""
🔍 retriever.py — Recherche sémantique
=========================================

Recherche les tables les plus pertinentes
dans la base vectorielle ChromaDB.

Utilisation :
    from retriever import get_retriever
    retriever = get_retriever()
    docs = retriever.invoke("liste des commandes clients")
"""

import yaml
from pathlib import Path

from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma


def load_config():
    repo_root = Path(__file__).resolve().parent.parent
    config_path = repo_root / "config.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def get_retriever(k: int = None):
    """
    Retourne un retriever ChromaDB prêt à l'emploi.

    Args:
        k: Nombre de résultats à retourner (défaut: config.yaml)
    """
    config = load_config()
    repo_root = Path(__file__).resolve().parent.parent

    persist_dir = repo_root / config["persist_dir"]
    embedding_model = config["embedding_model"]
    k = k or config["k_results"]

    if not persist_dir.exists():
        raise FileNotFoundError(
            f"Base vectorielle introuvable dans {persist_dir}. "
            "Lance d'abord : python src/index.py"
        )

    embeddings = OllamaEmbeddings(model=embedding_model)

    vectorstore = Chroma(
        persist_directory=str(persist_dir),
        embedding_function=embeddings,
    )

    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k},
    )


def search(query: str, k: int = None) -> list:
    """
    Recherche les documents les plus pertinents pour une requête.

    Args:
        query: Question utilisateur
        k: Nombre de résultats

    Returns:
        Liste de tuples (Document, score)
    """
    config = load_config()
    repo_root = Path(__file__).resolve().parent.parent

    persist_dir = repo_root / config["persist_dir"]
    embedding_model = config["embedding_model"]
    k = k or config["k_results"]

    embeddings = OllamaEmbeddings(model=embedding_model)

    vectorstore = Chroma(
        persist_directory=str(persist_dir),
        embedding_function=embeddings,
    )

    results = vectorstore.similarity_search_with_relevance_scores(
        query, k=k
    )

    return results


if __name__ == "__main__":
    # Test rapide
    import sys

    if len(sys.argv) < 2:
        print("Usage : python src/retriever.py '<requête>'")
        sys.exit(1)

    query = sys.argv[1]
    results = search(query)

    print(f"\n🔍 Résultats pour : '{query}'\n")
    for i, (doc, score) in enumerate(results, 1):
        source = doc.metadata.get("source", "inconnu")
        print(f"─── {i}. Score: {score:.3f} [{Path(source).name}] ───")
        print(doc.page_content[:300])
        print()
