from fastapi import Depends,HTTPException,status
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from sqlalchemy import or_,select
from sqlalchemy.ext.asyncio import AsyncSession
from src.user.dtos import UpiUpdate
from src.user.models import User
from src.user.dtos import UserCreate,Userlogin
from src.utils.db import get_db
from src.utils.helpers import create_access_token,decode_access_token,get_password_hash,verify_password

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload or "sub" not in payload:
        raise HTTPException(401, "Invalid or expired token")

    user_id = int(payload["sub"])
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(401, "User not found")

    return user





async def signup_controller(user_data:UserCreate,db:AsyncSession=Depends(get_db))->User:
    existing = await db.execute(
        select(User).where(
            or_(User.email == user_data.email, User.phone == user_data.phone)
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or phone already registered",
        )



    new_user=User(name=user_data.name,email=user_data.email,phone=user_data.phone,password_hash=get_password_hash(user_data.password))

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

async def login_controller(credentials:Userlogin,db:AsyncSession)->dict:
    result=await db.execute(select(User).where(User.email==credentials.email))
    user=result.scalar_one_or_none()

    if not user or not verify_password(credentials.password,user.password_hash):
        raise HTTPException(401,"Invalid email or password")

    access_token=create_access_token({"sub":str(user.id)})
    return {"access_token":access_token,"token_type":"bearer"}


async def update_upi_controller(
    payload: UpiUpdate,
    current_user: User,
    db: AsyncSession,
) -> dict:
    current_user.upi_id = payload.upi_id
    await db.commit()
    await db.refresh(current_user)
    return {
        "message": "UPI ID updated successfully.",
        "upi_id": current_user.upi_id,
    }


