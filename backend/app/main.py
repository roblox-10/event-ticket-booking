from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, events

Base.metadata.create_all(engine)

app = FastAPI(title="Event Ticket Booking API")
app.include_router(auth.router)
app.include_router(events.router)
