from datetime import datetime,timedelta,timezone
from fastapi import HTTPException,status
from sqlalchemy import and_,or_,select,update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from src.order.models import Order
from src.ticket.dtos import TicketCreate
from src.ticket.models import Ticket
from src.user.models import User
from src.waitlist.controller import match_waitlist_for_ticket

LOCK_DURATION_MINUTES=10

from src.waitlist.controller import match_waitlist_for_ticket


async def create_ticket_controller(
    ticket_data: TicketCreate,
    current_user: User,
    db: AsyncSession
) -> Ticket:

    existing = await db.execute(
        select(Ticket).where(
            Ticket.booking_id == ticket_data.booking_id.strip()
        )
    )

    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A ticket with this booking ID is already listed.",
        )

    if not current_user.upi_id:
        raise HTTPException(
            400,
            "Please add your UPI ID in your profile before listing a ticket"
        )

    new_ticket = Ticket(
        seller_id=current_user.id,
        movie_name=ticket_data.movie_name,
        theatre_name=ticket_data.theatre_name,
        show_time=ticket_data.show_time,
        seat_numbers=ticket_data.seat_numbers,
        booking_id=ticket_data.booking_id,
        price=ticket_data.price,
        proof_url=ticket_data.proof_url,
        status='AVAILABLE'
    )

    db.add(new_ticket)

    try:
        await db.commit()
        await db.refresh(new_ticket)

    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            409,
            "This ticket (booking ID, theatre, and show time) is already listed."
        )

    await match_waitlist_for_ticket(new_ticket, db)

    return new_ticket    


async def list_tickets_controller(
    db: AsyncSession,
    movie_name: str | None = None,
    theatre_name: str | None = None,
) -> list[Ticket]:
    now = datetime.now(timezone.utc)
    stmt = select(Ticket).where(
        or_(
            Ticket.status == "AVAILABLE",
            and_(Ticket.status == "LOCKED", Ticket.locked_until < now),
        )
    )
    if movie_name:
        stmt = stmt.where(Ticket.movie_name.ilike(f"%{movie_name}%"))
    if theatre_name:
        stmt = stmt.where(Ticket.theatre_name.ilike(f"%{theatre_name}%"))

    stmt = stmt.order_by(Ticket.show_time.asc())
    result = await db.execute(stmt)
    return list(result.scalars().all())



async def lock_ticket_controller(
    ticket_id: int,
    current_user: User,
    db: AsyncSession,
) -> Ticket:
    now = datetime.now(timezone.utc)
    lock_expiry = now + timedelta(minutes=LOCK_DURATION_MINUTES)

    # Atomic conditional update to prevent double-locking race conditions
    stmt = (
        update(Ticket)
        .where(
            Ticket.id == ticket_id,
            Ticket.seller_id != current_user.id,
            or_(
                Ticket.status == "AVAILABLE",
                and_(Ticket.status == "LOCKED", Ticket.locked_until < now),
            ),
        )
        .values(
            status="LOCKED",
            locked_by=current_user.id,
            locked_until=lock_expiry,
        )
        .returning(Ticket)
    )
    result = await db.execute(stmt)
    ticket = result.scalar_one_or_none()

    if not ticket:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket is unavailable, already locked, sold, or belongs to you.",
        )

    await db.commit()
    return ticket



async def get_ticket_details_controller(
    ticket_id: int,
    current_user: User,
    db: AsyncSession,
) -> Ticket:
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    # 1. Seller ko apne ticket ki full details milengi
    if ticket.seller_id == current_user.id:
        return ticket

    # 2. Buyer ko sirf tab milengi jab uska order PAID ho
    order_result = await db.execute(
        select(Order).where(
            Order.ticket_id == ticket_id,
            Order.buyer_id == current_user.id,
            Order.status.in_(["PAID", "HELD_IN_ESCROW", "RELEASED"]),
        )
    )
    paid_order = order_result.scalar_one_or_none()
    if not paid_order:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Complete payment to view ticket booking ID and proof.",
        )

    return ticket