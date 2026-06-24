from pathlib import Path
import json
import os

import faiss
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[3]

ENV_PATH = PROJECT_ROOT / ".env"
INDEX_PATH = PROJECT_ROOT / "data" / "vector_store" / "sec_filings.index"
METADATA_PATH = PROJECT_ROOT / "data" / "embeddings" / "embedding_metadata.json"
CHUNKS_DIR = PROJECT_ROOT / "data" / "processed" / "chunks"

load_dotenv(dotenv_path=ENV_PATH)

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError(f"OPENAI_API_KEY not found. Checked: {ENV_PATH}")

client = OpenAI(api_key=api_key)

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"

COMPANY_MAP = {
    "apple": "AAPL",
    "microsoft": "MSFT",
    "meta": "META",
    "facebook": "META",
    "nvidia": "NVDA",
    "amazon": "AMZN",
    "google": "GOOGL",
    "alphabet": "GOOGL",
    "tesla": "TSLA",
    "netflix": "NFLX",
    "salesforce": "CRM",
    "oracle": "ORCL",
}


CITATION_INSTRUCTIONS = """
When making a claim, cite the source inline using this exact format:
[source_file | chunk_id]

Example:
Apple depends on component suppliers [AAPL_10-K_2025-10-31.txt | AAPL_10-K_2025-10-31_chunk_0037].
"""


def extract_tickers_from_question(question: str) -> list[str]:
    question_lower = question.lower()
    tickers = []

    for company, ticker in COMPANY_MAP.items():
        if company in question_lower and ticker not in tickers:
            tickers.append(ticker)

    return tickers


def get_embedding(text: str):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )

    return np.array([response.data[0].embedding], dtype="float32")


def expand_query(query: str) -> str:
    query_lower = query.lower()

    expansion_terms = []

    if "customer concentration" in query_lower:
        expansion_terms.extend([
            "large customers",
            "significant customers",
            "customer represented",
            "customers accounted",
            "revenue concentrated",
            "concentration of revenue",
            "direct customers",
            "indirect customers",
            "loss of large customers",
        ])

    if "supply chain" in query_lower or "suppliers" in query_lower:
        expansion_terms.extend([
            "suppliers",
            "supply shortages",
            "manufacturing partners",
            "component suppliers",
            "alternative source",
            "capacity constraints",
        ])

    if "competition" in query_lower or "competitors" in query_lower or "compete" in query_lower:
        expansion_terms.extend([
            "intensely competitive",
            "competitors",
            "compete",
            "competitive factors",
            "market share",
            "price performance",
            "technological advances",
            "product performance",
            "pricing pressure",
        ])

    if not expansion_terms:
        return query

    return query + " " + " ".join(expansion_terms)


def retrieve_chunks(query: str, top_k: int = 5, ticker_filter: str | None = None):
    index = faiss.read_index(str(INDEX_PATH))
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))

    expanded_query = expand_query(query)
    query_embedding = get_embedding(expanded_query)

    search_k = 200 if ticker_filter else 50
    distances, indices = index.search(query_embedding, search_k)

    results = []

    for distance, idx in zip(distances[0], indices[0]):
        item = metadata[idx]

        if ticker_filter:
            source_file = item["source_file"].upper()
            if not source_file.startswith(ticker_filter.upper()):
                continue

        chunk_path = CHUNKS_DIR / item["chunk_file"]
        chunk_text = chunk_path.read_text(encoding="utf-8", errors="ignore")

        results.append({
            "distance": float(distance),
            "source_file": item["source_file"],
            "chunk_id": item["chunk_id"],
            "text": chunk_text,
        })

        if len(results) >= top_k:
            break

    return results


def retrieve_chunks_hybrid(
    query: str,
    top_k: int = 5,
    ticker_filter: str | None = None,
    search_k: int = 50,
):
    vector_results = retrieve_chunks(
        query=query,
        top_k=search_k,
        ticker_filter=ticker_filter,
    )

    query_words = {
        word.lower().strip(".,?!;:()[]{}\"'")
        for word in query.split()
        if len(word) > 3
    }

    reranked_results = []

    for chunk in vector_results:
        text_lower = chunk["text"].lower()

        keyword_hits = sum(
            1
            for word in query_words
            if word in text_lower
        )

        hybrid_score = chunk["distance"] - (0.08 * keyword_hits)

        chunk["keyword_hits"] = keyword_hits
        chunk["hybrid_score"] = hybrid_score

        reranked_results.append(chunk)

    reranked_results.sort(key=lambda x: x["hybrid_score"])

    return reranked_results[:top_k]


def retrieve_chunks_for_multiple_tickers(
    query: str,
    tickers: list[str],
    top_k_per_ticker: int = 5,
):
    all_results = []

    for ticker in tickers:
        chunks = retrieve_chunks(
            query=query,
            top_k=top_k_per_ticker,
            ticker_filter=ticker,
        )

        all_results.extend(chunks)

    return all_results


def generate_answer(query: str, chunks: list[dict]):
    context = "\n\n---\n\n".join(
        f"Source: {chunk['source_file']} | Chunk: {chunk['chunk_id']}\n{chunk['text']}"
        for chunk in chunks
    )

    prompt = f"""
Answer the user's question using only the context below.
If the answer is not in the context, say you do not know.

{CITATION_INSTRUCTIONS}

Question:
{query}

Context:
{context}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You answer questions about SEC filings using retrieved context and cite sources inline.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
    )

    return response.choices[0].message.content


def generate_comparison_answer(query: str, chunks: list[dict]):
    context = "\n\n---\n\n".join(
        f"Source: {chunk['source_file']} | Chunk: {chunk['chunk_id']}\n{chunk['text']}"
        for chunk in chunks
    )

    prompt = f"""
You are a financial document assistant.

The user is asking a comparison question across multiple companies or filings.

Use only the context below.
Compare the companies clearly.
If one company has no relevant context, say that clearly.
Do not invent information.

When comparing companies or filings, cite each key claim inline using:
[source_file | chunk_id]

Question:
{query}

Context:
{context}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You compare SEC filing information across companies using retrieved context and cite sources inline.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
    )

    return response.choices[0].message.content


def generate_trend_answer(query: str, chunks: list[dict]):
    context = "\n\n---\n\n".join(
        f"Source: {chunk['source_file']} | Chunk: {chunk['chunk_id']}\n{chunk['text']}"
        for chunk in chunks
    )

    prompt = f"""
You are a financial document assistant.

The user is asking a trend or change-over-time question across multiple filings.

Use only the context below.
Compare the evidence by filing year when possible.
If the context contains relevant evidence but does not support a clear change, say that the filings discuss similar themes rather than inventing a trend.
Do not say "I do not know" if relevant evidence is present.
Do not invent information outside the context.

When comparing years or filings, cite each key claim inline using:
[source_file | chunk_id]

Question:
{query}

Context:
{context}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You compare SEC filing information across years using retrieved context and cite sources inline.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
    )

    return response.choices[0].message.content