from __future__ import annotations

from collections.abc import Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import POLL_SECONDS
from app.service import collect_all


def start_scheduler(model_provider: Callable[[], list[str]]) -> AsyncIOScheduler:
    """Start async scheduler and collect metrics every POLL_SECONDS."""
    scheduler = AsyncIOScheduler(timezone="UTC")

    async def _job() -> None:
        model_ids = model_provider()
        await collect_all(model_ids)

    scheduler.add_job(_job, IntervalTrigger(seconds=POLL_SECONDS), id="collect_metrics")
    scheduler.start()
    return scheduler


def stop_scheduler(scheduler: AsyncIOScheduler) -> None:
    """Shutdown scheduler safely."""
    if scheduler.running:
        scheduler.shutdown(wait=False)

