import logging
from pathlib import Path

from fastapi import APIRouter, UploadFile, HTTPException

from app.services.ingestion import ingest_document
from app.storage.faiss_store import FaissStore
from app.models.query import QueryRequest, QueryResponse
from app.services.generator import generate_answer
from app.services.retrieval import retrieve

logger = logging.getLogger(__name__)

router = APIRouter()

store = FaissStore()

MAX_FILE_SIZE = 10 * 1024 * 1024 # 10MB


ALLOWED_SUFFIXES = {".pdf", ".txt"}

@router.post("/upload")
async def upload_document(file: UploadFile) -> dict[str, str]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    # Defeat fake extensions like "malware.pdf.exe" — check the true final suffix
    true_suffix = Path(file.filename).suffix.lower()
    if true_suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail="Only .pdf and .txt files are allowed.")

    # Block double-extension attacks e.g. "doc.txt.exe" has suffix ".exe" above, but also block "doc.pdf.txt" edge cases
    stem_suffix = Path(Path(file.filename).stem).suffix.lower()
    if stem_suffix and stem_suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail="Suspicious filename rejected.")

    file_bytes = await file.read()

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds 10MB limit.")

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    file_path = upload_dir / file.filename

    file_path.write_bytes(file_bytes)

    try:
        ingest_document(file_path, store)
        store.save(Path("app/storage"))
    except Exception as e:
        logger.error(f"Failed to ingest document {file.filename}: {e}")
        raise HTTPException(status_code=500, detail="Failed to process document.")

    return {"doc_id": file.filename}

@router.post("/query", response_model=QueryResponse)
def query_documents(request: QueryRequest) -> QueryResponse:
    try:
        results = retrieve(request.question, store)
    except Exception as e:
        logger.error(f"Error during retrieval: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve documents.")

    if not results:
        return {
        "answer": (
            "I could not find that information "
            "in the uploaded documents."
        ),
        "sources": [],
    }

    try:
        answer = generate_answer(
            request.question,
            " ".join([item["text"] for item in results]),
        )
    except Exception as e:
        logger.error(f"Error during answer generation: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate answer.")

    seen=set()
    sources = []

    for item in results:
        key = (item["doc_name"], item["page"])

        if key in seen:
            continue

        seen.add(key)


    sources.append({
        "doc_name": item["doc_name"],
        "page": item["page"],
        "text": item["text"][:200],
    })

    return QueryResponse(
        answer=answer,
        sources=sources,
    )

@router.get("/documents")
def list_documents() -> dict[str, list[str]]:
    documents = {
        item["doc_name"]
        for item in store.metadata
    }

    return {"documents": sorted(documents)}