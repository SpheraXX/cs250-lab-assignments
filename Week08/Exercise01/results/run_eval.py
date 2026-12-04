"""Run eval_search.py against the evaluation data folder with one configuration.

Usage: python run_eval.py BACKEND_DIR WORK_DIR QUERIES OUT_JSON [eval_search args...]
Env HF_RERANK_THRESHOLD etc. pass through.
"""
import os
import sys
from pathlib import Path

backend, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
queries, out = sys.argv[3], sys.argv[4]
os.environ.update({
    "DATA_DIR": str(work / "data"), "UPLOADS_DIR": str(work / "uploads"),
    "KEYFRAMES_DIR": str(work / "keyframes"), "INDICES_DIR": str(work / "indices"),
    "METADATA_DIR": str(work / "data" / "metadata"), "LOGS_DIR": str(work / "data" / "logs"),
    "DATABASE_URL": f"sqlite:///{(work / 'data' / 'lecture_nav.db').as_posix()}",
    "USE_REAL_SEGMENTER": "1", "USE_REAL_ASR": "1", "USE_REAL_OCR": "1",
    "USE_REAL_EMBEDDER": "1", "USE_REAL_VERIFIER": "1",
    "ASR_DEVICE": "cpu", "OCR_DEVICE": "cpu", "PRELOAD_INGESTION_MODELS": "0",
    "GEMINI_API_KEY": "", "ANTHROPIC_API_KEY": "", "HF_HUB_DISABLE_SYMLINKS_WARNING": "1",
})
sys.path.insert(0, str(backend))
sys.path.insert(0, str(backend / "scripts"))
os.chdir(backend)

import eval_search  # noqa: E402

sys.exit(eval_search.main([queries, "--json-out", out, *sys.argv[5:]]))
