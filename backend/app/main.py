from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app.routers import auth, bookings, events
from app.services import BookingError

Base.metadata.create_all(engine)

app = FastAPI(title="Event Ticket Booking API")
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
app.include_router(bookings.router)


@app.exception_handler(BookingError)
def booking_rule_broken(request: Request, error: BookingError):
    return JSONResponse(status_code=409, content={"detail": str(error)})
