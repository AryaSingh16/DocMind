from fastapi.testclient import TestClient
from unittest.mock import patch

from main import app

client = TestClient(app)


@patch("app.api.upload.generate_answer")
@patch("app.api.upload.retrieve")
def test_query_endpoint(
    mock_retrieve,
    mock_generate,
) -> None:
    mock_retrieve.return_value = [
        {
            "doc_name": "a.txt",
            "page": 1,
            "text": "Hello",
            "score": 0.1,
        }
    ]

    mock_generate.return_value = "Hi"

    response = client.post(
        "/query",
        json={"question": "Hello?"},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Hi"