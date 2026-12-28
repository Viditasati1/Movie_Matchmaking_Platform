from datetime import datetime
from pydantic import BaseModel,ConfigDict,EmailStr,Field

class UserCreate(BaseModel):
    name:str
    email:EmailStr
    phone:str
    password:str



class Userlogin(BaseModel):
    email:EmailStr
    password:str



class Useresponse(BaseModel):
    id:int
    name:str
    email:EmailStr
    phone:str
    upi_id: str | None
    created_at:datetime
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

    