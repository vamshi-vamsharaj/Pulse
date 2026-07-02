"""The background evaluator: polls live prices and fires alerts.

Runs on a fixed interval inside the same process as the API (no separate
worker infrastructure needed at this scale). Each cycle opens its own
database session so a failure in one cycle can never leave a stale
transaction open for the next one.
"""

from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.logger import logger
from app.db.session import AsyncSessionLocal
from app.repositories.alert_repository import AlertRepository
from app.services.alert_service import AlertService
from app.services.price_service import PriceService

_settings = get_settings()

_JOB_ID = "alert_evaluation"


class AlertEvaluator:
    """Evaluates every ACTIVE alert against the latest cached/live price."""

    def __init__(self, price_service: PriceService | None = None) -> None:
        self._price_service = price_service or PriceService()

    async def run_once(self) -> None:
        """Run a single evaluation cycle in its own session/transaction."""
        async with AsyncSessionLocal() as session:
            try:
                await self._evaluate(session)
                await session.commit()
            except Exception:
                await session.rollback()
                logger.exception("Alert evaluation cycle failed.")

    async def _evaluate(self, session: AsyncSession) -> None:
        alert_repository = AlertRepository(session)
        alert_service = AlertService(session)

        symbols = await alert_repository.list_distinct_active_symbols()
        if not symbols:
            return

        prices = await self._price_service.get_prices(symbols)
        if not prices:
            logger.warning("No prices available this evaluation cycle; skipping.")
            return

        triggered_count = 0
        for symbol, price in prices.items():
            active_alerts = await alert_repository.list_active_by_symbol(symbol)
            for alert in active_alerts:
                if alert_service.evaluate_condition(alert, price):
                    await alert_service.mark_triggered(alert=alert, price=price)
                    triggered_count += 1

        if triggered_count:
            logger.info(f"Alert evaluation cycle triggered {triggered_count} alert(s).")


def create_scheduler(evaluator: AlertEvaluator | None = None) -> AsyncIOScheduler:
    """Build an APScheduler instance with the evaluation job registered but not started."""
    scheduler = AsyncIOScheduler()
    active_evaluator = evaluator or AlertEvaluator()
    scheduler.add_job(
        active_evaluator.run_once,
        trigger="interval",
        seconds=_settings.ALERT_EVALUATION_INTERVAL_SECONDS,
        id=_JOB_ID,
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    return scheduler