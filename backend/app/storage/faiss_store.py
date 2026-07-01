import json
from pathlib import Path

import faiss
import numpy as np


class FaissStore:
    def __init__(self, dimension: int = 384):
        self.index = faiss.IndexFlatIP(dimension)
        self.metadata: list[dict] = []

    def add(
        self,
        vectors: list[list[float]],
        metadata: list[dict],
    ) -> None:
        self.index.add(
            np.array(vectors, dtype="float32")
        )
        self.metadata.extend(metadata)

    def save(self, storage_dir: Path) -> None:
        storage_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        faiss.write_index(
            self.index,
            str(storage_dir / "index.bin"),
        )

        (storage_dir / "metadata.json").write_text(
            json.dumps(self.metadata, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def load(cls, storage_dir: Path) -> "FaissStore":
        index_path = storage_dir / "index.bin"
        metadata_path = storage_dir / "metadata.json"

        if not index_path.exists() or not metadata_path.exists():
            return cls()

        store = cls()

        store.index = faiss.read_index(
            str(index_path)
        )

        store.metadata = json.loads(
            metadata_path.read_text(
                encoding="utf-8"
            )
        )

        return store