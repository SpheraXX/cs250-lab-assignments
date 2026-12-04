# Git Commit Log

**Student Name:** Nguyen Duc Huy  
**Student ID:** 25125014  
**Repository:** group project `callmelucian/cs252-final-project`, branch `feat/hf-local-reranker` (made from `main` at `4d356d7`)  

## 1. Feature commits (group project)

Only the commits of this feature are listed (`git log --graph --stat main..feat/hf-local-reranker`).

```text
* commit 5e5be048e80854fa3799c25ded49dd55e8b80aad
| Author: SpheraXX <binbo242@gmail.com>
| Date:   Fri Dec 4 23:33:05 2026 +0700
| 
|     feat(eval): compare verifiers with --ai-provider and add labelled queries
| 
|  backend/scripts/eval_queries.hf_reranker.json | 28 +++++++++++++++++++++++++
|  backend/scripts/eval_search.py                | 16 ++++++++++----
|  2 files changed, 40 insertions(+), 4 deletions(-)
| 
* commit 501f09e85cec99ce2893fbd7fa0b197325bcbfe7
| Author: SpheraXX <binbo242@gmail.com>
| Date:   Fri Dec 4 23:32:51 2026 +0700
| 
|     feat(frontend): add the Local (Hugging Face) choice to Settings
| 
|  frontend/src/App.tsx                      | 4 +++-
|  frontend/src/components/SettingsModal.tsx | 3 +++
|  frontend/src/services/api.ts              | 6 +++---
|  frontend/src/services/auth.ts             | 2 +-
|  frontend/src/types.ts                     | 2 +-
|  5 files changed, 11 insertions(+), 6 deletions(-)
| 
* commit 5c604a265a8068aa123ad005d0c7bcdfd703ed50
| Author: SpheraXX <binbo242@gmail.com>
| Date:   Fri Dec 4 23:32:36 2026 +0700
| 
|     feat(search): offer Local (Hugging Face) as an AI model choice
| 
|  backend/.env.example                        |  8 ++++++++
|  backend/app/pipeline/notes/study_note.py    | 13 +++++++++++--
|  backend/app/pipeline/orchestrator.py        |  3 ++-
|  backend/app/pipeline/retrieval/providers.py | 25 ++++++++++++++++++++++---
|  backend/app/routers/notebooks.py            |  4 ++--
|  backend/app/routers/system.py               |  2 +-
|  backend/app/schemas/search.py               |  2 +-
|  backend/tests/unit/test_claude_verifier.py  |  2 +-
|  8 files changed, 48 insertions(+), 11 deletions(-)
| 
* commit f9ac08fc06fe718db04e140d351e237d82bfd4a8
  Author: SpheraXX <binbo242@gmail.com>
  Date:   Fri Dec 4 23:32:21 2026 +0700
  
      feat(verifier): add a local Hugging Face cross-encoder verifier
  
   backend/app/pipeline/retrieval/hf_reranker.py | 176 ++++++++++++++++++++++++
   backend/tests/unit/test_hf_reranker.py        | 135 ++++++++++++++++++
   2 files changed, 311 insertions(+)
```

## 2. Lab submission commit (this repository)

`git log --stat -1 e9c4abe` in the lab repository (`SpheraXX/cs250-lab-assignments`):

```text
commit e9c4abea963281abea78549312f099c6b81799df
Author: SpheraXX <binbo242@gmail.com>
Date:   Fri Dec 4 23:34:09 2026 +0700

    docs(w08): add Local Hugging Face verifier feature, results and demo video

 Week08/Exercise01/demo/hf-reranker-demo.mp4        | Bin 0 -> 956829 bytes
 Week08/Exercise01/results/ingest.py                |  61 ++++
 Week08/Exercise01/results/ingest.tsv               |   2 +
 Week08/Exercise01/results/record_demo.py           | 158 +++++++++
 Week08/Exercise01/results/run_eval.py              |  28 ++
 Week08/Exercise01/results/runs/hf-0.001.json       | 312 ++++++++++++++++++
 Week08/Exercise01/results/runs/hf-0.003.json       | 311 ++++++++++++++++++
 Week08/Exercise01/results/runs/hf-0.01.json        | 308 ++++++++++++++++++
 Week08/Exercise01/results/runs/hf-0.05.json        | 304 ++++++++++++++++++
 Week08/Exercise01/results/runs/hf-0.2.json         | 296 +++++++++++++++++
 Week08/Exercise01/results/runs/hf-0.35.json        | 283 ++++++++++++++++
 Week08/Exercise01/results/runs/hf-0.5.json         | 280 ++++++++++++++++
 Week08/Exercise01/results/runs/no-verify.json      | 329 +++++++++++++++++++
 Week08/Exercise01/results/runs/none.json           | 337 +++++++++++++++++++
 .../Exercise01/src/eval_queries.hf_reranker.json   |  28 ++
 Week08/Exercise01/src/feature.diff                 | 356 +++++++++++++++++++++
 Week08/Exercise01/src/feature.diffstat.txt         |  15 +
 Week08/Exercise01/src/hf_reranker.py               | 176 ++++++++++
 Week08/Exercise01/src/providers.py                 |  66 ++++
 Week08/Exercise01/src/test_hf_reranker.py          | 135 ++++++++
 Week08/README.md                                   | 244 ++++++++++++++
 Week08/README.pdf                                  | Bin 0 -> 208880 bytes
 Week08/feature-spec-hf-reranker.md                 | 167 ++++++++++
 23 files changed, 4196 insertions(+)
```
