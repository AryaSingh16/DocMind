from sentence_transformers import SentenceTransformer

_model = SentenceTransformer("all-MiniLM-L6-v2")


def embed_texts(texts: list[str]) -> list[list[float]]:
    embeddings = _model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,  # unit vectors → cosine via dot product
    )
    return embeddings.tolist()