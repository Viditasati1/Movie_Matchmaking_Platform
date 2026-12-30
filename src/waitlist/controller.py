from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.user.models import User
from src.waitlist.dtos import WaitlistCreate
from src.waitlist.models import Waitlist


async def join_waitlist_controller(
    payload: WaitlistCreate,
    current_user: User,
    db: AsyncSession,
) -> Waitlist:
    movie_name = payload.movie_name.strip().lower()
    city = payload.city.strip().lower()

    # Duplicate active waitlist entry check
    existing_result = await db.execute(
        select(Waitlist).where(
            Waitlist.user_id == current_user.id,
            Waitlist.movie_name == movie_name,
            Waitlist.city == city,
            Waitlist.status == "WAITING",
        )
    )
    if existing_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active waitlist entry for this movie and city.",
        )

    entry = Waitlist(
        user_id=current_user.id,
        movie_name=movie_name,
        city=city,
        max_price=payload.max_price,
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

    if entry.status != "WAITING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel waitlist entry with status '{entry.status}'.",
        )

    entry.status = "CANCELLED"
    await db.commit()
    await db.refresh(entry)
    return entry