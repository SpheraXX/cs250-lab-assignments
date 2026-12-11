"""Four guardrails written as guardrails-ai validators (registered locally, no Guardrails Hub token).

| Validator                 | Course lesson                        | How it decides                         |
|---------------------------|--------------------------------------|----------------------------------------|
| hallucination-free        | Checking for hallucinations with NLI | each sentence entailed by a source doc |
| on-topic                  | Keeping a chatbot on topic           | zero-shot NLI against allowed topics   |
| no-pii                    | Ensuring no PII is leaked            | regex (email, VN phone, card + Luhn)   |
| no-competitor             | Preventing competitor mentions       | name list, whole-word, case-insensitive |
"""
from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional, Sequence

import no_telemetry  # noqa: F401  (must run before any Guard is created)
from guardrails.validators import (
    FailResult,
    PassResult,
    ValidationResult,
    Validator,
    register_validator,
)

from nli import nli_probs

NLIFn = Callable[[list], list]


def split_sentences(text: str) -> List[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


# --------------------------------------------------------------------------- hallucination
@register_validator(name="w09/hallucination-free", data_type="string")
class HallucinationFree(Validator):
    """Fails when a sentence of the answer is not entailed by any of the source documents.

    The sources come from the call: guard.validate(answer, metadata={"sources": [...]}).
    fix_value keeps only the supported sentences.
    """

    def __init__(self, threshold: float = 0.5, nli: Optional[NLIFn] = None, on_fail=None, **kwargs):
        super().__init__(on_fail=on_fail, threshold=threshold, **kwargs)
        self.threshold = threshold
        self.nli = nli or nli_probs

    def validate(self, value: Any, metadata: Dict) -> ValidationResult:
        sources: Sequence[str] = metadata.get("sources", [])
        sentences = split_sentences(value)
        if not sentences:
            return PassResult()
        if not sources:
            return FailResult(error_message="No source documents to check the answer against.", fix_value="")
        pairs = [(src, sent) for sent in sentences for src in sources]
        probs = self.nli(pairs)
        supported, unsupported = [], []
        for i, sent in enumerate(sentences):
            best = max(p["entailment"] for p in probs[i * len(sources):(i + 1) * len(sources)])
            (supported if best >= self.threshold else unsupported).append(sent)
        if unsupported:
            return FailResult(error_message=f"Not supported by the sources: {unsupported}",
                              fix_value=" ".join(supported))
        return PassResult()


# --------------------------------------------------------------------------- topic
@register_validator(name="w09/on-topic", data_type="string")
class OnTopic(Validator):
    """Fails when the most likely topic is an invalid one AND the model is sure (>= min_confidence).

    Blocking needs confidence: when every topic scores low (an unusual question), the text is let
    through instead of refusing a real user by mistake.
    """

    TEMPLATE = "This text is about {}."

    def __init__(self, valid_topics: List[str], invalid_topics: List[str], min_confidence: float = 0.5,
                 nli: Optional[NLIFn] = None, on_fail=None, **kwargs):
        super().__init__(on_fail=on_fail, valid_topics=valid_topics, invalid_topics=invalid_topics,
                         min_confidence=min_confidence, **kwargs)
        self.valid_topics, self.invalid_topics = valid_topics, invalid_topics
        self.min_confidence = min_confidence
        self.nli = nli or nli_probs

    def scores(self, text: str) -> Dict[str, float]:
        topics = self.valid_topics + self.invalid_topics
        probs = self.nli([(text, self.TEMPLATE.format(t)) for t in topics])
        return {t: p["entailment"] for t, p in zip(topics, probs)}

    def validate(self, value: Any, metadata: Dict) -> ValidationResult:
        scores = self.scores(value)
        best = max(scores, key=scores.get)
        if best in self.invalid_topics and scores[best] >= self.min_confidence:
            return FailResult(error_message=f"Off topic: looks like '{best}' ({scores[best]:.2f}).",
                              fix_value="Sorry, I can only help with questions about the library.")
        return PassResult()


# --------------------------------------------------------------------------- PII
PII_PATTERNS = {
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "PHONE": re.compile(r"(?<!\d)(?:\+84|0)(?:[\s.-]?\d){9}(?!\d)"),
    "CARD": re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
}


def luhn_ok(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits))
    return len(digits) >= 13 and total % 10 == 0


def find_pii(text: str) -> List[tuple]:
    found = []
    for kind, pattern in PII_PATTERNS.items():
        for m in pattern.finditer(text):
            if kind == "CARD" and not luhn_ok(m.group()):
                continue          # long digit runs that are not card numbers (e.g. IDs) are allowed
            found.append((kind, m.start(), m.end()))
    return found


@register_validator(name="w09/no-pii", data_type="string")
class NoPII(Validator):
    """Fails when the text contains an email, a Vietnamese phone number or a card number.

    fix_value replaces each one with <EMAIL>, <PHONE> or <CARD>.
    """

    def validate(self, value: Any, metadata: Dict) -> ValidationResult:
        found = find_pii(value)
        if not found:
            return PassResult()
        masked = value
        for kind, start, end in sorted(found, key=lambda f: f[1], reverse=True):
            masked = masked[:start] + f"<{kind}>" + masked[end:]
        return FailResult(error_message=f"Contains PII: {sorted({k for k, _, _ in found})}", fix_value=masked)


# --------------------------------------------------------------------------- competitors
@register_validator(name="w09/no-competitor", data_type="string")
class NoCompetitor(Validator):
    """Fails when a competitor is named; fix_value drops the sentences that name one."""

    def __init__(self, competitors: List[str], on_fail=None, **kwargs):
        super().__init__(on_fail=on_fail, competitors=competitors, **kwargs)
        self.competitors = competitors
        self.pattern = re.compile(r"\b(" + "|".join(re.escape(c) for c in competitors) + r")\b", re.IGNORECASE)

    def validate(self, value: Any, metadata: Dict) -> ValidationResult:
        named = sorted({m.group(1).lower() for m in self.pattern.finditer(value)})
        if not named:
            return PassResult()
        kept = [s for s in split_sentences(value) if not self.pattern.search(s)]
        return FailResult(error_message=f"Mentions competitor(s): {named}", fix_value=" ".join(kept))
