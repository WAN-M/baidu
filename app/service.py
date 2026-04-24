from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import httpx

from app import db
from app.hf_client import HuggingFaceAPIError, fetch_model_metrics


async def collect_once(repo_id: str, client: httpx.AsyncClient) -> dict:
    """Collect one model's metric and persist it."""
    payload = await fetch_model_metrics(client, repo_id)
    fetched_at = datetime.now(timezone.utc).isoformat()
    db.insert_metric(
        repo_id=repo_id,
        likes=payload["likes"],
        downloads=payload["downloads"],
        fetched_at=fetched_at,
    )
    payload["fetched_at"] = fetched_at
    return payload


async def collect_all(model_ids: list[str]) -> dict:
    """Collect all monitored model metrics concurrently."""
    if not model_ids:
        return {"ok": [], "errors": []}

    ok: list[dict] = []
    errors: list[dict] = []

    async with httpx.AsyncClient(follow_redirects=True) as client:
        tasks = [collect_once(repo_id, client) for repo_id in model_ids]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    for repo_id, result in zip(model_ids, results, strict=False):
        if isinstance(result, Exception):
            message = str(result)
            if isinstance(result, HuggingFaceAPIError):
                message = str(result)
            errors.append({"repo_id": repo_id, "error": message})
        else:
            ok.append(result)

    return {"ok": ok, "errors": errors}
