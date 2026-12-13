"""Create or promote an admin: python -m app.create_admin <email> <password>

Public registration only creates normal users, so admins are made here.
"""
import sys

from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import User
from app.routers.auth import find_by_email
from app.schemas import UserCreate
from app.security import hash_password


def create_admin(db: Session, email: str, password: str) -> User:
    data = UserCreate(email=email, password=password)
    user = find_by_email(db, data.email)
    if user is None:
        user = User(email=data.email.lower(), password_hash=hash_password(data.password))
        db.add(user)
    user.role = "admin"
    db.commit()
    return user


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python -m app.create_admin <email> <password>")
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        print(f"Admin ready: {create_admin(session, sys.argv[1], sys.argv[2]).email}")
