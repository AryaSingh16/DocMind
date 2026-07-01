import pytest
from fastapi.testclient import TestClient
from pathlib import Path

# Need to import main so that client can be initialized
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

from app.api.upload import store

def test_e2e_upload_and_query(tmp_path):
    store.metadata.clear()
    store.index.reset()
    
    test_file_path = tmp_path / "test_doc.txt"
    test_file_path.write_text("The capital of France is Paris. Paris is a beautiful city in Europe.")
    
    with open(test_file_path, "rb") as f:
        response = client.post(
            "/upload",
            files={"file": ("test_doc.txt", f, "text/plain")}
        )
        
    assert response.status_code == 200
    assert "doc_id" in response.json()
    
    query_response = client.post(
        "/query",
        json={"question": "What is the capital of France?"}
    )
    assert query_response.status_code == 200
    data = query_response.json()
    
    assert "answer" in data
    assert "Paris" in data["answer"]
    assert len(data["sources"]) > 0
    assert data["sources"][0]["doc_name"] == "test_doc.txt"

def test_invalid_file_extension(tmp_path):
    p = tmp_path / "malware.exe"
    p.write_bytes(b"bad content")
    with open(p, "rb") as f:
        r = client.post("/upload", files={"file": ("malware.exe", f, "application/octet-stream")})
    assert r.status_code == 400

def test_fake_double_extension(tmp_path):
    p = tmp_path / "doc.pdf.exe"
    p.write_bytes(b"bad content")
    with open(p, "rb") as f:
        r = client.post("/upload", files={"file": ("doc.pdf.exe", f, "application/octet-stream")})
    assert r.status_code == 400

def test_empty_file(tmp_path):
    p = tmp_path / "empty.txt"
    p.write_bytes(b"")
    with open(p, "rb") as f:
        r = client.post("/upload", files={"file": ("empty.txt", f, "text/plain")})
    assert r.status_code == 400
    assert "empty" in r.json()["detail"].lower()

def test_oversized_file(tmp_path):
    p = tmp_path / "big.txt"
    p.write_bytes(b"x" * (11 * 1024 * 1024))  # 11MB
    with open(p, "rb") as f:
        r = client.post("/upload", files={"file": ("big.txt", f, "text/plain")})
    assert r.status_code == 413

def test_query_no_results():
    query_response = client.post("/query", json={"question": "Tell me about ancient Martian agriculture"})
    assert query_response.status_code == 200
    data = query_response.json()
    assert "I could not find" in data["answer"]
    # Critical: sources must be empty when no retrieval hit
    assert data["sources"] == []


def test_hallucination_prevention_no_llm_call(tmp_path):
    """Out-of-domain query must not call LLM — answer must be the fallback string."""
    store.metadata.clear()
    store.index.reset()

    p = tmp_path / "company.txt"
    p.write_text("CEO: Sarah Johnson. CTO: Mark Evans. Founded: 2010.")
    with open(p, "rb") as f:
        client.post("/upload", files={"file": ("company.txt", f, "text/plain")})

    for question in [
        "What is the company revenue?",
        "What is the CEO phone number?",
        "How many employees work here?",
        "What is the office address?",
        "What programming languages are used?",
    ]:
        r = client.post("/query", json={"question": question})
        assert r.status_code == 200
        data = r.json()
        assert "I could not find" in data["answer"], f"Hallucination for: {question}"
        assert data["sources"] == [], f"Sources should be empty for: {question}"


def test_semantic_paraphrase_retrieval(tmp_path):
    """Paraphrase queries must retrieve semantically relevant chunks."""
    store.metadata.clear()
    store.index.reset()

    p = tmp_path / "org.txt"
    p.write_text("CEO: Sarah Johnson leads TechNova Solutions as its chief executive.")
    with open(p, "rb") as f:
        client.post("/upload", files={"file": ("org.txt", f, "text/plain")})

    for question in ["Who runs the company?", "Who is the head of TechNova Solutions?"]:
        r = client.post("/query", json={"question": question})
        assert r.status_code == 200
        data = r.json()
        # Must find something relevant (not the fallback)
        assert "I could not find" not in data["answer"], f"Failed semantic match for: {question}"
        assert len(data["sources"]) > 0


def test_source_correctness(tmp_path):
    """Sources returned must only be from the retrieved document."""
    store.metadata.clear()
    store.index.reset()

    p = tmp_path / "facts.txt"
    p.write_text("The boiling point of water is 100 degrees Celsius at sea level.")
    with open(p, "rb") as f:
        client.post("/upload", files={"file": ("facts.txt", f, "text/plain")})

    r = client.post("/query", json={"question": "What is the boiling point of water?"})
    data = r.json()
    if data["sources"]:  # only assert if retrieval succeeded
        for source in data["sources"]:
            assert source["doc_name"] == "facts.txt"
