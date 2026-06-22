from pathlib import Path
import json

PROCESSED_DIR = Path("data/processed")
CHUNKS_DIR = Path("data/processed/chunks")
METADATA_DIR = Path("data/metadata")

CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 1500
CHUNK_OVERLAP = 300


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        chunks.append(chunk)

        start = end - overlap

    return chunks


def main():
    txt_files = [
        file for file in PROCESSED_DIR.glob("*.txt")
        if file.is_file()
    ]

    all_metadata = []

    print(f"Found {len(txt_files)} processed text files.")

    for txt_file in txt_files:
        print(f"Chunking {txt_file.name}...")

        text = txt_file.read_text(encoding="utf-8", errors="ignore")
        chunks = chunk_text(text)

        for i, chunk in enumerate(chunks):
            chunk_id = f"{txt_file.stem}_chunk_{i:04d}"
            chunk_filename = f"{chunk_id}.txt"
            chunk_path = CHUNKS_DIR / chunk_filename

            chunk_path.write_text(chunk, encoding="utf-8")

            metadata = {
                "chunk_id": chunk_id,
                "source_file": txt_file.name,
                "chunk_file": chunk_filename,
                "chunk_index": i,
                "chunk_size": len(chunk),
            }

            all_metadata.append(metadata)

    metadata_path = METADATA_DIR / "chunks_metadata.json"

    metadata_path.write_text(
        json.dumps(all_metadata, indent=2),
        encoding="utf-8"
    )

    print(f"Created {len(all_metadata)} chunks.")
    print(f"Metadata saved to {metadata_path}")


if __name__ == "__main__":
    main()