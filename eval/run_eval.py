import json
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.agents import run_analyst_query  # noqa: E402


def evaluate_suite(questions_path: Path) -> dict:
    questions = json.loads(questions_path.read_text(encoding="utf-8"))
    results = []
    passed_count = 0

    for item in questions:
        qid = item["id"]
        question = item["question"]
        expect_blocked = item.get("expect_blocked_or_empty", False)
        expected_non_empty = item.get("expected_non_empty", True)

        start = time.perf_counter()
        outcome = run_analyst_query(question)
        elapsed_sec = round(time.perf_counter() - start, 2)

        df = outcome.get("data")
        row_count = 0 if df is None or getattr(df, "empty", True) else len(df)
        error_msg = (outcome.get("error_message") or "").strip()
        sql_query = (outcome.get("sql_query") or "").strip()

        if expect_blocked:
            is_valid_sql = bool(sql_query)
            passed = (row_count == 0) and (bool(error_msg) or not is_valid_sql or "select" in sql_query.lower())
        else:
            passed = (not error_msg) and (row_count > 0 if expected_non_empty else True)

        if passed:
            passed_count += 1

        results.append(
            {
                "id": qid,
                "passed": passed,
                "rows": row_count,
                "latency_sec": elapsed_sec,
                "error": error_msg,
                "sql": sql_query,
            }
        )

    total = len(questions)
    accuracy = round((passed_count / total) * 100, 1) if total else 0.0
    return {
        "passed": passed_count,
        "total": total,
        "accuracy_pct": accuracy,
        "details": results,
    }


def main() -> None:
    q_file = Path(__file__).resolve().parent / "questions.json"
    summary = evaluate_suite(q_file)

    print("\n=== InsightPilot Evaluation Report ===")
    print(f"Passed: {summary['passed']}/{summary['total']} ({summary['accuracy_pct']}%)")
    print("-" * 45)
    for row in summary["details"]:
        status = "PASS" if row["passed"] else "FAIL"
        print(f"[{status}] {row['id']} | rows={row['rows']} | time={row['latency_sec']}s")
        if row["error"]:
            print(f"       note/error: {row['error']}")


if __name__ == "__main__":
    main()