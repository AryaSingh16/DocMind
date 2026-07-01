from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class Source(BaseModel):
    doc_name: str
    page: int
    text: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]