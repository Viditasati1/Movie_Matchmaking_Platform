from datetime import datetime
from pydantic import BaseModel,ConfigDict,EmailStr,Field,field_validator
import re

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
    created_at:datetime
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"



class UpiUpdate(BaseModel):
    upi_id: str = Field(..., min_length=5, max_length=100)

    @field_validator("upi_id")
    @classmethod
    def validate_upi(cls, v: str) -> str:
        pattern = r"^[\w.\-]{2,256}@[a-zA-Z]{2,64}$"
        if not re.match(pattern, v.strip()):
            raise ValueError("Invalid UPI ID format (e.g., name@okaxis)")
        return v.strip().lower()    

    

