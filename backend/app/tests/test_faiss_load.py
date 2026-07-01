from app.storage.faiss_store import FaissStore


def test_load_saved_store(tmp_path) -> None:
    store = FaissStore()

    store.add(
        [[0.1] * 384],
        [{"doc": "sample.txt"}],
    )

    store.save(tmp_path)

    loaded = FaissStore.load(tmp_path)

    assert loaded.index.ntotal == 1
    assert loaded.metadata[0]["doc"] == "sample.txt"