from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class OrderCreate(BaseModel):
    ticket_id: int = Field(..., gt=0)


class OrderPaymentVerify(BaseModel):
    payment_id: str = Field(..., min_length=3, max_length=120)
    signature: str | None = None


class OrderResponse(BaseModel):
    id: int
    ticket_id: int
    buyer_id: int
    seller_id: int
    amount: Decimal
    platform_fee: Decimal
    total_amount: Decimal
    status: str
    payment_gateway: str
    payment_order_id: str | None
    payment_id: str | None
    paid_at: datetime | None
    created_at: datetime
    payout_release_at: datetime | None = None
    payout_id: str | None = None
    dispute_reason: str | None = None
    disputed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class OrderDisputeCreate(BaseModel):
     reason: str = Field(..., min_length=10, max_length=500)