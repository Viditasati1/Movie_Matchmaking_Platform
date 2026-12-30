from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class WaitlistCreate(BaseModel):
    movie_name: str = Field(..., min_length=1, max_length=200)
    city: str = Field(..., min_length=2, max_length=100)
    max_price: Decimal = Field(..., gt=0)


class WaitlistResponse(BaseModel):
    id: int
    user_id: int
    movie_name: str
    city: str
    max_price: Decimal
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)