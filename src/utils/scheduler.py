import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from src.utils.db import AsyncLocalSession
from src.order.controller import release_due_payouts_controller
from datetime import datetime, timezone
from sqlalchemy import update
from src.ticket.models import Ticket
from src.waitlist.models import Waitlist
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

async def expire_old_tickets_job():
    """Background job: show_time nikal chuke AVAILABLE tickets aur ACTIVE waitlist ko EXPIRED mark karta hai."""
    now = datetime.now(timezone.utc)
    async with AsyncLocalSession() as db:
        try:
            
            ticket_result = await db.execute(
                update(Ticket)
                .where(
                    Ticket.status == "AVAILABLE",
                    Ticket.show_time < now,
                )
                .values(status="EXPIRED")
            )

            
            waitlist_result = await db.execute(
                update(Waitlist)
                .where(
                    Waitlist.status == "ACTIVE",
                    Waitlist.preferred_show_time < now,
                )
                .values(status="EXPIRED")
            )

            await db.commit()

            if ticket_result.rowcount or waitlist_result.rowcount:
                logger.info(
                    f"[APScheduler] Expired {ticket_result.rowcount} ticket(s) "
                    f"and {waitlist_result.rowcount} waitlist entry/entries."
                )
        except Exception as e:
            await db.rollback()
            logger.error(f"[APScheduler] Ticket/waitlist expiry job failed: {e}")


def start_scheduler():
    scheduler.add_job(
        auto_release_payouts_job,
        trigger="interval",
        minutes=5,
        id="auto_release_payouts",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.add_job(
        expire_old_tickets_job,
        trigger="interval",
        minutes=10,
        id="expire_old_tickets",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    logger.info("[APScheduler] Started with payout & expiry jobs.")

def shutdown_scheduler():
    scheduler.shutdown(wait=False)
    logger.info("[APScheduler] Shut down.")








