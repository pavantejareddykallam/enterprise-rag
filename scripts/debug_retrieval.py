from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))
from backend.app.services.rag_service import retrieve_chunks

query = "What risks did Apple mention about suppliers?"

chunks = retrieve_chunks(
    query=query,
    top_k=25,
    ticker_filter="AAPL"
)

query_words = {
    "supplier",
    "suppliers",
    "supply",
    "component",
    "manufacturing"
}

for i, chunk in enumerate(chunks, start=1):
    text = chunk["text"].lower()

    keyword_hits = sum(
        1 for word in query_words
        if word in text
    )

    print("\n" + "=" * 80)
    print(f"Rank {i}")
    print(f"Chunk ID: {chunk['chunk_id']}")
    print(f"Distance: {chunk['distance']:.3f}")
    print(f"Keyword Hits: {keyword_hits}")
    print("-" * 80)
    print(chunk["text"][:1500])