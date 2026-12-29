from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel,ConfigDict,Field

class TicketCreate(BaseModel):
    movie_name:str
    theatre_name:str
    show_time:datetime
    seat_numbers:str
    booking_id:str
    price:Decimal
    proof_url:str


class TicketPublicResponse(BaseModel):
    id: int
    seller_id: int
    movie_name: str
    theatre_name: str
    show_time: datetime
    seat_numbers: str
    price: Decimal
    status: str
    locked_by: int | None
    locked_until: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketResponse(TicketPublicResponse):
    booking_id: str
    proof_url: str