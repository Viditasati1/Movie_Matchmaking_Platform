from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.ticket import controller
from src.ticket.dtos import TicketCreate, TicketResponse,TicketPublicResponse
from src.user.controller import get_current_user
from src.user.models import User
from src.utils.db import get_db

router = APIRouter(prefix="/tickets", tags=["Tickets"])

@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.create_ticket_controller(ticket_data, current_user, db)


@router.get("/", response_model=list[TicketPublicResponse], status_code=status.HTTP_200_OK)
async def list_tickets(
    movie_name: str | None = Query(default=None),
    theatre_name: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await controller.list_tickets_controller(db, movie_name, theatre_name)


@router.post("/{ticket_id}/lock", response_model=TicketResponse, status_code=status.HTTP_200_OK)
async def lock_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.lock_ticket_controller(ticket_id, current_user, db)



@router.get("/{ticket_id}/details", response_model=TicketResponse, status_code=status.HTTP_200_OK)
async def get_ticket_details(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.get_ticket_details_controller(ticket_id, current_user, db)
