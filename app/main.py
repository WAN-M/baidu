from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import db, service
from app.api import router as api_router
from app.config import load_model_ids
from app.scheduler import start_scheduler, stop_scheduler

STATIC_DIR = Path(__file__).resolve().parent / "static"
scheduler_ref = {"instance": None}


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    # First collection before scheduler starts for quicker first-screen data.
    await service.collect_all(load_model_ids())
    scheduler_ref["instance"] = start_scheduler(load_model_ids)
    try:
        yield
    finally:
        scheduler = scheduler_ref.get("instance")
        if scheduler is not None:
            stop_scheduler(scheduler)


app = FastAPI(title="HF Model Monitor", version="1.0.0", lifespan=lifespan)
app.include_router(api_router)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")

