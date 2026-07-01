import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.upload import router as upload_router
from app.api.upload import store
from app.storage.faiss_store import FaissStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="DocMind API")


@app.on_event("startup")
def load_store() -> None:
    global store

    storage_dir = Path("app/storage")

    store = FaissStore.load(storage_dir)

    logger.info(
        "Loaded %s document chunks from disk",
        len(store.metadata),
    )


app.include_router(upload_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}