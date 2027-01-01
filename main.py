from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from src.utils.db import get_db, engine, Base
from src.utils.scheduler import start_scheduler, shutdown_scheduler  # <-- 1. Import add karo
from sqlalchemy import text
from src.user.models import User
from src.ticket.models import Ticket
from src.waitlist.models import Waitlist
from src.order.models import Order
from src.user.router import router as user_router
from src.ticket.router import router as ticket_router
from src.order.router import router as order_router
from src.waitlist.router import router as waitlist_router
from src.waitlist.router import ws_router
from fastapi.middleware.cors import CORSMiddleware





@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    start_scheduler()       # <-- 2. Server start par chalu karo
    yield
    shutdown_scheduler()    # <-- 3. Server band par cleanly stop karo


app = FastAPI(title="This is my movie_matchmaking_platform", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def get_health(db=Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "db": "connected"}


app.include_router(user_router)
app.include_router(ticket_router)
app.include_router(order_router)
app.include_router(waitlist_router)
app.include_router(ws_router)

