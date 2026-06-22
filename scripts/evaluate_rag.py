from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

import json
import time

from backend.app.services.rag_service import retrieve_chunks, generate_answer

EVAL_PATH = Path("data/metadata/evaluation_questions.json")
OUTPUT_PATH = Path("data/metadata/evaluation_results.json")


def main():
    questions = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    results = []

    for item in questions:
        question = item["question"]
        ticker = item["ticker"]

        print(f"Evaluating: {question}")

        start_time = time.time()

        chunks = retrieve_chunks(
            query=question,
            top_k=5,
            ticker_filter=ticker
        )

        retrieval_time = time.time() - start_time

        answer = generate_answer(question, chunks)

        sources = [
                    {
                        "source_file": chunk["source_file"],
                        "chunk_id": chunk["chunk_id"],
                        "distance": chunk["distance"],
                        "text_preview": chunk["text"][:500]
                    }
                    for chunk in chunks
                ]

        results.append({
            "question": question,
            "ticker": ticker,
            "answer_failed": (
                "i do not know" in answer.lower()
            ),
            "retrieval_time_seconds": retrieval_time,
            "num_sources": len(sources),
            "answer": answer,
            "sources": sources
        })

    OUTPUT_PATH.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8"
    )

    print(f"Saved evaluation results to {OUTPUT_PATH}")

    failed = sum(
        1
        for result in results
        if result["answer_failed"]
    )

    passed = len(results) - failed

    print()
    print("=" * 60)
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Accuracy: {passed / len(results):.1%}")

if __name__ == "__main__":
    main()