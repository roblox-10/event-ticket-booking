from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user, current_user
from app.models import Event
from app.schemas import EventIn, EventOut

# Every event route requires a logged-in user.
router = APIRouter(
    prefix="/api/events", tags=["events"], dependencies=[Depends(current_user)]
)


def ensure_code_is_free(db: Session, code: str) -> None:
    if db.scalar(select(Event).where(Event.code == code)):
        raise HTTPException(409, "Event code already exists")


@router.post(
    "", response_model=EventOut, status_code=201, dependencies=[Depends(admin_user)]
)
def add_event(data: EventIn, db: Session = Depends(get_db)):
    ensure_code_is_free(db, data.code)
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    return event
