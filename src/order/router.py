from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.order import controller
from src.order.dtos import OrderCreate, OrderPaymentVerify, OrderResponse,OrderDisputeCreate
from src.user.controller import get_current_user
from src.user.models import User
from src.utils.db import get_db

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.create_order_controller(order_data, current_user, db)


@router.post(
    "/{order_id}/verify",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
)
async def verify_payment(
    order_id: int,
    payment_data: OrderPaymentVerify,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.verify_payment_controller(
        order_id, payment_data, current_user, db
    )


@router.get("/my", response_model=list[OrderResponse], status_code=status.HTTP_200_OK)
async def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.get_my_orders_controller(current_user, db)



@router.post(
    "/{order_id}/dispute",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
)
async def raise_dispute(
    order_id: int,
    payload: OrderDisputeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.raise_dispute_controller(
        order_id, payload, current_user, db
    )



@router.post("/release-payouts", status_code=status.HTTP_200_OK)
async def release_due_payouts(
    db: AsyncSession = Depends(get_db),
):
    return await controller.release_due_payouts_controller(db)