from pathlib import Path

CHUNKS_DIR = Path("data/processed/chunks")

search_terms = [
    "customer concentration",
    "major customer",
    "large customer",
    "customer accounted",
    "customers accounted",
    "customer represented",
    "customers represented",
    "concentration of revenue",
    "revenue concentration",
    "significant customer",
]

for file in CHUNKS_DIR.glob("NVDA*.txt"):
    text = file.read_text(encoding="utf-8", errors="ignore")
    text_lower = text.lower()

    for term in search_terms:
        if term in text_lower:
            print("=" * 80)
            print(file.name)
            print(f"Matched term: {term}")
            print("-" * 80)

            index = text_lower.find(term)
            start = max(0, index - 400)
            end = min(len(text), index + 800)

            print(text[start:end])
            print()
            break