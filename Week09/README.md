# CS250 - Computational Thinking: Lab 09 Submission

**Class Section:** 25A01  
**Practical Assignment:** Week 09 (Lab 09 - Testing)  
**Student Name:** Nguyen Duc Huy  
**Student ID:** 25125014  
**GitHub Profile:** [SpheraXX](https://github.com/SpheraXX)

---

## 1. Submission Folder Structure

```text
Week09/
├── README.md              # this file: exercises + how AI assisted me
├── Git Commit Log.md / .pdf
├── requirements.txt
├── Exercise01/            # Python Unit Test
│   ├── Notes.md · run-output.txt · screenshots/
│   └── src/               # calculator.py, unittest + pytest tests, notebook
├── Exercise02/            # Safe and reliable AI via guardrails
│   ├── Notes.md · run-output.txt · screenshots/
│   └── src/               # chatbot + 4 guardrails (hallucination, topic, PII, competitors) + tests
└── Exercise03/            # Automated Testing for LLMOps
    ├── Notes.md · run-output.txt · screenshots/
    └── src/               # quiz app, evals, eval dataset, rule-based + model-graded tests
.github/workflows/w09-llm-evals.yml   # CI pipeline for Exercise 01 and 03 (repository root)
```

Each `ExerciseXX/` folder contains:

- `Notes.md` - my notes for every lesson, a table of what needed a paid API and how I replaced it, and a personal conclusion
- `src/` - my source code and tests
- `run-output.txt` - the output of running all tests
- `screenshots/` - proof of completion (course progress)

---

## 2. Exercises

| Exercise | Course | Lessons |
| :--- | :--- | :--- |
| 01 | [Python Unit Test](https://colab.research.google.com/drive/1vtpchjeFBzVZb9VUBlnX_NjUrcjpr5Xu) (Colab) | unittest test case, assertions, expected exceptions; I added pytest, parametrize, fixtures, mocks and coverage |
| 02 | [Safe and reliable AI via guardrails](https://www.deeplearning.ai/courses/safe-and-reliable-ai-via-guardrails) | Failure modes in RAG, What are guardrails, Building your first guardrail, Hallucinations with NLI, Hallucination guardrail in a chatbot, Keeping a chatbot on topic, No PII leaks, Preventing competitor mentions |
| 03 | [Automated Testing for LLMOps](https://www.deeplearning.ai/courses/automated-testing-llmops) | Continuous Integration, Automated evals, Model-graded evals, Comprehensive testing framework, CI config file |

---

## 3. How to Run

```bash
python -m venv .venv
.venv/Scripts/activate                 # Windows
pip install -r Week09/requirements.txt
cd Week09/Exercise01/src && pytest -q --cov=calculator
cd Week09/Exercise02/src && pytest -q
cd Week09/Exercise03/src && pytest -q -m "not release" && pytest -q -m release
```

No paid API key is needed. The course notebooks of Exercises 02 and 03 call paid models (OpenAI) and outside services (Guardrails Hub, CircleCI); my code replaces them with local models or deterministic stand-ins, and each `Notes.md` lists exactly what was replaced. The CI pipeline runs on GitHub Actions on every push that changes `Week09/`.

---

## 4. How AI Assisted Me (AI Usage Declaration)

I watched the lessons of the three courses myself. AI was used as a learning, coding and documentation assistant:

| Tool | Model | What I used it for |
| :--- | :--- | :--- |
| Claude Code | Claude Opus 5.5 (Anthropic) | Reading the lab and the course outlines and planning the work; finding why the tutorial's unit test fails (its expected value is wrong); writing the example code and tests that run without paid APIs (local models and stand-ins instead of OpenAI, Guardrails Hub and CircleCI); writing the GitHub Actions pipeline; drafting the notes and this README |

- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on December 11, 2026, prompt: "lên plan làm week 9" (*"plan week 9"*), used to plan this lab; AI read the lab PDF, the two DeepLearning.AI course pages and the tutorial notebook, and proposed the structure and the offline replacements for paid services; student approved the plan.
- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on December 11, 2026, prompt: "duyệt làm đi" (*"approved, go ahead"*), used to write the code, tests, CI pipeline and notes of the three exercises; AI wrote and ran every test, and drafted the notes from the course outlines; student studied the lessons, reviewed and edited the notes and code, and took the completion screenshots.

I can explain every part of my notes, code and tests.
