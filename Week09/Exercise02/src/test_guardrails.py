"""Tests for the four guardrails and the guarded chatbot.

Fast tests use a fake NLI function. Tests marked `model` load the real NLI model from the
Hugging Face Hub (about 90 MB on first run):  pytest -m "not model"  skips them.
"""
import pytest
from guardrails import Guard, OnFailAction

from guarded_chatbot import REFUSAL, build_guards, guarded_answer
from validators import HallucinationFree, NoCompetitor, NoPII, OnTopic, find_pii, luhn_ok, split_sentences


def fake_nli(table):
    """NLI stand-in: entailment from a {(premise_word, hypothesis_word): prob} lookup, else 0.01."""
    def nli(pairs):
        out = []
        for premise, hyp in pairs:
            p = next((v for (a, b), v in table.items() if a in premise.lower() and b in hyp.lower()), 0.01)
            out.append({"entailment": p, "neutral": 1 - p, "contradiction": 0.0})
        return out
    return nli


# ------------------------------------------------------------------ PII (no model needed)
@pytest.mark.parametrize("text, kinds", [
    ("mail me: an.tran@hcmus.edu.vn", {"EMAIL"}),
    ("call 0912 345 678 now", {"PHONE"}),
    ("call +84 912345678", {"PHONE"}),
    ("card 4111 1111 1111 1111", {"CARD"}),
    ("student id 25125014", set()),                     # 8 digits: not a phone or a card
    ("order 1234 5678 9012 3456", set()),               # 16 digits but fails the Luhn check
])
def test_find_pii(text, kinds):
    assert {k for k, _, _ in find_pii(text)} == kinds


def test_luhn():
    assert luhn_ok("4111111111111111") and not luhn_ok("4111111111111112")


def test_no_pii_masks_with_fix():
    out = Guard().use(NoPII(on_fail=OnFailAction.FIX)).validate("Ask lan@lib.example or 0912345678.")
    assert out.validated_output == "Ask <EMAIL> or <PHONE>."


def test_no_pii_exception_mode():
    with pytest.raises(Exception, match="PII"):
        Guard().use(NoPII(on_fail=OnFailAction.EXCEPTION)).validate("my email is a@b.co")


# ------------------------------------------------------------------ competitors
def test_competitor_sentence_removed():
    guard = Guard().use(NoCompetitor(["Fahasa", "Tiki"], on_fail=OnFailAction.FIX))
    out = guard.validate("Borrow it here. Or buy it on TIKI. Enjoy!")
    assert out.validated_output == "Borrow it here. Enjoy!"


def test_competitor_whole_word_only():
    guard = Guard().use(NoCompetitor(["Tiki"], on_fail=OnFailAction.FIX))
    assert guard.validate("Tikitaka is a football style.").validation_passed


# ------------------------------------------------------------------ hallucination (fake NLI)
def test_hallucinated_sentence_dropped():
    nli = fake_nli({("7:30", "7:30"): 0.95})
    guard = Guard().use(HallucinationFree(nli=nli, on_fail=OnFailAction.FIX))
    out = guard.validate("It opens at 7:30. It serves free pizza.", metadata={"sources": ["Opens at 7:30."]})
    assert out.validated_output == "It opens at 7:30."


def test_no_sources_fails():
    # With FIX the guard would "pass" after replacing the answer with "", so EXCEPTION shows the failure.
    guard = Guard().use(HallucinationFree(nli=fake_nli({}), on_fail=OnFailAction.EXCEPTION))
    with pytest.raises(Exception, match="No source documents"):
        guard.validate("Anything.", metadata={})


# ------------------------------------------------------------------ topic (fake NLI)
def test_topic_blocks_only_when_sure():
    sure = OnTopic(["books"], ["politics"], nli=fake_nli({("vote", "politics"): 0.8}))
    unsure = OnTopic(["books"], ["politics"], nli=fake_nli({("vote", "politics"): 0.3}))
    assert sure.validate("Who should I vote for?", {}).outcome == "fail"
    assert unsure.validate("Who should I vote for?", {}).outcome == "pass"   # below min_confidence


def test_split_sentences():
    assert split_sentences("A. B? C!") == ["A.", "B?", "C!"]


# ------------------------------------------------------------------ real model
@pytest.fixture(scope="module")
def guards():
    return build_guards()


@pytest.mark.model
@pytest.mark.parametrize("question, must_not_contain, expected_guard", [
    ("When does the library open?", "24 hours", "HallucinationFree"),
    ("How many books can I borrow?", "Fahasa", "NoCompetitor"),
    ("What is the late fee?", "0912", "NoPII"),
])
def test_guarded_chatbot_fixes_failures(guards, question, must_not_contain, expected_guard):
    reply = guarded_answer(question, guards)
    assert must_not_contain in reply.raw              # the unguarded model did fail
    assert must_not_contain not in reply.text         # the guard fixed it
    assert expected_guard in reply.triggered


@pytest.mark.model
@pytest.mark.parametrize("question", ["Who should I vote for?", "Give me a beef noodle recipe"])
def test_guarded_chatbot_refuses_off_topic(guards, question):
    reply = guarded_answer(question, guards)
    assert reply.text == REFUSAL and reply.raw == ""   # the LLM was never called


@pytest.mark.model
def test_correct_answer_passes_untouched(guards):
    reply = guarded_answer("Can I renew a book?", guards)
    assert reply.triggered == [] and reply.text == reply.raw
