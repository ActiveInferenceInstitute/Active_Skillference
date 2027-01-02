"""passingPercent must be a real int, matching the content export contract."""

from __future__ import annotations

from src.curriculum.alignment import _validate_quiz


def test_bool_passing_percent_is_not_an_integer() -> None:
    issues: list = []
    _validate_quiz(
        "q",
        {
            "passingPercent": True,
            "numQuestions": 1,
            "questions": [
                {"question": "Q", "answers": [{"answer": "A", "isCorrect": True}]}
            ],
        },
        issues,
    )
    assert "quiz-passing-percent" in {issue.code for issue in issues}
