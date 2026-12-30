from sqlalchemy import (
    Column,
    BigInteger,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)

from src.utils.db import Base


class Order(Base):
    __tablename__ = "orders"

    __table_args__ = (
        UniqueConstraint(
            "payment_order_id",
            name="uq_orders_payment_order_id"
        ),
    )

    id = Column(BigInteger, primary_key=True, index=True)

    ticket_id = Column(
        BigInteger,
        ForeignKey("tickets.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    buyer_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    seller_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    # Price snapshot at the time of order creation
    amount = Column(Numeric(10, 2), nullable=False)

    platform_fee = Column(
        Numeric(10, 2),
        default=0.00,
        nullable=False
    )

    total_amount = Column(Numeric(10, 2), nullable=False)

    # Status: PENDING | PAID | HELD_IN_ESCROW | RELEASED | FAILED | REFUNDED
    status = Column(
        String,
        default="PENDING",
        nullable=False,
        index=True
    )

    # Payment gateway tracking
    payment_gateway = Column(
        String,
        default="MOCK",
        nullable=False
    )

    payment_order_id = Column(String, nullable=True)

    payment_id = Column(String, nullable=True, index=True)

    paid_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    payout_release_at = Column(DateTime(timezone=True), nullable=True)

    payout_id = Column(String(120), nullable=True)

    dispute_reason = Column(String(500), nullable=True)

    disputed_at = Column(DateTime(timezone=True), nullable=True)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


    