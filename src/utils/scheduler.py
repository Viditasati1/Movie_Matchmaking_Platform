import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from src.utils.db import AsyncLocalSession
from src.order.controller import release_due_payouts_controller

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


async def auto_release_payouts_job():
    """Background job: HELD_IN_ESCROW orders ka due payout automatically release karta hai."""
    async with AsyncLocalSession() as db:
        try:
            result = await release_due_payouts_controller(db)
            logger.info(f"[APScheduler] Auto payout release done: {result}")
        except Exception as e:
            await db.rollback()
            logger.error(f"[APScheduler] Auto payout release failed: {e}")


def start_scheduler():
    scheduler.add_job(
        auto_release_payouts_job,
        trigger="interval",
        minutes=5,         
        id="auto_release_payouts",
        replace_existing=True,
        max_instances=1,    
    )
    scheduler.start()
    logger.info("[APScheduler] Started.")


def shutdown_scheduler():
    scheduler.shutdown(wait=False)
    logger.info("[APScheduler] Shut down.")