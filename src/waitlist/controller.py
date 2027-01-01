from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.user.models import User
from src.waitlist.dtos import WaitlistCreate
from src.waitlist.models import Waitlist
from src.utils.ws_manager import notification_manager


async def join_waitlist_controller(
    payload: WaitlistCreate,
    current_user: User,
    db: AsyncSession,
) -> Waitlist:
    movie_name = payload.movie_name.strip().lower()
    theatre_name = payload.theatre_name.strip().lower()

    existing_result = await db.execute(
        select(Waitlist).where(
            Waitlist.user_id == current_user.id,
            Waitlist.movie_name == movie_name,
            Waitlist.theatre_name == theatre_name,
            Waitlist.preferred_show_time == payload.preferred_show_time,
            Waitlist.status == "ACTIVE",
        )
    )
    if existing_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active waitlist entry for this show.",
        )

    entry = Waitlist(
        user_id=current_user.id,
        movie_name=movie_name,
        theatre_name=theatre_name,
        preferred_show_time=payload.preferred_show_time,
        max_price=payload.max_price,
        status="ACTIVE",
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def get_my_waitlist_controller(
    current_user: User,
    db: AsyncSession,
) -> list[Waitlist]:
    result = await db.execute(
        select(Waitlist)
        .where(Waitlist.user_id == current_user.id)
        .order_by(Waitlist.created_at.desc())
    )
    return list(result.scalars().all())


async def cancel_waitlist_controller(
    waitlist_id: int,
    current_user: User,
    db: AsyncSession,
) -> Waitlist:
    result = await db.execute(select(Waitlist).where(Waitlist.id == waitlist_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Waitlist entry not found.",
        )

    if entry.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this waitlist entry.",
        )

    if entry.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel waitlist entry with status '{entry.status}'.",
        )

    entry.status = "CANCELLED"
    await db.commit()
    await db.refresh(entry)
    return entry


async def match_waitlist_for_ticket(ticket, db: AsyncSession) -> list[int]:
    """New ticket list hone par matching ACTIVE buyers ko NOTIFIED mark karta hai."""
    result = await db.execute(
        select(Waitlist)
        .where(
            Waitlist.status == "ACTIVE",
            func.lower(Waitlist.movie_name) == ticket.movie_name.strip().lower(),
            func.lower(Waitlist.theatre_name) == ticket.theatre_name.strip().lower(),
            Waitlist.preferred_show_time == ticket.show_time,
            Waitlist.user_id != ticket.seller_id,
            (Waitlist.max_price.is_(None)) | (Waitlist.max_price >= ticket.price),
        )
        .order_by(Waitlist.created_at.asc())
    )
    matches = result.scalars().all()

    matched_user_ids = []
    for entry in matches:
        entry.status = "NOTIFIED"
        entry.matched_ticket_id = ticket.id
        matched_user_ids.append(entry.user_id)

    await db.commit()


    for user_id in matched_user_ids:
        await notification_manager.send_to_user(
            user_id=user_id,
            message={
                "type": "TICKET_MATCH",
                "title": "Ticket Match Found!",
                "message": f"A ticket for {ticket.movie_name} at {ticket.theatre_name} is now available for ₹{ticket.price}.",
                "ticket_id": ticket.id,
            },
        )

    return matched_user_ids