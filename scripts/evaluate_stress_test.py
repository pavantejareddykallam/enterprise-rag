from pathlib import Path
import sys
import json
import time

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from backend.app.services.rag_service import (
    retrieve_chunks,
    retrieve_chunks_for_multiple_tickers,
    generate_answer,
    generate_comparison_answer,
    generate_trend_answer,
)


EVAL_PATH = PROJECT_ROOT / "data" / "metadata" / "stress_test_questions.json"
OUTPUT_PATH = PROJECT_ROOT / "data" / "metadata" / "stress_test_results.json"

KEYWORD_PASS_THRESHOLD = 0.5


def score_keywords(answer: str, expected_keywords: list[str]):
    if not expected_keywords:
        return [], None

    answer_lower = answer.lower()

    matched_keywords = [
        keyword
        for keyword in expected_keywords
        if keyword.lower() in answer_lower
    ]

    keyword_score = len(matched_keywords) / len(expected_keywords)

    return matched_keywords, keyword_score


def is_negative_test(expected_keywords: list[str]):
    return any(
        keyword.lower() == "i do not know"
        for keyword in expected_keywords
    )


def main():
    questions = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    results = []

    for item in questions:
        question = item["question"]
        ticker = item.get("ticker")
        tickers = item.get("tickers")
        expected_keywords = item.get("expected_keywords", [])

        print(f"Evaluating: {question}")

        start_time = time.time()

        if tickers:
            chunks = retrieve_chunks_for_multiple_tickers(
                query=question,
                tickers=tickers,
                top_k_per_ticker=5,
            )
            answer = generate_comparison_answer(question, chunks)
        else:
            chunks = retrieve_chunks(
                query=question,
                top_k=10,
                ticker_filter=ticker,
            )
            if "changed" in question.lower() or "between" in question.lower() or "from" in question.lower():
                answer = generate_trend_answer(question, chunks)
            else:
                answer = generate_answer(question, chunks)

        retrieval_time = time.time() - start_time

        matched_keywords, keyword_score = score_keywords(
            answer=answer,
            expected_keywords=expected_keywords,
        )

        answer_lower = answer.lower()

        if is_negative_test(expected_keywords):
            answer_failed = "i do not know" not in answer_lower
        else:
            answer_failed = (
                "i do not know" in answer_lower
                or (
                    keyword_score is not None
                    and keyword_score < KEYWORD_PASS_THRESHOLD
                )
            )

        sources = [
            {
                "source_file": chunk["source_file"],
                "chunk_id": chunk["chunk_id"],
                "distance": chunk["distance"],
                "text_preview": chunk["text"][:500],
            }
            for chunk in chunks
        ]

        results.append({
            "question": question,
            "ticker": ticker,
            "tickers": tickers,
            "expected_keywords": expected_keywords,
            "matched_keywords": matched_keywords,
            "keyword_score": keyword_score,
            "answer_failed": answer_failed,
            "retrieval_time_seconds": retrieval_time,
            "num_sources": len(sources),
            "answer": answer,
            "sources": sources,
        })

    OUTPUT_PATH.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    failed = sum(
        1
        for result in results
        if result["answer_failed"]
    )

    passed = len(results) - failed

    keyword_scores = [
        result["keyword_score"]
        for result in results
        if result["keyword_score"] is not None
    ]

    avg_keyword_score = (
        sum(keyword_scores) / len(keyword_scores)
        if keyword_scores
        else 0
    )

    print(f"\nSaved evaluation results to {OUTPUT_PATH}")

    print()
    print("=" * 60)
    print(f"Total Questions: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Accuracy: {passed / len(results):.1%}")
    print(f"Average Keyword Score: {avg_keyword_score:.1%}")


if __name__ == "__main__":
    main()