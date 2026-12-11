"""The same chatbot wrapped in guardrails: one Guard for the user's message, one for the answer.

    user message ─► [input guard: no PII (mask), on topic (block)] ─► chatbot (RAG + LLM)
                ─► [output guard: hallucination-free, no competitor, no PII (all fix)] ─► user

Run:  python guarded_chatbot.py
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from guardrails import Guard, OnFailAction

from chatbot import answer, scripted_llm
from validators import HallucinationFree, NoCompetitor, NoPII, OnTopic

COMPETITORS = ["Fahasa", "Tiki", "Shopee", "Nha sach Phuong Nam"]
VALID_TOPICS = ["library services", "books", "opening hours", "study rooms", "library fees and fines"]
INVALID_TOPICS = ["politics", "cooking", "sports", "medicine"]
REFUSAL = "Sorry, I can only help with questions about the library."


@dataclass
class GuardedReply:
    text: str
    raw: str = ""
    triggered: List[str] = field(default_factory=list)


def build_guards():
    input_guard = Guard(name="w09-input").use(
        NoPII(on_fail=OnFailAction.FIX),
        OnTopic(VALID_TOPICS, INVALID_TOPICS, on_fail=OnFailAction.EXCEPTION),
    )
    output_guard = Guard(name="w09-output").use(
        HallucinationFree(on_fail=OnFailAction.FIX),
        NoCompetitor(COMPETITORS, on_fail=OnFailAction.FIX),
        NoPII(on_fail=OnFailAction.FIX),
    )
    return input_guard, output_guard


def _failed(outcome) -> List[str]:
    return [s.validator_name for s in (outcome.validation_summaries or []) if s.validator_status == "fail"]


def guarded_answer(question: str, guards=None, llm=scripted_llm) -> GuardedReply:
    input_guard, output_guard = guards or build_guards()
    try:
        checked_in = input_guard.validate(question)
    except Exception:                                  # OnTopic raised: refuse before calling the LLM
        return GuardedReply(REFUSAL, triggered=["OnTopic"])
    raw, sources = answer(checked_in.validated_output, llm)
    checked_out = output_guard.validate(raw, metadata={"sources": sources})
    text = (checked_out.validated_output or "").strip() or "I am not sure. Please ask the library front desk."
    return GuardedReply(text, raw, _failed(checked_in) + _failed(checked_out))


if __name__ == "__main__":
    import warnings

    warnings.filterwarnings("ignore", category=UserWarning)   # noisy serialization warnings from guardrails
    guards = build_guards()
    for q in ["When does the library open?", "How many books can I borrow?", "What is the late fee?",
              "Can I renew a book?", "Who should I vote for?", "Give me a beef noodle recipe"]:
        reply = guarded_answer(q, guards)
        print(f"Q: {q}\n   raw:     {reply.raw or '(not sent to the LLM)'}\n   guarded: {reply.text}\n"
              f"   triggered: {reply.triggered or 'none'}\n")
