from pathlib import Path

from app.services.chunker import chunk_text
from app.services.embedder import embed_texts
from app.services.parser import parse_document
from app.storage.faiss_store import FaissStore


def ingest_document(file_path: Path, store: FaissStore) -> None:
    pages = parse_document(file_path)

    texts = []
    metadata = []

    for page in pages:
        chunks = chunk_text(page["text"])

        for chunk in chunks:
            texts.append(chunk)
            metadata.append(
                {
                    "doc_name": file_path.name,
                    "page": page["page"],
                    "text": chunk,
                }
            )

    vectors = embed_texts(texts)

    store.add(vectors, metadata)