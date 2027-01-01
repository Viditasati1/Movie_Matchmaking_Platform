from fastapi import APIRouter, Depends, status,WebSocket,WebSocketDisconnect, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.user.controller import get_current_user
from src.user.models import User
from src.utils.db import get_db
from src.waitlist import controller
from src.waitlist.dtos import WaitlistCreate, WaitlistResponse
from src.utils.ws_manager import notification_manager
from src.utils.helpers import decode_access_token
router = APIRouter(prefix="/waitlist", tags=["Waitlist"])

ws_router = APIRouter(tags=["WebSocket Notifications"])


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


@ws_router.websocket("/ws/notifications")
async def notifications_ws(websocket: WebSocket, token: str = Query(...)):
    # 1. Token verify karke user_id nikalo
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except Exception:
        await websocket.close(code=1008)  
        return

    # 2. User ko connect karo
    await notification_manager.connect(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        notification_manager.disconnect(user_id, websocket)