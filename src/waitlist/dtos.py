from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class WaitlistCreate(BaseModel):
    movie_name: str = Field(..., min_length=1, max_length=200)
    theatre_name: str = Field(..., min_length=1, max_length=200)
    preferred_show_time: datetime
    max_price: Decimal | None = Field(default=None, gt=0)


class WaitlistResponse(BaseModel):
    id: int
    user_id: int
    movie_name: str
    theatre_name: str
    preferred_show_time: datetime
    max_price: Decimal | None
    status: str
    matched_ticket_id: int | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)