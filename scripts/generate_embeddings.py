from pathlib import Path
import json
import time
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

CHUNKS_DIR = Path("data/processed/chunks")
METADATA_PATH = Path("data/metadata/chunks_metadata.json")
EMBEDDINGS_DIR = Path("data/embeddings")
EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)

MODEL = "text-embedding-3-small"


client = OpenAI()


def get_embedding(text):
    response = client.embeddings.create(
        model=MODEL,
        input=text
    )
    return response.data[0].embedding


def main():
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))

    embeddings = []

    print(f"Generating embeddings for {len(metadata)} chunks...")

    for i, item in enumerate(metadata):
        chunk_path = CHUNKS_DIR / item["chunk_file"]
        text = chunk_path.read_text(encoding="utf-8", errors="ignore")

        print(f"{i + 1}/{len(metadata)}: {item['chunk_id']}")

        embedding = get_embedding(text)

        embeddings.append(embedding)

        time.sleep(0.1)

    embeddings_array = np.array(embeddings, dtype="float32")

    np.save(EMBEDDINGS_DIR / "chunk_embeddings.npy", embeddings_array)

    (EMBEDDINGS_DIR / "embedding_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8"
    )

    print("Done.")
    print(f"Embeddings shape: {embeddings_array.shape}")
    print("Saved to data/embeddings/")


if __name__ == "__main__":
    main()