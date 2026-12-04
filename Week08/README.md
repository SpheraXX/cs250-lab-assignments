# CS250 - Computational Thinking: Lab 08 Submission

**Class Section:** 25A01  
**Practical Assignment:** Week 08 (Lab 08 - Hugging Face API)  
**Option chosen:** *Alternative*: individual contribution (one product feature) to the group project  
**Student Name:** Nguyen Duc Huy  
**Student ID:** 25125014  
**GitHub Profile:** [SpheraXX](https://github.com/SpheraXX)  
**Group project:** CS252 Group 05, *Lecture Navigation System* (repository `callmelucian/cs252-final-project`, branch `feat/hf-local-reranker`)

---

## 1. Submission Folder Structure

```text
Week08/
├── README.md / README.pdf              # this document (explanation + results + AI usage)
├── Git Commit Log.md / .pdf            # git history of this feature
├── feature-spec-hf-reranker.md         # the design I reviewed before coding (Vietnamese)
└── Exercise01/
    ├── src/
    │   ├── hf_reranker.py              # the feature (repo: backend/app/pipeline/retrieval/)
    │   ├── providers.py                # where the new choice is plugged in
    │   ├── test_hf_reranker.py         # 11 unit tests (repo: backend/tests/unit/)
    │   ├── eval_queries.hf_reranker.json   # 19 labelled test queries (repo: backend/scripts/)
    │   └── feature.diff                # every change to existing files, against main
    ├── results/
    │   ├── runs/*.json                 # one evaluation run per configuration (section 5)
    │   └── ingest.tsv, ingest.py, run_eval.py, record_demo.py   # indexing, scoring, video recording
    └── demo/hf-reranker-demo.mp4     # video demonstration (section 6)
```

---

## 2. Why the Alternative Option

The lab asks for a website that uses the **Hugging Face Inference API**. The official pricing page of Hugging Face Inference Providers now lists **no monthly credits for free accounts**: using the API needs purchased credits or a PRO plan. The lab allows, instead, one product feature for the group project. I chose that option and still used **Hugging Face** at no cost: the model is **downloaded from the Hugging Face Hub and run locally** with the `sentence-transformers` library, so no token and no paid API are needed.

---

## 3. Context: Where the Feature Fits

The group builds a **lecture navigation system**. A user uploads lecture videos; the back end cuts each video into slides, reads each slide (OCR), transcribes the speech (ASR) and indexes everything. Later the user types a prompt such as *"where does he explain the bias of a neuron?"* and gets the matching slide and timestamp.

A search runs in two stages (`backend/app/pipeline/orchestrator.py`):

```text
 prompt ─► 1. Retrieve + rank: keyword (BM25) + vector search, fused ─► top candidates
        ─► 2. Verify (optional): a "verifier" re-checks up to 10 candidates
              rejected → removed;  accepted → final score = (rank score + verifier score) / 2
              nothing left after 2 rounds → "not found"
```

Before this feature, the user could choose (Settings → AI model) between three verifiers:

| Choice | How it checks | Problem |
|---|---|---|
| Gemini | Looks at the slide image + text | Needs `GEMINI_API_KEY`; free quota runs out |
| Claude Haiku | Same | Needs `ANTHROPIC_API_KEY`; paid |
| None | Counts words shared by the prompt and the slide text | Does not understand meaning |

So a user **without a key** (most students, a grader, a classroom demo) only had the word-counting check.

---

## 4. The Feature: "Local (Hugging Face)" Verifier

### 4.1 What it does

A fourth choice, **Local (Hugging Face)** (`ai_provider = "hf_local"`), uses a **cross-encoder** from the Hugging Face Hub, `cross-encoder/ms-marco-MiniLM-L6-v2` (22 M parameters, about 90 MB). A cross-encoder reads the **prompt and the candidate's text together** and outputs one relevance score. This is different from the vector search used in stage 1, which encodes the prompt and the slide separately and only compares the two vectors.

For each candidate:

```text
passage   = slide text (OCR) + " " + lecturer speech (ASR)     # OCR first, cut to 1,500 characters
logit     = cross_encoder.predict([(prompt, passage), ...])     # all candidates in ONE model call
relevance = sigmoid(logit)                                      # 0..1
keep      = relevance >= HF_RERANK_THRESHOLD                    # default 0.01, see section 5
reason    = "Hugging Face <model>: relevance 0.83 (threshold 0.01), the slide text and speech answer the query."
```

### 4.2 Design decisions

| Decision | Why |
|---|---|
| Score all candidates in one batch | One model call per search instead of ten |
| Slide text before speech when cutting | Slide titles and keywords are short and dense; speech is long |
| Slides with no text at all → the existing local check | The model reads text only; a picture-only slide must not be rejected for having no text |
| Model fails or cannot be downloaded → the existing local check + a warning shown with the results | The search still works offline; **never** falls back to a paid cloud model |
| Model loaded once per process, behind a lock | Two searches at the same time do not load it twice |
| Same interface as the other verifiers (`process_batch`, `verify_with_warning`) | The rest of the system did not need to change: adding it was one more branch in `select_verifier` |

Settings (all optional, documented in `backend/.env.example`): `HF_RERANK_MODEL`, `HF_RERANK_THRESHOLD`, `HF_RERANK_DEVICE`.

### 4.3 Changed files

| File | Change |
|---|---|
| `backend/app/pipeline/retrieval/hf_reranker.py` | **New**: the verifier |
| `backend/app/pipeline/retrieval/providers.py` | New choice in `select_verifier` and in the Settings list (`provider_options`) |
| `backend/app/pipeline/orchestrator.py` | Shows the verifier's warning in the search response |
| `backend/app/pipeline/notes/study_note.py` | With this choice, study notes are the plain outline (the model cannot write text), with a clear message |
| `backend/app/schemas/search.py`, `routers/notebooks.py`, `routers/system.py` | Accept `"hf_local"` |
| `backend/scripts/eval_search.py` | New `--ai-provider` option, to compare verifiers on the same queries |
| `backend/.env.example` | The three settings |
| `frontend/src/…` (5 files) | The new choice in Settings and its description; no "sends a request to the AI model" warning for it |
| `backend/tests/unit/test_hf_reranker.py` | **New**: 11 tests |
| `backend/scripts/eval_queries.hf_reranker.json` | **New**: 19 labelled queries |

In total: 3 new files and 14 changed files (+71 / −21 lines in existing files).

### 4.4 Tests

The unit tests use a **fake cross-encoder**, so they need no download and run in under a second. They check: high and low scores, one model call per batch and kept order, the threshold, picture-only slides, model failure and load failure (fallback + warning), text cutting, settings from environment variables, the provider choice and Settings entry, and study notes with this choice.

```text
backend tests (unit + integration, e2e excluded):  328 passed, 5 failed
the same 5 tests fail on an untouched copy of main:   317 passed, 5 failed
```

The 5 failures are not caused by this feature: they depend on the machine (a CUDA device is present, and a SigLIP test cannot re-import `torch`), and they fail the same way on `main`. The 11 extra passing tests are the new ones.

---

## 5. Results

### 5.1 Setup

- **Videos:** two lectures indexed with the real pipeline (segmenter, ASR, OCR, SigLIP 2 embeddings) on CPU: *But what is a neural network?* (3Blue1Brown, 19 min, 59 slides, indexed in 183 s) and *Introduction to Microbiology* (LPM dataset, 9 min, 8 slides, 96 s).
- **Queries:** 19 queries I labelled from the transcripts and slide text: 16 with a correct time span (7 sharing words with the slide, 9 asking in other words) and 3 out-of-domain ones that should return nothing. This is a small, first check, not a general conclusion.
- **Machine:** Intel Core i5-14400F (10 cores), 32 GB RAM, CPU only.
- **Configurations:** no verifier; the existing "None" check; the new verifier at 7 thresholds. Same queries, same index, top 5 results.

### 5.2 Main result

| Configuration | Hit@1 | Hit@5 | MRR | Correct "not found" (3 queries) | Median search time |
|---|---|---|---|---|---|
| No verifier | 0.81 | 0.94 | 0.854 | 0.33 | 0.06 s |
| None (word counting) | 0.75 | **1.00** | 0.844 | 0.67 | 0.07 s |
| **Local (Hugging Face), threshold 0.01** | **0.81** | 0.94 | **0.865** | **1.00** | 0.21 s |

- With the new verifier, **every out-of-domain query correctly returns nothing** (for example *"attention mechanism in transformer language models"* on the neural-network video). Without a verifier, 2 of these 3 queries returned 5 wrong slides, and the word-counting check still returned 1 wrong slide for one of them.
- The best ranking (MRR 0.865) of all configurations.
- Cost: about **0.15 s more per search** on this CPU. The model downloads once (44 s here) and a batch of 10 candidates takes about 0.35-0.43 s while the CPU is busy.

### 5.3 The threshold is the key parameter

| Threshold | Hit@1 | Hit@5 | MRR | Correct "not found" |
|---|---|---|---|---|
| 0.001 | 0.75 | 1.00 | 0.844 | 1.00 |
| 0.003 | 0.75 | 1.00 | 0.854 | 1.00 |
| **0.01** | **0.81** | 0.94 | **0.865** | 1.00 |
| 0.05 | 0.75 | 0.88 | 0.813 | 1.00 |
| 0.2 | 0.75 | 0.88 | 0.813 | 1.00 |
| 0.35 (my first guess) | 0.75 | 0.75 | 0.750 | 1.00 |
| 0.5 | 0.69 | 0.69 | 0.688 | 1.00 |

**Why such a low value:** the model's scores are very peaked. Before the evaluation I checked single pairs against a "Gradient descent" slide:

| Prompt | Relevance |
|---|---|
| "what is gradient descent" (same words) | 0.998 |
| "how does the network learn its weights" (other words) | 0.263 |
| any prompt against a "Course logistics" slide | 0.000 |

Unrelated slides score about 0.00001, while correct slides asked about in other words can score only a few hundredths. A threshold of 0.35 therefore **drops correct answers** (Hit@5 falls to 0.75), while any threshold from 0.001 to 0.5 already rejects every out-of-domain query. **0.01** gave the best MRR and is the new default. 0.003 is a close alternative that kept every answer in the top 5. With only 16 positive queries, one query is the whole difference, so the threshold should be re-checked when the team's larger benchmark is ready.

### 5.4 Ten more out-of-domain questions, as the app sends them

In the app, the search runs over both videos at once with the app's own settings (10 results, minimum confidence 0.4). I tried ten more questions these two lectures do not cover:

| Question | None (word counting) | Local (Hugging Face) |
|---|---|---|
| linear regression line of best fit | 3 wrong results | nothing |
| probability distributions and expected value | 4 wrong results | nothing |
| convolution filters in image processing | 9 wrong results | nothing |
| how antibiotics kill bacteria | 3 wrong results | nothing |
| how vaccines train the immune system | 1 wrong result | nothing |
| neurons and synapses in the human brain | 1 result (*) | nothing |
| enzymes that copy DNA, history of the microscope, photosynthesis, stock market prediction | nothing | nothing |

(*) The neural-network video briefly compares its neurons with biological ones, so this one is borderline.

**Where it still fails:** *"how the network learns its parameters from examples"*. The right moment is the lecturer saying the next video will explain it. The model scores that slide very low because the slide itself does not explain learning, so the verifier removes it at thresholds ≥ 0.01. This is a limit of judging each slide only by its own text.

---

## 6. Video Demonstration

`Exercise01/demo/hf-reranker-demo.mp4` (66 s, no sound, captions on screen), recorded from the running app (backend + frontend on this machine, the two indexed lectures) with a Playwright script (`Exercise01/results/record_demo.py`):

1. Before: with the old word-counting check, *"linear regression line of best fit"* returns 3 unrelated slides.
2. Settings → AI model → **Local (Hugging Face)**.
3. After: the same question → "No matching moments found".
4. A question in other words than the slide, *"making a neuron only light up when the sum is bigger than ten"* → the bias slide at 10:49, with the model's relevance and reason, then a jump to that moment in the lecture.
5. The measured results (section 5.2).

---

## 7. Computational Thinking

- **Decomposition:** prepare the text → score in one batch → decide with a threshold → handle failures → plug into the provider choice → measure. Each part has its own test.
- **Pattern recognition:**
  - Students describe a moment in their own words. Word counting misses these, so the feature uses a model that compares meaning.
  - The right slide is usually already in the top 10, only in the wrong place. So only those 10 are re-checked.
  - Slide text is dense while speech is long. So slide text goes first when text must be cut.
  - Some slides have no text. So those go to the old check.
- **Abstraction:**
  - A slide becomes *one passage* (OCR + ASR); the image, layout and voice are left out.
  - "Does this slide answer the prompt?" becomes *one number* in 0..1.
  - Every verifier is the same interface, `process_batch(items, prompt)`. That is why the new choice plugs in without changing the search pipeline.
- **Algorithm design:** the algorithm is chosen by situation:
  - an image question with a key → Gemini or Claude;
  - a text or speech question without a key → **Local (Hugging Face)**;
  - a picture-only slide or no model available → the old local check.

  The parameter is the threshold, chosen by a measured sweep (section 5.3).

---

## 8. How to Run

```bash
# server with the real verifier (and the real ingestion stages) enabled in backend/.env
USE_REAL_VERIFIER=1
# then in the app: Settings → AI model → "Local (Hugging Face)", and turn on AI verification

# compare verifiers on the labelled queries (in-process, uses the local index)
python backend/scripts/eval_search.py backend/scripts/eval_queries.hf_reranker.json --ai-provider hf_local
python backend/scripts/eval_search.py backend/scripts/eval_queries.hf_reranker.json --ai-provider none

# unit tests
python -m pytest backend/tests/unit/test_hf_reranker.py
```

---

## 9. AI Usage Declaration

- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on December 4, 2026, prompt: "make a plan to do the week 08, if api need paying, then plan to make a feature (pls remember to pull the main first)", used to plan this lab; AI updated the local `main` branch, read the lab, the Hugging Face tutorial and the official pricing page (no free credits for the Inference API), studied the group project's search code and proposed the local Hugging Face verifier; student chose the alternative option and the feature.
- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on December 4, 2026, prompts: "viết tường minh cái feature này để tôi review" (*"write this feature out in detail for me to review"*) and questions about the threshold, gold spans, CPU needs and the four pillars of Computational Thinking, used to write `feature-spec-hf-reranker.md` and explain the design; student reviewed the spec.
- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on December 4, 2026, prompt: "oke proceed", used to implement, test and evaluate the feature; AI wrote the verifier, the wiring, the frontend changes and the unit tests, indexed two videos, labelled 19 test queries, ran the evaluation and the threshold sweep, chose the 0.01 default from the results and drafted this README; student reviewed the code, the labelled queries and the results.

I can explain every part of the code and every number in this report.
