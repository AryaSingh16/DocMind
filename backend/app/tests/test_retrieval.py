from unittest.mock import patch
from app.services.retrieval import retrieve, SIMILARITY_THRESHOLD
from app.storage.faiss_store import FaissStore


@patch("app.services.retrieval.embed_texts")
def test_retrieve_returns_results(mock_embed) -> None:
    # Unit vector in first dim → cosine with itself = 1.0 (above threshold)
    vec = [1.0] + [0.0] * 383
    mock_embed.return_value = [vec]
    store = FaissStore()
    store.add([vec], [{"doc_name": "test.txt", "text": "Hello DocMind", "page": 1}])
    results = retrieve("Hello", store, k=1)
    assert len(results) == 1
    assert results[0]["page"] == 1


@patch("app.services.retrieval.embed_texts")
def test_retrieve_below_threshold_returns_empty(mock_embed) -> None:
    # Orthogonal query vector → cosine = 0.0 < SIMILARITY_THRESHOLD
    stored_vec = [1.0] + [0.0] * 383
    query_vec = [0.0, 1.0] + [0.0] * 382
    mock_embed.return_value = [query_vec]
    store = FaissStore()
    store.add([stored_vec], [{"doc_name": "test.txt", "text": "CEO info", "page": 1}])
    results = retrieve("company revenue", store, k=1)
    assert results == []


def test_retrieve_empty_store_returns_empty() -> None:
    store = FaissStore()
    with patch("app.services.retrieval.embed_texts", return_value=[[0.0] * 384]):
        results = retrieve("anything", store, k=3)
    assert results == []