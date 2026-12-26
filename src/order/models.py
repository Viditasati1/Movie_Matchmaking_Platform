from sqlalchemy import (
    Column, BigInteger, DateTime, ForeignKey,
    Numeric, String, func
)

from src.utils.db import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(BigInteger, primary_key=True, index=True)

    ticket_id = Column(
        BigInteger,
        ForeignKey("tickets.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    buyer_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    seller_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    amount = Column(Numeric(10, 2), nullable=False)

    payment_gateway = Column(
        String,
        nullable=True
    )

    payment_order_id = Column(
        String,
        unique=True,
        index=True,
        nullable=True
    )

    payment_id = Column(
        String,
        unique=True,
        nullable=True
    )

    # Status: PENDING | PAID | HELD_IN_ESCROW | RELEASED | REFUNDED | FAILED
    status = Column(
        String,
        default="PENDING",
        nullable=False,
        index=True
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