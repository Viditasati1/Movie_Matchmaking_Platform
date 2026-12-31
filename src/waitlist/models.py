from sqlalchemy import (
    Column, BigInteger, DateTime, ForeignKey,
    Numeric, String, func
)

from src.utils.db import Base


class Waitlist(Base):
    __tablename__ = "waitlist"

    id = Column(BigInteger, primary_key=True, index=True)

    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    movie_name = Column(
        String,
        nullable=False,
        index=True
    )

    theatre_name = Column(
        String,
        nullable=False,
        index=True
    )

    preferred_show_time = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    max_price = Column(
        Numeric(10, 2),
        nullable=True
    )

    # Status: ACTIVE | NOTIFIED | FULFILLED | CANCELLED
    status = Column(
        String,
        default="ACTIVE",
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    matched_ticket_id = Column(
        BigInteger,
        ForeignKey("tickets.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )