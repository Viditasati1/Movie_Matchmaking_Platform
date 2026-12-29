from sqlalchemy import Column, Integer,String,DateTime,Boolean,func

from src.utils.db import Base


class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True)
    name=Column(String,nullable=False)
    email=Column(String,nullable=False)
    phone=Column(String,nullable=False)
    password_hash=Column(String,nullable=False)
    upi_id=Column(String,nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )




