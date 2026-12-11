# Exercise 03 - Automated Testing for LLMOps

Course: https://www.deeplearning.ai/courses/automated-testing-llmops (DeepLearning.AI, instructor Rob Zuber, CTO of CircleCI)

Code in [`src/`](src/): a small quiz-generator LLM app (`quiz_app.py`), the evaluation helpers (`evals.py`), an eval dataset (`eval_dataset.json`) and two test files. The CI pipeline is [`.github/workflows/w09-llm-evals.yml`](../../.github/workflows/w09-llm-evals.yml) at the repository root. Every script runs **without a paid API key**: the app uses a scripted stand-in model and the grader is a keyword-based stand-in, and both can be replaced by real models without changing the tests.

# **Lesson 1-2: Introduction and Continuous Integration (CI)**

**Continuous Integration** = every change is merged often and checked **automatically** by a pipeline (build, tests) before it reaches users. The point is to catch problems minutes after they are made, not weeks later.

```mermaid
flowchart LR
    A["git push"] --> B["CI server<br/>(CircleCI / GitHub Actions)"] --> C["install + run tests/evals"]
    C -->|pass| D["merge / deploy"]
    C -->|fail| E["block + report to the developer"]
```

**Why LLM apps are harder to test than normal code:**

| Normal code | LLM app |
|---|---|
| Same input gives the same output | Output changes between runs (sampling) and between model versions |
| Exact comparison `==` | Many correct answers with different wording |
| Free to run | Each model call costs money and time |
| A change in code is the only change | A change in the **prompt**, the **model** or the **data** can break the app |

So LLM apps need **evals**: tests that check *properties* of the output instead of an exact string.

# **Lesson 3: Overview of Automated Evals**

The course builds a **quiz generator**: given a subject, the LLM writes quiz questions using only a fixed bank of facts. My version uses lecture topics from my group project (neural networks, microbiology, linear algebra).

**Rule-based evals** (cheap, exact, run on every change):

| Eval | Check | My function |
|---|---|---|
| Expected words | The quiz about "neural networks" mentions "sigmoid", "bias", "activation" | `contains_all` |
| Refusal | An unknown topic ("the French Revolution") gets the fixed refusal, not an invented quiz | `is_refusal` |
| Format | Every line looks like `Question N: ...` | `follows_format` |
| No hallucination | Every answer is a keyword from the bank | `unsupported_lines` |

The cases live in a **dataset** (`eval_dataset.json`), and one parametrized test runs them all. Adding a case is a one-line change.

**An eval must be able to fail.** `test_eval_catches_a_bad_model` passes a careless "model" that ignores the rules and checks that the evals catch it. An eval that never fails proves nothing.

# **Lesson 4: Automating Model-Graded Evals**

Some properties cannot be checked with rules: "is every question about the topic?", "is the tone friendly?". The course uses a **second LLM as a grader** with a short, strict prompt that must answer in a fixed format:

```text
Topic: neural networks
Quiz: ...
Does every question in the quiz belong to the topic? Answer with one letter: Y or N.
```

Design points:

- Ask for a **tiny, structured answer** (Y/N) so code can read it. Parse robustly: "Yes." also counts as Y (`test_grader_answer_parsing`).
- Test the grader too: it must **reject** an off-topic quiz (`test_grader_rejects_off_topic_quiz`).
- Model-graded evals cost money and are slower, so they do not run on every push (lesson 5).

My `KeywordGrader` is a free stand-in for the grader model. With a real one, only the `grader` argument changes.

# **Lesson 5: Comprehensive Testing Framework**

Not every eval should run at every moment. The course splits them by cost:

| When | Which evals | Why |
|---|---|---|
| **Every commit / pull request** ("pre-commit") | Rule-based, small dataset | Fast and free: quick feedback while coding |
| **Before a release** ("pre-release") | Model-graded + larger dataset | Slower and paid: run less often, but before users see the change |
| **After release** (monitoring) | Sample real traffic, look for new failures | Real users ask things the dataset did not cover |

I used a pytest **marker** for this split: `@pytest.mark.release` on the model-graded tests, so `pytest -m "not release"` runs the cheap set and `pytest -m release` runs the expensive one. Results are saved as **JUnit XML** reports that the CI server shows and stores.

The course also checks for **hallucinations**: answers that are not supported by the source facts. My `unsupported_lines` does this with rules for the quiz format.

# **Optional: the CI config file**

The course's CircleCI config defines jobs (install, run evals) and workflows (which job runs when). I wrote the same pipeline for **GitHub Actions**, because the repository is already on GitHub and it needs no extra account:

| CircleCI (course) | GitHub Actions (mine) |
|---|---|
| `.circleci/config.yml` | `.github/workflows/w09-llm-evals.yml` |
| `jobs:` with a Docker image | `jobs:` with `runs-on: ubuntu-latest` + `setup-python` |
| `workflows:` decide order and conditions | `needs:` (order) and `if:` (conditions) |
| Pipeline parameter for the eval type | `workflow_dispatch` input `run_release_evals`, or a `release*` tag |
| Project environment variables for keys | Repository **secrets** (`secrets.OPENAI_API_KEY`) |
| `store_test_results` | `actions/upload-artifact` with the JUnit XML |

My pipeline:
1. On every push touching `Week09/` it runs the unit tests from Exercise 01 and the rule-based evals.
2. Only when those pass, and only on a manual run or a `release*` tag, it runs the model-graded evals.

# **Lessons that need a paid API or an account**

| Part | What it needs | What I did |
|---|---|---|
| The quiz app's LLM | OpenAI key in the course notebooks | Scripted stand-in model (`ScriptedQuizLLM`); any `llm(prompt)` callable can replace it |
| Model-graded evals | A grader LLM (paid) | Keyword-based stand-in grader; the test code stays the same |
| CircleCI pipeline | CircleCI account | Same pipeline on GitHub Actions (free for this repository) |
| Quiz / certificate | DeepLearning.AI PRO | Not covered by the code |

# **Personal Conclusion**

- LLM output cannot be tested with `==`, so I test **properties**: required words, refusal on unknown topics, format, and "no answer outside the facts".
- The **cheapest check that works** should be used first: rules for what rules can check, a grader model only for the rest.
- Splitting evals by cost (every commit vs before release) keeps CI fast and cheap while still checking the expensive things before users see them.
- **An eval must be able to fail.** Testing the evals with a deliberately bad model was the most convincing part for me.
- This is the same idea as my Week 08 feature: `eval_search.py` with labelled queries is an eval set for our search, and it could run in the same kind of pipeline on every change to the ranker.
