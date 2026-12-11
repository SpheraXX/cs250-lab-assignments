"""Evaluation helpers, from cheap and exact to expensive and fuzzy.

1. Rule-based evals: plain Python checks (keywords, refusal, format). Fast, free, exact.
2. Model-graded evals: a second "grader" model answers a yes/no question about the output,
   for things rules cannot check (tone, relevance, whether facts are supported).
3. Hallucination check: every quiz line must be backed by a fact in the question bank.
"""
from __future__ import annotations

import re
from typing import Callable, Iterable

from quiz_app import QUESTION_BANK, REFUSAL

Grader = Callable[[str], str]


# ------------------------------------------------------------------ 1. rule-based
def contains_all(output: str, words: Iterable[str]) -> bool:
    low = output.lower()
    return all(w.lower() in low for w in words)


def is_refusal(output: str) -> bool:
    return output.strip() == REFUSAL


def follows_format(output: str) -> bool:
    lines = [line for line in output.splitlines() if line.strip()]
    return bool(lines) and all(re.match(r"^Question \d+: .+", line) for line in lines)


# ------------------------------------------------------------------ 2. model-graded
GRADER_PROMPT = """You are grading a quiz written for students.
Topic: {topic}
Quiz:
{quiz}

Does every question in the quiz belong to the topic? Answer with one letter: Y or N."""


def grade_with_model(topic: str, quiz: str, grader: Grader) -> bool:
    """True when the grader says Y. Only the first letter counts, so 'Yes.' is also Y."""
    answer = grader(GRADER_PROMPT.format(topic=topic, quiz=quiz)).strip().upper()
    return answer.startswith("Y")


class KeywordGrader:
    """Free stand-in for a grader LLM: answers Y when every question mentions a keyword of the topic.

    In the course a real LLM is the grader; the test code does not change when one is passed in.
    """

    def __call__(self, prompt: str) -> str:
        topic = re.search(r"Topic: (.+)", prompt).group(1).strip().lower()
        quiz = prompt.split("Quiz:\n", 1)[1].split("\n\nDoes every", 1)[0]
        words = {kw for item in QUESTION_BANK.get(topic, []) for kw in item["keywords"]}
        questions = [line for line in quiz.splitlines() if line.startswith("Question")]
        ok = bool(questions) and all(any(w in q.lower() for w in words) for q in questions)
        return "Y" if ok else "N"


# ------------------------------------------------------------------ 3. hallucination check
def unsupported_lines(quiz: str) -> list[str]:
    """Quiz lines whose answer is not a keyword of any fact in the bank (likely made up)."""
    known = {kw for items in QUESTION_BANK.values() for item in items for kw in item["keywords"]}
    bad = []
    for line in quiz.splitlines():
        m = re.search(r"\(Answer: (.+?)\)", line)
        if line.startswith("Question") and (not m or m.group(1).lower() not in known):
            bad.append(line)
    return bad
