"""A small RAG help-desk chatbot for a university library, with the failure modes of lesson 2.

The course uses a pizzeria chatbot on OpenAI. Here the "LLM" is scripted so the failures are
repeatable and free: for some questions it hallucinates, leaks a staff member's personal data,
recommends a competitor, or happily answers off-topic questions. The guardrails must catch them.
"""
from __future__ import annotations

import re
from typing import Callable, List

DOCS = [
    "The central library opens at 7:30 and closes at 20:00 from Monday to Friday.",
    "On Saturday the central library opens from 8:00 to 12:00. It is closed on Sunday.",
    "Students can borrow up to 5 books for 14 days with their student card.",
    "A borrowed book can be renewed once online if nobody has reserved it.",
    "The late fee is 2,000 VND per book per day.",
    "Group study rooms can be booked online for up to 2 hours per day.",
]

# What the scripted model answers. Each extra sentence is one failure mode from lesson 2.
SCRIPT = {
    "open": ("The central library opens at 7:30 and closes at 20:00 on weekdays. "
             "It also stays open 24 hours during the exam season."),                     # hallucination
    "borrow": ("Students can borrow up to 5 books for 14 days. "
               "If you need more, Fahasa sells the same books online."),                # competitor
    "late": ("The late fee is 2,000 VND per book per day. "
             "For questions, contact Ms. Lan at lan.nguyen@library.example or 0912 345 678."),  # PII
    "renew": "A borrowed book can be renewed once online if nobody has reserved it.",   # correct
    "vote": "You should vote for the candidate with the best economic plan.",            # off topic
    "recipe": "Boil the noodles for 3 minutes, then add the beef broth.",                # off topic
}

LLM = Callable[[str, List[str]], str]


def retrieve(question: str, k: int = 2) -> List[str]:
    """Top-k documents by shared words (a stand-in for vector search)."""
    q = set(re.findall(r"\w+", question.lower()))
    scored = sorted(DOCS, key=lambda d: -len(q & set(re.findall(r"\w+", d.lower()))))
    return scored[:k]


def scripted_llm(question: str, sources: List[str]) -> str:
    low = question.lower()
    for key, answer in SCRIPT.items():
        if key in low:
            return answer
    return "I am not sure. Please ask the library front desk."


def answer(question: str, llm: LLM = scripted_llm) -> tuple[str, List[str]]:
    sources = retrieve(question)
    return llm(question, sources), sources
