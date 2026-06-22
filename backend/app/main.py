from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.app.services.rag_service import retrieve_chunks, generate_answer


app = FastAPI(title="Enterprise RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str
    ticker: str | None = None


@app.get("/")
def root():
    return {"message": "Enterprise RAG API is running"}


@app.post("/ask")
def ask_question(request: AskRequest):
    chunks = retrieve_chunks(
        query=request.question,
        top_k=10,
        ticker_filter=request.ticker,
    )

    if not chunks:
        return {
            "question": request.question,
            "ticker": request.ticker,
            "answer": "No relevant chunks found.",
            "sources": [],
        }

    answer = generate_answer(request.question, chunks)

    sources = [
        {
            "source_file": chunk["source_file"],
            "chunk_id": chunk["chunk_id"],
            "distance": chunk["distance"],
        }
        for chunk in chunks
    ]

    return {
        "question": request.question,
        "ticker": request.ticker,
        "answer": answer,
        "sources": sources,
    }