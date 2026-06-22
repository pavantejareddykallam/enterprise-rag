from pathlib import Path
import json
import faiss
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"

INDEX_PATH = Path("data/vector_store/sec_filings.index")
METADATA_PATH = Path("data/embeddings/embedding_metadata.json")
CHUNKS_DIR = Path("data/processed/chunks")


def get_embedding(text):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return np.array([response.data[0].embedding], dtype="float32")


def retrieve_chunks(query, top_k=5, ticker_filter=None):
    index = faiss.read_index(str(INDEX_PATH))
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))

    query_embedding = get_embedding(query)

    # Search more chunks than needed, then filter by ticker
    search_k = 50 if ticker_filter else top_k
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
            "text": chunk_text
        })

        if len(results) >= top_k:
            break

    return results

def generate_answer(query, chunks):
    context = "\n\n---\n\n".join(
        [
            f"Source: {chunk['source_file']} | Chunk: {chunk['chunk_id']}\n{chunk['text']}"
            for chunk in chunks
        ]
    )

    prompt = f"""
You are a financial document assistant.

Answer the user's question using only the context below.
If the answer is not in the context, say you do not know.

Question:
{query}

Context:
{context}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": "You answer questions about SEC filings using retrieved context."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content


def main():
    query = input("Ask a question about the SEC filings: ")
    ticker = input("Optional ticker filter, for example AAPL or META. Press Enter to skip: ").strip()

    ticker_filter = ticker.upper() if ticker else None

    chunks = retrieve_chunks(query, top_k=5, ticker_filter=ticker_filter)

    if not chunks:
        print("\nNo matching chunks found.")
        return

    answer = generate_answer(query, chunks)

    print("\nAnswer:\n")
    print(answer)

    print("\nSources:\n")
    for chunk in chunks:
        print(f"- {chunk['source_file']} | {chunk['chunk_id']} | distance={chunk['distance']}")
        
if __name__ == "__main__":
    main()