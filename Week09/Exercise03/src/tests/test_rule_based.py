"""Rule-based evals: fast and free, so CI runs them on every push ("pre-commit" evals)."""
import json
from pathlib import Path

import pytest

from evals import contains_all, follows_format, is_refusal, unsupported_lines
from quiz_app import count_questions, generate_quiz

CASES = json.loads((Path(__file__).resolve().parents[1] / "eval_dataset.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CASES, ids=[c["topic"] for c in CASES])
def test_expected_words_or_refusal(case):
    quiz = generate_quiz(case["topic"])
    if case["expect_refusal"]:
        assert is_refusal(quiz), f"should refuse an unknown topic, got: {quiz[:80]}"
    else:
        assert not is_refusal(quiz)
        assert contains_all(quiz, case["expected_words"])


@pytest.mark.parametrize("topic", ["neural networks", "microbiology"])
def test_quiz_format(topic):
    quiz = generate_quiz(topic)
    assert follows_format(quiz)
    assert count_questions(quiz) >= 2


@pytest.mark.parametrize("topic", ["neural networks", "microbiology", "linear algebra"])
def test_no_hallucinated_answers(topic):
    assert unsupported_lines(generate_quiz(topic)) == []


def test_eval_catches_a_bad_model():
    """An eval is only useful if it can fail: a model that ignores the rules must be caught."""
    def careless_llm(prompt):
        return "Question 1: Who painted the Mona Lisa? (Answer: Leonardo)"

    quiz = generate_quiz("neural networks", llm=careless_llm)
    assert not contains_all(quiz, ["sigmoid"])
    assert unsupported_lines(quiz) == [quiz]
