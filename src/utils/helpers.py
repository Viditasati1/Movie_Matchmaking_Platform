from pwdlib import PasswordHash
from datetime import datetime,timedelta,timezone
from jose import JWTError,jwt
from src.utils.settings import settings
password_hash=PasswordHash.recommended()

def get_password_hash(password):
     return password_hash.hash(password)


def verify_password(plain_password,hashed_password):
     return password_hash.verify(plain_password,hashed_password)


def create_access_token(data:dict)->str:
     to_encode=data.copy()
     expire=datetime.now(timezone.utc)+timedelta(minutes=settings.EXP_TIME)
     to_encode.update({"exp":expire})
     return jwt.encode(to_encode,settings.SECRET_KEY,settings.ALGORITHM)



def decode_access_token(token:str)->dict|None:
     try:
          return jwt.decode(token,settings.SECRET_KEY,settings.ALGORITHM)

     except JWTError:
          return None


     

