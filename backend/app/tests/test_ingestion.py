from app.services.ingestion import ingest_document
from app.storage.faiss_store import FaissStore


def test_ingest_txt_document(tmp_path) -> None:
    file_path = tmp_path / "sample.txt"

    file_path.write_text("Hello DocMind " * 50)

    store = FaissStore()

    ingest_document(file_path, store)

    assert store.index.ntotal > 0
    assert len(store.metadata) > 0
    assert store.metadata[0]["doc_name"] == "sample.txt"