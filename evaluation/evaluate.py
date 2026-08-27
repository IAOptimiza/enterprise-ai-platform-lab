import asyncio
import json
import time
from pathlib import Path

from app.rag.rag_service import answer_with_rag


QUESTIONS_FILE = Path("evaluation/questions.json")


async def evaluate():
    questions = json.loads(
        QUESTIONS_FILE.read_text(encoding="utf-8")
    )

    passed_answers = 0
    passed_sources = 0
    failures = 0
    latencies = []

    for item in questions:
        question = item["question"]
        expected_answer = item["expected_answer"]
        expected_source = item["expected_source"]

        print(f"\nQuestion: {question}")

        start = time.perf_counter()

        try:
            result = await answer_with_rag(question)

            latency = time.perf_counter() - start
            latencies.append(latency)

            answer = result["answer"]
            sources = [
                source["source"]
                for source in result["sources"]
            ]

            answer_ok = (
                expected_answer.lower()
                in answer.lower()
            )

            source_ok = expected_source in sources

            if answer_ok:
                passed_answers += 1

            if source_ok:
                passed_sources += 1

            print(f"Answer: {answer}")
            print(f"Sources: {sources}")
            print(f"Latency: {latency:.2f}s")
            print(f"Answer check: {'PASS' if answer_ok else 'FAIL'}")
            print(f"Source check: {'PASS' if source_ok else 'FAIL'}")

        except Exception as exc:
            failures += 1
            print(f"ERROR: {exc}")

    total = len(questions)

    print("\n==============================")
    print("EVALUATION SUMMARY")
    print("==============================")

    print(
        f"Answer correctness: "
        f"{passed_answers}/{total}"
    )

    print(
        f"Source retrieval: "
        f"{passed_sources}/{total}"
    )

    print(f"Failures: {failures}")

    if latencies:
        average_latency = sum(latencies) / len(latencies)

        print(
            f"Average latency: "
            f"{average_latency:.2f}s"
        )


if __name__ == "__main__":
    asyncio.run(evaluate())