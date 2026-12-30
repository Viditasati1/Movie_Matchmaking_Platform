
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Column,
    BigInteger,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)

from src.utils.db import Base


class Ticket(Base):
    __tablename__ = "tickets"

    __table_args__ = (
        UniqueConstraint(
            "booking_id",
            "theatre_name",
            "show_time",
            name="uq_ticket_booking_theatre_show",
        ),
    )

    id = Column(BigInteger, primary_key=True, index=True)

    seller_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    movie_name = Column(String, nullable=False, index=True)

    theatre_name = Column(String, nullable=False, index=True)

    show_time = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )



    booking_id = Column(String(120), unique=True, nullable=False)

 
    seat_numbers = Column(String, nullable=False)

    booking_id = Column(String, nullable=False)

    price = Column(Numeric(10, 2), nullable=False)

    proof_url = Column(Text, nullable=False)

    # Status: AVAILABLE | LOCKED | SOLD | EXPIRED
    status = Column(
        String,
        default="AVAILABLE",
        nullable=False,
        index=True
    )

    locked_by = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    locked_until = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
