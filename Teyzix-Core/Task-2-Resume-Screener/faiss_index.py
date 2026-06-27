import faiss
import numpy as np
import os
import pickle
from sentence_transformers import SentenceTransformer

# Load model once at module level
model = SentenceTransformer("all-MiniLM-L6-v2")

INDEX_PATH = "results/faiss.index"
META_PATH = "results/faiss_meta.pkl"


def build_index(candidates: list):
    """
    Build a FAISS index from candidate resume texts.
    candidates: list of dicts with 'raw_text' and 'name' keys
    """
    os.makedirs("results", exist_ok=True)

    texts = [c.get("raw_text", "") for c in candidates]
    names = [c.get("name", "Unknown") for c in candidates]

    # Generate embeddings
    embeddings = model.encode(texts, convert_to_numpy=True)
    embeddings = embeddings.astype("float32")

    # Normalize for cosine similarity
    faiss.normalize_L2(embeddings)

    # Build flat index (exact search)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner Product = cosine after normalize
    index.add(embeddings)

    # Save index and metadata
    faiss.write_index(index, INDEX_PATH)
    with open(META_PATH, "wb") as f:
        pickle.dump(names, f)

    return index, names


def search_index(jd_text: str, top_k: int = 5):
    """
    Search FAISS index for top_k most similar resumes to the JD.
    Returns list of (name, score) tuples.
    """
    if not os.path.exists(INDEX_PATH):
        return []

    # Load index and metadata
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "rb") as f:
        names = pickle.load(f)

    # Encode JD
    jd_embedding = model.encode([jd_text], convert_to_numpy=True).astype("float32")
    faiss.normalize_L2(jd_embedding)

    # Search
    scores, indices = index.search(jd_embedding, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < len(names):
            results.append({
                "name": names[idx],
                "faiss_score": round(float(score) * 100, 2)
            })

    return results


def get_faiss_score(candidate_name: str, jd_text: str, candidates: list) -> float:
    """
    Get FAISS similarity score for a specific candidate against JD.
    Used inside matching engine to add FAISS score to final ranking.
    """
    results = search_index(jd_text, top_k=len(candidates))
    for r in results:
        if r["name"] == candidate_name:
            return r["faiss_score"]
    return 0.0