import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

_model = None


def get_embedder() -> SentenceTransformer:
    """Lazy-load the embedding model once per process (same model family used in Task 2)."""
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def build_index(chunks: list[str], index_dir: str) -> str:
    """Embed chunks, build a FAISS index, and persist it + the raw chunks to disk.
    Returns the directory path where the index lives."""
    os.makedirs(index_dir, exist_ok=True)

    embedder = get_embedder()
    embeddings = embedder.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
    embeddings = embeddings.astype("float32")

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)  # cosine similarity via normalized inner product
    index.add(embeddings)

    faiss.write_index(index, os.path.join(index_dir, "index.faiss"))
    with open(os.path.join(index_dir, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f)

    return index_dir


def search_index(index_dir: str, query: str, top_k: int = 5) -> list[dict]:
    """Load a persisted index and return the top_k most relevant chunks for the query."""
    index_path = os.path.join(index_dir, "index.faiss")
    chunks_path = os.path.join(index_dir, "chunks.json")

    if not os.path.exists(index_path) or not os.path.exists(chunks_path):
        raise FileNotFoundError("FAISS index not found for this document")

    index = faiss.read_index(index_path)
    with open(chunks_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    embedder = get_embedder()
    query_vec = embedder.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype("float32")

    scores, indices = index.search(query_vec, min(top_k, len(chunks)))

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        results.append({"text": chunks[idx], "score": float(score)})
    return results
