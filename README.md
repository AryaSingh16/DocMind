# DocMind

**Ask your documents anything — entirely offline, entirely private.**

![Python](https://img.shields.io/badge/Python-3.10-yellow)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-teal)
![Next.js](https://img.shields.io/badge/Next.js-App%20Router-orange)
![Docker](https://img.shields.io/badge/Docker-CPU--Only-blue)
![Local First](https://img.shields.io/badge/Local--First-100%25-green)


---

## Problem Statement

Most useful documents — internal reports, legal contracts, medical notes, research drafts, personal files — can't be handed to a cloud LLM. Privacy policy, compliance requirements, and API cost all get in the way. As a result, people either avoid using AI on their most sensitive material, or use it anyway and accept the risk.

DocMind exists to remove that trade-off. It's a Retrieval-Augmented Generation (RAG) system where every stage — parsing, embedding, vector search, and answer generation — runs locally on CPU. Nothing leaves the machine.

## Why This Project Exists

Most RAG tutorials stop at "call OpenAI's API with retrieved context." That's a fine demo, but it doesn't solve the actual problem for anyone who can't send data to a third party in the first place. DocMind was built to answer a narrower, harder question: **how far can a fully local, CPU-only stack actually go for grounded document Q&A?**

## What Sets DocMind Apart

1. **Local-First by Design**. Keeps the entire RAG pipeline on-device — parsing, embeddings, vector search, and answer generation all run locally on CPU. No API keys, cloud services, or external dependencies are required, making it suitable for privacy-sensitive documents and offline workflows.

2. **Reliability Over Demo Simplicity**. Project includes practical safeguards expected in real applications: strict file validation, structured error handling, retrieval thresholding, source attribution, automated tests, and reproducible Docker-based deployment. The goal is to build a maintainable system rather than a one-off proof of concept.

3. **Transparent, tuned retrieval — not a black box.** Similarity threshold, top-k, and index type are explicit, documented, and justified below, rather than left as unexplained magic numbers.

## Features

- PDF and TXT upload with strict file validation
- Local text extraction via PyMuPDF
- Local embedding generation (MiniLM, 384-dim, normalized)
- FAISS `IndexFlatIP` vector search (exact cosine similarity)
- Threshold-filtered, top-k grounded retrieval
- Local answer generation with source citations (FLAN-T5-small)
- Structured error handling across upload and query paths
- Automated test suite — 24 tests passing via pytest + GitHub Actions CI
- CPU-only Docker deployment (`python:3.10-slim`)

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend | FastAPI, Uvicorn, Pydantic | API server, request/response validation |
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS | Upload & chat interface |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 | 384-dim normalized text embeddings |
| Vector Index | FAISS `IndexFlatIP` | Exact cosine-similarity search |
| Generator | google/flan-t5-small | Local, CPU-based answer synthesis |
| Document Parsing | PyMuPDF | PDF text extraction |
| Testing | pytest, GitHub Actions | 24 tests, CI on every push |
| Deployment | Docker, `python:3.10-slim` | Reproducible CPU-only runtime |

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend — Next.js App Router"]
        UI[Upload & Chat UI]
    end

    subgraph API["Backend — FastAPI"]
        Val[File Validation]
        Parse[PyMuPDF Parser]
        Chunk[Text Chunker]
        Emb[MiniLM Embedding Service]
        Idx[(FAISS IndexFlatIP)]
        Ret[Threshold + Top-K Retriever]
        Gen[FLAN-T5-small Generator]
    end

    UI -->|Upload doc| Val --> Parse --> Chunk --> Emb --> Idx
    UI -->|Ask question| Emb2[Query Embedding] --> Ret
    Ret --> Idx
    Idx --> Ret --> Gen --> UI
```

## End-to-End Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend (Next.js)
    participant B as Backend (FastAPI)
    participant V as FAISS Index
    participant G as FLAN-T5-small

    U->>F: Upload PDF/TXT
    F->>B: POST /upload
    B->>B: Validate file type & size
    B->>B: Extract text (PyMuPDF)
    B->>B: Chunk text
    B->>B: Embed chunks (MiniLM, normalized)
    B->>V: Insert vectors
    U->>F: Ask question
    F->>B: POST /query
    B->>B: Embed query (MiniLM)
    B->>V: Cosine similarity search (top-k=5)
    V-->>B: Candidate chunks + scores
    B->>B: Filter by threshold (0.35)
    B->>G: Generate answer from filtered context
    G-->>B: Answer text
    B-->>F: Answer + source citations
    F-->>U: Display grounded response
```

## Retrieval Pipeline

1. **Ingestion** — Uploaded file is validated, then text is extracted with PyMuPDF.
2. **Chunking** — Extracted text is split into chunks sized to balance embedding quality and context length.
3. **Embedding** — Each chunk is encoded into a 384-dimensional, L2-normalized vector using MiniLM.
4. **Indexing** — Vectors are added to a FAISS `IndexFlatIP` store.
5. **Query Embedding** — The user's question is embedded with the same model.
6. **Similarity Search** — The index returns the **top-5** nearest chunks by inner product (equivalent to cosine similarity, since vectors are normalized).
7. **Threshold Filtering** — Results with a similarity score below **0.35** are discarded before being passed to the generator.
8. **Answer Generation** — The filtered chunks and the user query are passed to FLAN-T5-small. The API returns both the generated answer and the retrieved source chunks used as context.

## Design Decisions

**Why MiniLM-L6-v2?** It gives a strong accuracy-to-speed ratio on CPU. At 384 dimensions it keeps the FAISS index small and search fast, which matters when there's no GPU to fall back on.

**Why FAISS `IndexFlatIP`?** It performs exact (non-approximate) nearest-neighbor search — no recall loss from approximation, which is appropriate at the document scale DocMind targets. `IP` (inner product) is used deliberately, not `L2`.

**Why cosine similarity?** Cosine similarity measures semantic direction rather than magnitude, which is more robust for sentence embeddings. Because MiniLM outputs are L2-normalized before insertion, inner product and cosine similarity become mathematically equivalent — so `IndexFlatIP` gives cosine similarity without extra runtime cost.

**Why threshold = 0.35?** The threshold was tuned experimentally on sample documents used during development. It aims to balance recall and precision: low enough to retain relevant paraphrases, high enough to reduce weak semantic matches. Different datasets may benefit from different values. It is a tunable constant, not a hard architectural limit — see [Similarity Threshold & Top-K](#similarity-threshold--top-k) below.

**Why top-k = 5?** Five chunks provide enough context diversity for the generator to synthesize an answer without exceeding FLAN-T5-small's effective context handling, which degrades with excessive or noisy input.

**Why FLAN-T5-small?** It is lightweight, instruction-tuned, and easy to run on commodity hardware without requiring GPUs or external APIs. The project prioritizes local execution and reproducibility over state-of-the-art generation quality.

## Similarity Threshold & Top-K

| Parameter | Value | Notes |
|---|---|---|
| Similarity threshold | `0.35` | Chunks scoring below this are excluded from generation context |
| Top-K retrieved | `5` | Candidates considered before threshold filtering |
| Similarity metric | Cosine (via normalized inner product) | Exact, not approximate |

These are configurable constants in the backend retrieval service. Lowering the threshold increases recall (more context, more noise); raising it increases precision but can return empty context for sparse or narrow document sets.

## Hallucination Prevention Strategy

DocMind reduces (but does not eliminate) hallucination through:

- **Grounded-only generation** — the generator is prompted using only retrieved document chunks, reducing reliance on parametric knowledge outside the uploaded files.
- **Threshold filtering** — chunks below 0.35 similarity are excluded, reducing irrelevant context that can lead to fabricated connections.
- **Source citations** — every answer returns the chunk(s) it was generated from, so claims are traceable and human-verifiable.
- **No retrieved context → explicit "no answer" behavior**, rather than letting the model guess from parametric knowledge alone.

This is a mitigation strategy, not a guarantee — FLAN-T5-small can still produce imprecise or partially unsupported answers, particularly when retrieved context is marginal or ambiguous.

## Trade-offs & Limitations

- **FLAN-T5-small answer quality** is modest compared to larger modern language models, but it enables fully local, CPU-only inference without external dependencies.
- **CPU-only inference** is slower than GPU-backed pipelines, especially during ingestion of large documents.
- **Single-user/local design** — no multi-tenancy, no authentication layer currently implemented.
- **Retrieval quality is chunking- and threshold-dependent** — poor chunking or an unsuitable threshold for a given document type can degrade results.
- **Exact search (`IndexFlatIP`)** doesn't scale as gracefully as approximate indexes for very large document collections.

## File Validation Matrix

| File Type | Extension | Validation Applied | On Failure |
|---|---|---|---|
| PDF | `.pdf` | Parsed via PyMuPDF; rejected if corrupt/unreadable | 4xx error returned |
| Plain Text | `.txt` | UTF-8 decoding validated | 4xx error returned |
| Other | any other extension | Rejected outright | 4xx error returned |

## Local Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000`.

## Docker Setup

```bash
docker build -t docmind-backend ./backend
docker run -p 8000:8000 docmind-backend
```

Base image: `python:3.10-slim`. CPU-only — no GPU runtime configuration is included or required.

## Testing

```bash
cd backend
pytest
```

Current status: **24 tests passing**, covering file validation, chunking, embedding, retrieval filtering, and error handling. Tests run automatically in CI via GitHub Actions on every push.

## Future Improvements

- Retrieval tuning beyond static threshold/top-k (adaptive filtering)
- Automatic FAISS index persistence and reload on startup
- Support for stronger local generation models
- Streaming responses from the generator
- Authentication and multi-user support
- Multi-document management and collection-level querying

## License

MIT License.

---

## Author

Built by **Arya Singh** as a hands-on exploration of local Retrieval-Augmented Generation (RAG), with a focus on privacy, reliability, and practical software engineering principles.

*"Good software isn't just about making things work—it's about understanding the trade-offs behind every design decision."*