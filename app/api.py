from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app import db
from app.config import load_model_ids, save_model_ids
from app.service import collect_all

router = APIRouter(prefix="/api")


class AddModelRequest(BaseModel):
    repo_id: str = Field(..., description="Hugging Face model repo id")


@router.get("/models")
def get_models() -> dict:
    return {"models": load_model_ids()}


@router.post("/models")
async def add_model(payload: AddModelRequest) -> dict:
    repo_id = payload.repo_id.strip()
    if not repo_id:
        raise HTTPException(status_code=400, detail="repo_id cannot be empty")

    model_ids = load_model_ids()
    if repo_id in model_ids:
        raise HTTPException(status_code=409, detail="repo_id already exists")

    model_ids.append(repo_id)
    save_model_ids(model_ids)
    # Trigger one immediate fetch so the new model can appear in history quickly.
    await collect_all([repo_id])
    return {"message": "added", "models": model_ids}


@router.get("/metrics/current")
def get_current_metrics() -> dict:
    return {"items": db.get_latest_metrics()}
