from fastapi.testclient import TestClient

from main import app
from app.api.upload import store

client = TestClient(app)


def test_list_documents() -> None:
    store.metadata.clear()
    store.index.reset()

    store.metadata.append(
        {"doc_name": "sample.txt", "page": 1, "text": "mock"}
    )
    import numpy as np
    store.index.add(np.array([[1.0] + [0.0]*383], dtype="float32"))  # unit vector required for IndexFlatIP

    response = client.get("/documents")

    assert response.status_code == 200
    assert response.json() == {
        "documents": ["sample.txt"]
    }