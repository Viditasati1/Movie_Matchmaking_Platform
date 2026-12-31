from fastapi import APIRouter,Depends,status
from sqlalchemy.ext.asyncio import AsyncSession
from src.user.dtos import UpiUpdate
from src.user import controller
from src.user.controller import get_current_user
from src.user.models import User
from src.user.dtos import Useresponse,TokenResponse,Userlogin,UserCreate
from src.utils.db import get_db

router=APIRouter(prefix="/users",tags=["Users"])

@router.post("/signup",response_model=Useresponse,status_code=status.HTTP_201_CREATED)
async def signup(user_data:UserCreate,db:AsyncSession=Depends(get_db)):
    return await controller.signup_controller(user_data,db)


@router.post("/login",response_model=TokenResponse,status_code=status.HTTP_200_OK)
async def login(credentials:Userlogin,db:AsyncSession=Depends(get_db)):
    return await controller.login_controller(credentials,db)


@router.get("/me",response_model=Useresponse,status_code=status.HTTP_200_OK)
async def get_me(current_user:User=Depends(controller.get_current_user)):
    return current_user

@router.patch("/me/upi", status_code=status.HTTP_200_OK)
async def update_upi_id(
    payload: UpiUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await controller.update_upi_controller(payload, current_user, db)