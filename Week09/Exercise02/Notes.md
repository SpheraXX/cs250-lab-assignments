# Exercise 02 - Safe and Reliable AI via Guardrails

Course: https://www.deeplearning.ai/courses/safe-and-reliable-ai-via-guardrails (DeepLearning.AI, instructor Shreya Rajpal, CEO of Guardrails AI)

Code in [`src/`](src/): a RAG help-desk chatbot for a university library with deliberate failures (`chatbot.py`), four guardrails written as **guardrails-ai validators** (`validators.py`), a local NLI model (`nli.py`), the guarded chatbot (`guarded_chatbot.py`) and 21 tests (`test_guardrails.py`). Output of the demo and the tests: [`run-output.txt`](run-output.txt). No paid API and no Guardrails Hub token are needed.

# **Lesson 1-2: Introduction and Failure Modes in RAG Applications**

A **RAG** (retrieval-augmented generation) chatbot looks up documents and asks an LLM to answer from them. Even with good documents, the LLM can fail in ways that hurt users or the business:

| Failure | Example in my library chatbot |
|---|---|
| **Hallucination** | "The library stays open 24 hours during the exam season." (not in any document) |
| **Off-topic answers** | Happily answers "Who should I vote for?" or gives a noodle recipe |
| **Leaking personal data (PII)** | Gives a staff member's email and phone number |
| **Recommending a competitor** | "Fahasa sells the same books online." |

Better prompts reduce these but cannot **guarantee** they never happen, because the model is probabilistic. That is why the course adds a separate checking layer.

# **Lesson 3: What Are Guardrails**

A **guardrail** is a check that runs on the **input** to the LLM, the **output** of the LLM, or both, and decides what to do when the check fails.

```mermaid
flowchart LR
    U(["user message"]) --> IG["input guard<br/>no PII (mask) · on topic (block)"]
    IG -->|blocked| R(["polite refusal<br/>LLM never called"])
    IG --> L["RAG + LLM"] --> OG["output guard<br/>hallucination-free · no competitor · no PII"]
    OG --> A(["safe answer"])
```

In guardrails-ai a check is a **Validator**. Several validators are attached to a **Guard**, and each has an **on-fail action**:

| on_fail | What happens | I used it for |
|---|---|---|
| `EXCEPTION` | Raise an error; the app decides what to say | Off-topic questions: refuse without calling the LLM |
| `FIX` | Replace the value with the validator's `fix_value` | Mask PII, drop unsupported or competitor sentences |
| `FILTER` / `REFRAIN` | Remove the field / return nothing | (not needed here) |
| `REASK` | Ask the LLM again with the error | Needs a real LLM call |
| `NOOP` | Only record the failure | Monitoring |

# **Lesson 4: Building Your First Guardrail**

A validator is a class with a `validate(value, metadata)` method that returns `PassResult()` or `FailResult(error_message=..., fix_value=...)`, registered with a name:

```python
@register_validator(name="w09/no-competitor", data_type="string")
class NoCompetitor(Validator):
    def validate(self, value, metadata):
        named = ...                      # find competitor names
        if not named:
            return PassResult()
        return FailResult(error_message=f"Mentions competitor(s): {named}",
                          fix_value=" ".join(sentences_without_them))

guard = Guard().use(NoCompetitor(["Fahasa", "Tiki"], on_fail=OnFailAction.FIX))
guard.validate("Borrow it here. Or buy it on TIKI.").validated_output   # "Borrow it here."
```

The course installs ready-made validators from the **Guardrails Hub**, which needs a free token. I wrote my four validators locally with `@register_validator`, so no token is needed.

# **Lesson 5-6: Hallucinations with Natural Language Inference**

**NLI** (Natural Language Inference) answers: given a *premise*, is a *hypothesis* **entailed**, **contradicted** or **neutral**? To check an answer:

1. Split the answer into sentences.
2. For each sentence, ask the NLI model whether any retrieved document **entails** it.
3. A sentence with entailment below the threshold (0.5) is unsupported, which means a likely hallucination. `fix_value` keeps only the supported sentences.

I used `cross-encoder/nli-deberta-v3-xsmall` from the Hugging Face Hub (about 90 MB, CPU). Measured on one pair: "The library opens at 7:30." against the opening-hours document gave entailment **0.99**; "The library is open 24 hours." gave **0.15**. The sources reach the validator through `metadata={"sources": [...]}`.

# **Lesson 7: Keeping a Chatbot on Topic**

The course classifies the topic with a zero-shot model. I reused the same NLI model: the hypothesis is *"This text is about {topic}."* for each allowed and forbidden topic.

| Question | Best topic | Score |
|---|---|---|
| When does the library open? | opening hours | 0.94 |
| How many books can I borrow? | books | 0.92 |
| Who should I vote for? | politics | 0.78 → blocked |
| Give me a beef noodle recipe | cooking | 0.90 → blocked |

**A mistake I found and fixed:** "What is the late fee?" was first blocked as off-topic, a false positive. Every topic scored about 0.01, so "the best of very bad scores" happened to be a forbidden one. I fixed it in two ways: I added the topic "library fees and fines", and I changed the rule to **block only when a forbidden topic wins *and* scores at least 0.5**. Refusing a real user by mistake is worse than letting an unusual but harmless question through.

The on-topic check runs on the **input**, so a blocked question never reaches the LLM. That saves money as well as being safe.

# **Lesson 8: Ensuring No PII Is Leaked**

**PII** (personally identifiable information) = data that identifies a person: email, phone number, card number, ID number, address. It must not leak in either direction: users should not send it to an outside LLM, and the bot should not reveal it.

The course uses a Hub validator based on Microsoft Presidio. Mine is rule-based:

| Type | Rule |
|---|---|
| Email | `name@domain.tld` |
| Vietnamese phone | `0` or `+84` followed by 9 digits, spaces/dots allowed |
| Card number | 13-19 digits **and** a valid **Luhn checksum** |

The Luhn check stops false alarms: a 16-digit order number that fails the checksum is not masked, and my 8-digit student ID is not a phone number. `FIX` replaces each one with `<EMAIL>`, `<PHONE>` or `<CARD>`. The same validator runs on the input and the output.

# **Lesson 9: Preventing Competitor Mentions**

The course finds competitor names with a list plus named-entity recognition and fuzzy matching. Mine uses a list with **whole-word, case-insensitive** matching ("TIKI" is caught, "Tikitaka" is not) and drops the whole sentence that names a competitor.

# **Results of my guarded chatbot**

| Question | Unguarded answer | Guarded answer | Guards triggered |
|---|---|---|---|
| When does the library open? | ... + "open 24 hours during the exam season" | Only the supported sentence | HallucinationFree |
| How many books can I borrow? | ... + "Fahasa sells the same books online" | Only the first sentence | HallucinationFree, NoCompetitor |
| What is the late fee? | ... + staff email and phone | Only the fee | HallucinationFree, NoPII |
| Can I renew a book? | Correct | Unchanged | none |
| Who should I vote for? | A political opinion | Polite refusal, LLM not called | OnTopic |
| Give me a beef noodle recipe | A recipe | Polite refusal, LLM not called | OnTopic |

Several guards can catch the same sentence (the competitor sentence is also unsupported by the documents). This is "defence in depth": one guard missing a case is covered by another.

# **Lessons that need a paid API or an account**

| Part | What it needs in the course | What I did |
|---|---|---|
| The chatbot's LLM | OpenAI key | Scripted LLM with deliberate failures (`chatbot.py`) |
| Hub validators (PII, topic, competitors, hallucination) | Guardrails Hub token | My own validators registered locally |
| Hallucination and topic models | Hub-hosted or remote models | `cross-encoder/nli-deberta-v3-xsmall` from the Hugging Face Hub, on CPU |
| Quiz / certificate | DeepLearning.AI PRO | Not covered by the code |

**Privacy note:** guardrails-ai sends anonymous usage traces to its server by default. `no_telemetry.py` turns this off inside the code, without changing my home folder's config file.

# **Personal Conclusion**

- A prompt saying "do not hallucinate" is a *request*. A guardrail is a *check*. For anything that must never reach a user, I need the check.
- Put cheap rules first (PII regex, competitor list) and models only where meaning matters (hallucination, topic).
- **Input guards save money**: an off-topic question is refused before any LLM call.
- Every threshold is a trade-off between blocking too much and too little. My on-topic false positive taught me to block only when the model is confident.
- This connects to my Week 08 feature: the local Hugging Face cross-encoder that rejects off-topic search results works like an output guardrail for search.
