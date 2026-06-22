from pathlib import Path
import faiss
import numpy as np

EMBEDDINGS_PATH = Path("data/embeddings/chunk_embeddings.npy")
INDEX_DIR = Path("data/vector_store")
INDEX_DIR.mkdir(parents=True, exist_ok=True)

INDEX_PATH = INDEX_DIR / "sec_filings.index"


def main():
    embeddings = np.load(EMBEDDINGS_PATH).astype("float32")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    print(f"Loaded embeddings: {embeddings.shape}")
    print(f"FAISS index contains {index.ntotal} vectors.")
    print(f"Saved index to {INDEX_PATH}")


if __name__ == "__main__":
    main()