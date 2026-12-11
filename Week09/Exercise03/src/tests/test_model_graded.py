"""Model-graded evals: slower and (with a real grader) paid, so CI runs them only before a release.

Run them with:  pytest -m release
"""
import pytest

from evals import KeywordGrader, grade_with_model
from quiz_app import generate_quiz

pytestmark = pytest.mark.release


@pytest.mark.parametrize("topic", ["neural networks", "microbiology", "linear algebra"])
def test_grader_accepts_on_topic_quiz(topic):
    assert grade_with_model(topic, generate_quiz(topic), KeywordGrader())


def test_grader_rejects_off_topic_quiz():
    off_topic = generate_quiz("microbiology")
    assert not grade_with_model("neural networks", off_topic, KeywordGrader())


@pytest.mark.parametrize("answer, expected", [("Y", True), ("Yes.", True), (" y ", True), ("N", False), ("No", False)])
def test_grader_answer_parsing(answer, expected):
    assert grade_with_model("t", "Question 1: q", lambda prompt: answer) is expected
