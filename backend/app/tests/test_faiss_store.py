from app.storage.faiss_store import FaissStore


def test_faiss_store_saves_files(tmp_path) -> None:
    store = FaissStore()

    vectors = [[0.1] * 384]
    metadata = [{"doc": "sample.txt", "page": 1}]

    store.add(vectors, metadata)
    store.save(tmp_path)

    assert (tmp_path / "index.bin").exists()
    assert (tmp_path / "metadata.json").exists()