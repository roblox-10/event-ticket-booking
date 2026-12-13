from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import User
from app.schemas import UserCreate, UserOut
from app.security import hash_password

Base.metadata.create_all(engine)

app = FastAPI(title="Event Ticket Booking API")


@app.post("/api/auth/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    user = User(email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    db.commit()
    return user
