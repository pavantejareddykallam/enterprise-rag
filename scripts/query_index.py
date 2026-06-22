from pathlib import Path
import json
import faiss
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = "text-embedding-3-small"

INDEX_PATH = Path("data/vector_store/sec_filings.index")
METADATA_PATH = Path("data/embeddings/embedding_metadata.json")
CHUNKS_DIR = Path("data/processed/chunks")

client = OpenAI()


def get_embedding(text):
    response = client.embeddings.create(
        model=MODEL,
        input=text
    )
    return np.array([response.data[0].embedding], dtype="float32")


def search(query, top_k=5):
    index = faiss.read_index(str(INDEX_PATH))
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))

    query_embedding = get_embedding(query)

    distances, indices = index.search(query_embedding, top_k)

    results = []

    for distance, idx in zip(distances[0], indices[0]):
        item = metadata[idx]
        chunk_path = CHUNKS_DIR / item["chunk_file"]
        chunk_text = chunk_path.read_text(encoding="utf-8", errors="ignore")

        results.append({
            "distance": float(distance),
            "metadata": item,
            "text": chunk_text
        })

    return results


def main():
    query = input("Ask a question about the SEC filings: ")

    results = search(query)

    print("\nTop relevant chunks:\n")

    for i, result in enumerate(results, start=1):
        print("=" * 80)
        print(f"Result {i}")
        print(f"Distance: {result['distance']}")
        print(f"Source: {result['metadata']['source_file']}")
        print(f"Chunk ID: {result['metadata']['chunk_id']}")
        print("-" * 80)
        print(result["text"][:1500])
        print()


if __name__ == "__main__":
    main()