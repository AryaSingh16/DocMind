from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_upload_txt_file() -> None:
    response = client.post(
        "/upload",
        files={"file": ("test.txt", b"Hello DocMind")},
    )

    assert response.status_code == 200
    assert response.json() == {"doc_id": "test.txt"}