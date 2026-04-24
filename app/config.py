from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_PATH = BASE_DIR / "models.json"
DB_PATH = BASE_DIR / "monitor.db"
POLL_SECONDS = 10


def load_model_ids() -> list[str]:
    """Load monitored model ids from models.json."""
    if not MODELS_PATH.exists():
        return []
    with MODELS_PATH.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    model_ids = raw.get("models", [])
    if not isinstance(model_ids, list):
        return []
    clean = [m.strip() for m in model_ids if isinstance(m, str) and m.strip()]
    return list(dict.fromkeys(clean))


def save_model_ids(model_ids: list[str]) -> None:
    """Persist monitored model ids to models.json."""
    payload = {"models": list(dict.fromkeys(model_ids))}
    with MODELS_PATH.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
