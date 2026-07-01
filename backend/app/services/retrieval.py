import numpy as np

from app.services.embedder import embed_texts
from app.storage.faiss_store import FaissStore

# Cosine similarity threshold.
# Higher = stricter retrieval.
SIMILARITY_THRESHOLD = 0.35


def retrieve(query: str, store: FaissStore, k: int = 5) -> list[dict]:
    if store.index.ntotal == 0:
        return []

    query_vector = np.array(
        embed_texts([query]),
        dtype="float32",
    )

    scores, indices = store.index.search(query_vector, k)

    seen = set()
    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        if score < SIMILARITY_THRESHOLD:
            continue

        item = store.metadata[idx]

        key = (
            item.get("doc_name", "unknown"),
            item.get("page", 1),
            item.get("text", ""),
        )

        if key in seen:
            continue

        seen.add(key)

        results.append({
            **item,
            "score": float(score),
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    # Only send the best chunks to the LLM
    return results[:3]