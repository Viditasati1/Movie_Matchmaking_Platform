from fastapi import FastAPI,Depends
from contextlib import asynccontextmanager
from src.utils.db import get_db,engine,Base
from sqlalchemy import text
from src.user.models import User
from src.ticket.models import Ticket
from src.waitlist.models import Waitlist
from src.order.models import Order
from src.user.router import router as user_router
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="This is my movie_matchmaking_platform", lifespan=lifespan)



@app.get("/health")
async def get_health(db=Depends(get_db)):
    await db.execute(text("SELECT 1"))

    return {"status":"ok","db":"connected"}


app.include_router(user_router)

