from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.app.services.rag_service import (
    retrieve_chunks,
    retrieve_chunks_for_multiple_tickers,
    generate_answer,
    generate_comparison_answer,
    generate_trend_answer,
    extract_tickers_from_question,
)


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


class CompareRequest(BaseModel):
    question: str
    tickers: list[str]


def is_trend_question(question: str) -> bool:
    question_lower = question.lower()

    return any(
        phrase in question_lower
        for phrase in [
            "changed",
            "change",
            "between",
            "from",
            "over time",
            "trend",
            "compared to",
        ]
    )


@app.get("/")
def root():
    return {"message": "Enterprise RAG API is running"}


@app.post("/ask")
def ask_question(request: AskRequest):
    detected_tickers = extract_tickers_from_question(request.question)

    if len(detected_tickers) >= 2:
        chunks = retrieve_chunks_for_multiple_tickers(
            query=request.question,
            tickers=detected_tickers,
            top_k_per_ticker=5,
        )

        if not chunks:
            return {
                "question": request.question,
                "ticker": request.ticker,
                "detected_tickers": detected_tickers,
                "answer": "No relevant chunks found.",
                "sources": [],
            }

        answer = generate_comparison_answer(request.question, chunks)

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
            "detected_tickers": detected_tickers,
            "answer": answer,
            "sources": sources,
        }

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

    if is_trend_question(request.question):
        answer = generate_trend_answer(request.question, chunks)
    else:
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
        "detected_tickers": detected_tickers,
        "answer": answer,
        "sources": sources,
    }


@app.post("/compare")
def compare_companies(request: CompareRequest):
    chunks = retrieve_chunks_for_multiple_tickers(
        query=request.question,
        tickers=request.tickers,
        top_k_per_ticker=5,
    )

    if not chunks:
        return {
            "question": request.question,
            "tickers": request.tickers,
            "answer": "No relevant chunks found.",
            "sources": [],
        }

    answer = generate_comparison_answer(request.question, chunks)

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
        "tickers": request.tickers,
        "answer": answer,
        "sources": sources,
    }