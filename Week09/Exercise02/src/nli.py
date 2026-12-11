"""A small Natural Language Inference (NLI) model from the Hugging Face Hub, run locally.

NLI answers: given a premise, is a hypothesis ENTAILED (supported), a CONTRADICTION, or NEUTRAL?
It powers two guardrails:
  - hallucination: is each sentence of the answer entailed by the retrieved documents?
  - topic: is "This text is about <topic>." entailed by the text? (zero-shot topic check)

Default model: cross-encoder/nli-deberta-v3-xsmall (about 90 MB, CPU). Free, no key.
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Dict, List, Tuple

MODEL = os.getenv("NLI_MODEL", "cross-encoder/nli-deberta-v3-xsmall")


@lru_cache(maxsize=1)
def _load():
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
    labels = {i: name.lower() for i, name in model.config.id2label.items()}
    return tok, model, labels


def nli_probs(pairs: List[Tuple[str, str]]) -> List[Dict[str, float]]:
    """[(premise, hypothesis)] -> [{"entailment": p, "neutral": p, "contradiction": p}]."""
    import torch

    tok, model, labels = _load()
    enc = tok([p for p, _ in pairs], [h for _, h in pairs], padding=True, truncation=True,
              max_length=512, return_tensors="pt")
    with torch.no_grad():
        probs = model(**enc).logits.softmax(-1).tolist()
    return [{labels[i]: round(p, 4) for i, p in enumerate(row)} for row in probs]
