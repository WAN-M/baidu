from __future__ import annotations

import httpx


class HuggingFaceAPIError(Exception):
    """Raised when Hugging Face API request fails."""


async def fetch_model_metrics(client: httpx.AsyncClient, repo_id: str) -> dict:
    """Fetch likes/downloads for a given Hugging Face model repo id."""
    url = f"https://huggingface.co/api/models/{repo_id}"
    try:
        response = await client.get(url, timeout=20.0)
    except httpx.RequestError as exc:
        raise HuggingFaceAPIError(f"Network error for {repo_id}: {exc}") from exc

    if response.status_code == 404:
        raise HuggingFaceAPIError(f"Invalid model id: {repo_id}")
    if response.status_code == 429:
        raise HuggingFaceAPIError(f"Rate limited by Hugging Face API for {repo_id}")
    if response.status_code >= 500:
        raise HuggingFaceAPIError(
            f"Hugging Face API server error ({response.status_code}) for {repo_id}"
        )
    if response.status_code >= 400:
        raise HuggingFaceAPIError(
            f"Hugging Face API error ({response.status_code}) for {repo_id}"
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise HuggingFaceAPIError(
            f"Unexpected non-JSON response for {repo_id} (status {response.status_code})"
        ) from exc
    likes = int(data.get("likes", 0) or 0)
    downloads = int(data.get("downloads", 0) or 0)

    return {"repo_id": repo_id, "likes": likes, "downloads": downloads}
