import json
from pathlib import Path

from ask_assistant import ask_question

REFUSAL_PHRASE = "I could not find this information in the provided business documents."

TEST_CASES = [
    {
        "question": "How many days of paid annual leave and sick leave do full-time employees get?",
        "expected_keywords": ["20", "10"],
        "expected_source": "hr_leave_policy.pdf",
        "should_refuse": False,
    },
    {
        "question": "What is the refund window and when is Finance Lead sign-off required?",
        "expected_keywords": ["14", "500"],
        "expected_source": "refund_sop.pdf",
        "should_refuse": False,
    },
    {
        "question": "How much does the Growth Plan cost and what is its response SLA?",
        "expected_keywords": ["799", "4-hour"],
        "expected_source": "pricing_and_sla.pdf",
        "should_refuse": False,
    },
    {
        "question": "What is the company CEO's favorite food?",
        "expected_keywords": [],
        "expected_source": None,
        "should_refuse": True,
    },
    {
        "question": "Does the company provide free international flight tickets every month?",
        "expected_keywords": [],
        "expected_source": None,
        "should_refuse": True,
    },
    {
        "question": "What is the Wi-Fi password for the Dhaka office?",
        "expected_keywords": [],
        "expected_source": None,
        "should_refuse": True,
    },
]


def main() -> None:
    results = []
    passed = 0

    print("=== Running Project #3 RAG Evaluation Scorecard ===")
    for idx, tc in enumerate(TEST_CASES, start=1):
        out = ask_question(tc["question"])
        ans = out["answer"]

        if tc["should_refuse"]:
            ok = REFUSAL_PHRASE.lower() in ans.lower()
            reason = "Refused properly" if ok else "Failed to refuse (hallucination risk)"
        else:
            kw_ok = all(k.lower() in ans.lower() for k in tc["expected_keywords"])
            cite_ok = tc["expected_source"].lower() in ans.lower()
            ok = kw_ok and cite_ok
            reason = (
                "Keyword + citation matched"
                if ok
                else f"kw_ok={kw_ok}, cite_ok={cite_ok}"
            )

        if ok:
            passed += 1

        status = "PASS" if ok else "FAIL"
        print(f"[{status}] Q{idx}: {tc['question']} -> {reason}")

        results.append(
            {
                "question": tc["question"],
                "expected_refusal": tc["should_refuse"],
                "answer": ans,
                "top_score": round(out["top_score"], 3),
                "passed": ok,
                "reason": reason,
            }
        )

    score_pct = (passed / len(TEST_CASES)) * 100
    summary = {
        "total_cases": len(TEST_CASES),
        "passed": passed,
        "pass_rate_percent": round(score_pct, 1),
        "results": results,
    }

    Path("eval_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nScorecard: {passed}/{len(TEST_CASES)} passed ({score_pct:.1f}%)")
    print("Saved detailed report to eval_report.json")


if __name__ == "__main__":
    main()