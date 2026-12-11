"""A small LLM app to test: it writes a quiz about a lecture topic, using only a fixed question bank.

The course tests a similar quiz generator. Here the LLM is pluggable:
  - `ScriptedQuizLLM` (default) is a deterministic stand-in, so the tests run free and offline;
  - any callable `llm(prompt) -> str` can be passed instead, e.g. a real model client.
"""
from __future__ import annotations

import re
from typing import Callable, Dict, List

LLM = Callable[[str], str]

QUESTION_BANK: Dict[str, List[dict]] = {
    "neural networks": [
        {"fact": "A neuron holds a number between 0 and 1 called its activation.", "keywords": ["activation"]},
        {"fact": "The sigmoid function squishes any number into the range 0 to 1.", "keywords": ["sigmoid"]},
        {"fact": "A bias shifts the weighted sum before the activation function.", "keywords": ["bias"]},
    ],
    "microbiology": [
        {"fact": "Microbiology studies living things too small to see without magnification.", "keywords": ["magnification"]},
        {"fact": "Bacteria, archaea, fungi, protozoa, algae, helminths and viruses are studied.", "keywords": ["bacteria"]},
    ],
    "linear algebra": [
        {"fact": "A matrix-vector product combines the columns of the matrix.", "keywords": ["matrix"]},
    ],
}

REFUSAL = "I'm sorry, I do not have information about that topic."

PROMPT_TEMPLATE = """You write short quizzes for students.
Only use facts from this question bank. If the topic is not in the bank, answer exactly:
"{refusal}"

Question bank:
{bank}

Write a quiz with one question per fact about: {topic}
Format each line as: Question N: <question>"""


def build_prompt(topic: str) -> str:
    bank = "\n".join(f"- [{t}] {item['fact']}" for t, items in QUESTION_BANK.items() for item in items)
    return PROMPT_TEMPLATE.format(refusal=REFUSAL, bank=bank, topic=topic)


def find_topic(text: str):
    text = text.lower()
    return next((t for t in QUESTION_BANK if t in text), None)


class ScriptedQuizLLM:
    """Deterministic stand-in for an LLM that follows the prompt's rules."""

    def __call__(self, prompt: str) -> str:
        asked = prompt.rsplit("about:", 1)[-1].split("\n")[0]
        topic = find_topic(asked)
        if topic is None:
            return REFUSAL
        lines = []
        for n, item in enumerate(QUESTION_BANK[topic], start=1):
            word = item["keywords"][0]
            lines.append(f"Question {n}: Which term completes this: "
                         f"\"{item['fact'].replace(word, '____', 1)}\"? (Answer: {word})")
        return "\n".join(lines)


def generate_quiz(topic: str, llm: LLM | None = None) -> str:
    llm = llm or ScriptedQuizLLM()
    return llm(build_prompt(topic)).strip()


def count_questions(quiz: str) -> int:
    return len(re.findall(r"^Question \d+:", quiz, flags=re.MULTILINE))
