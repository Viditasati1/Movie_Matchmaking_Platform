from datetime import datetime, timezone,timedelta
from decimal import Decimal
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.order.gateways import get_payment_gateway
from src.order.dtos import OrderCreate, OrderPaymentVerify,OrderDisputeCreate
from src.order.models import Order
from src.ticket.models import Ticket
from src.user.models import User

PLATFORM_FEE_RATE = Decimal("0.05")  


async def create_order_controller(
    order_data: OrderCreate,
    current_user: User,
    db: AsyncSession,
) -> Order:
    now = datetime.now(timezone.utc)

    result = await db.execute(select(Ticket).where(Ticket.id == order_data.ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found.",
        )

    if ticket.seller_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot buy your own ticket.",
        )

    # Check active lock owned by current user
    if (
        ticket.status != "LOCKED"
        or ticket.locked_by != current_user.id
        or not ticket.locked_until
        or ticket.locked_until < now
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket is not actively locked by you. Please lock the ticket first.",
        )

    # Existing PENDING order ho toh naya duplicate banane ke bajaye wahi return kar do
    existing_result = await db.execute(
        select(Order).where(
            Order.ticket_id == ticket.id,
            Order.buyer_id == current_user.id,
            Order.status == "PENDING",
        )
    )
    existing_order = existing_result.scalar_one_or_none()
    if existing_order:
        return existing_order

    amount = ticket.price
    platform_fee = (amount * PLATFORM_FEE_RATE).quantize(Decimal("0.01"))
    total_amount = amount + platform_fee

    new_order = Order(
        ticket_id=ticket.id,
        buyer_id=current_user.id,
        seller_id=ticket.seller_id,
        amount=amount,
        platform_fee=platform_fee,
        total_amount=total_amount,
        status="PENDING",
        payment_gateway="MOCK",
        payment_order_id=f"mock_ord_{uuid.uuid4().hex[:16]}",
    )
    db.add(new_order)
    await db.commit()
    await db.refresh(new_order)
    return new_order


async def verify_payment_controller(
    order_id: int,
    payment_data: OrderPaymentVerify,
    current_user: User,
    db: AsyncSession,
) -> Order:
    now = datetime.now(timezone.utc)

    # Row-level lock taaki concurrent verify calls safe rahein
    result = await db.execute(
        select(Order).where(Order.id == order_id).with_for_update()
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found.",
        )

    if order.buyer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to pay for this order.",
        )

    # Idempotency check
    if order.status in ("PAID", "HELD_IN_ESCROW", "RELEASED"):
        return order

    if order.status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot verify payment for order with status '{order.status}'.",
        )

    ticket_result = await db.execute(
        select(Ticket).where(Ticket.id == order.ticket_id).with_for_update()
    )
    ticket = ticket_result.scalar_one_or_none()
    if not ticket or ticket.status != "LOCKED" or ticket.locked_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket lock expired or no longer held by you.",
        )

    # Gateway signature verification (MOCK mein true hoga, RAZORPAY mein HMAC-SHA256 check)
    gateway = get_payment_gateway(order.payment_gateway)
    if not gateway.verify_signature(
        order.payment_order_id or "", payment_data.payment_id, payment_data.signature
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment signature.",
        )

    # Escrow status + half-movie (75 min) payout release time
    order.status = "HELD_IN_ESCROW"
    order.payment_id = payment_data.payment_id
    order.paid_at = now
    order.payout_release_at = (
        ticket.show_time + timedelta(minutes=75)
        if ticket.show_time
        else now + timedelta(minutes=75)
    )

    ticket.status = "SOLD"
    ticket.locked_until = None

    await db.commit()
    await db.refresh(order)
    return order


async def get_my_orders_controller(
    current_user: User,
    db: AsyncSession,
) -> list[Order]:
    result = await db.execute(
        select(Order)
        .where(Order.buyer_id == current_user.id)
        .order_by(Order.created_at.desc())
    )
    return list(result.scalars().all())



async def raise_dispute_controller(
    order_id: int,
    payload: OrderDisputeCreate,
    current_user: User,
    db: AsyncSession,
) -> Order:
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(Order).where(Order.id == order_id).with_for_update()
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found.",
        )

    if order.buyer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the buyer can raise a dispute for this order.",
        )

    if order.status != "HELD_IN_ESCROW":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot raise dispute for order with status '{order.status}'.",
        )

    if order.payout_release_at and now > order.payout_release_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dispute window has expired. Payout is already due for release.",
        )

    order.status = "DISPUTED"
    order.dispute_reason = payload.reason.strip()
    order.disputed_at = now

    await db.commit()
    await db.refresh(order)
    return order