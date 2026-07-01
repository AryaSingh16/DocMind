from app.services.embedder import embed_texts


def test_embed_texts_returns_384_dimensions() -> None:
    embeddings = embed_texts(["Hello DocMind"])

    assert len(embeddings) == 1
    assert len(embeddings[0]) == 384