"""Ingest lecture videos into a separate evaluation data folder with the real pipeline.

Usage: python ingest.py BACKEND_DIR WORK_DIR VIDEO [VIDEO ...]
Prints one line per video: video_id, title, status, slide_count, seconds.
"""
import asyncio
import os
import sys
import time
from pathlib import Path

backend, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
work.mkdir(parents=True, exist_ok=True)
os.environ.update({
    "DATA_DIR": str(work / "data"), "UPLOADS_DIR": str(work / "uploads"),
    "KEYFRAMES_DIR": str(work / "keyframes"), "INDICES_DIR": str(work / "indices"),
    "METADATA_DIR": str(work / "data" / "metadata"), "LOGS_DIR": str(work / "data" / "logs"),
    "DATABASE_URL": f"sqlite:///{(work / 'data' / 'lecture_nav.db').as_posix()}",
    "USE_REAL_SEGMENTER": "1", "USE_REAL_ASR": "1", "USE_REAL_OCR": "1",
    "USE_REAL_EMBEDDER": "1", "USE_REAL_VERIFIER": "1",
    "ASR_DEVICE": "cpu", "OCR_DEVICE": "cpu", "PRELOAD_INGESTION_MODELS": "0",
    "GEMINI_API_KEY": "", "ANTHROPIC_API_KEY": "",
})
sys.path.insert(0, str(backend))
os.chdir(backend)

from starlette.datastructures import UploadFile  # noqa: E402

from app.core.database import Base, SessionLocal, engine, run_schema_migrations  # noqa: E402
import app.models  # noqa: E402,F401
from app.models.db_models import VideoModel  # noqa: E402
from app.pipeline.orchestrator import default_orchestrator  # noqa: E402
from app.services.video_service import VideoService  # noqa: E402

Base.metadata.create_all(bind=engine)
run_schema_migrations(engine)


async def ingest(path: Path):
    db = SessionLocal()
    t0 = time.time()
    try:
        with path.open("rb") as fh:
            resp = await VideoService.upload_video(db=db, file=UploadFile(file=fh, filename=path.name), title=path.stem)
    finally:
        db.close()
    await default_orchestrator.run_ingestion_pipeline(resp.video_id, resp.job_id)
    db = SessionLocal()
    try:
        v = db.query(VideoModel).filter(VideoModel.id == resp.video_id).first()
        print(f"{v.id}\t{v.title}\t{v.status}\tslides={v.slide_count}\t{time.time() - t0:.0f}s", flush=True)
    finally:
        db.close()


async def main():
    for p in sys.argv[3:]:
        await ingest(Path(p).resolve())


asyncio.run(main())
