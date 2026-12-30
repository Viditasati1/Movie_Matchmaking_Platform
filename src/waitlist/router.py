from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.user.controller import get_current_user
from src.user.models import User
from src.utils.db import get_db
from src.waitlist import controller
from src.waitlist.dtos import WaitlistCreate, WaitlistResponse

router = APIRouter(prefix="/waitlist", tags=["Waitlist"])


@router.post("/", response_model=WaitlistResponse, status_code=status.HTTP_201_CREATED)
async def join_waitlist(
    payload: WaitlistCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.join_waitlist_controller(payload, current_user, db)


@router.get("/my", response_model=list[WaitlistResponse], status_code=status.HTTP_200_OK)
async def get_my_waitlist(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.get_my_waitlist_controller(current_user, db)


@router.patch(
    "/{waitlist_id}/cancel",
    response_model=WaitlistResponse,
    status_code=status.HTTP_200_OK,
)
async def cancel_waitlist(
    waitlist_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.cancel_waitlist_controller(waitlist_id, current_user, db)