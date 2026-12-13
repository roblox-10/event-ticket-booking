from datetime import datetime, timezone
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StrictInt,
    StringConstraints,
    field_serializer,
    field_validator,
)
from typing_extensions import Annotated

from app.time import to_naive_utc



def iso_utc(value: datetime) -> str:
    return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def fits_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password is too long")
        return value


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=72)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EventIn(BaseModel):
    code: Text
    name: Text
    venue: Text
    category: Text
    starts_at: datetime
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    seats_available: StrictInt = Field(ge=0, le=1_000_000)

    @field_validator("code")
    @classmethod
    def normalise_code(cls, value: str) -> str:
        return value.upper()

    @field_validator("category")
    @classmethod
    def normalise_category(cls, value: str) -> str:
        return value.lower()

    @field_validator("starts_at")
    @classmethod
    def store_as_utc(cls, value: datetime) -> datetime:
        return to_naive_utc(value)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: Decimal
    seats_available: int

    @field_serializer("starts_at")
    def mark_as_utc(self, value: datetime) -> str:
        return iso_utc(value)

    @field_serializer("price")
    def price_as_number(self, value: Decimal) -> float:
        return float(value)


class BookingIn(BaseModel):
    tickets: StrictInt = Field(ge=1)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event: EventOut
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str

    @field_serializer("booked_at")
    def mark_as_utc(self, value: datetime) -> str:
        return iso_utc(value)

    @field_serializer("total_price")
    def total_as_number(self, value: Decimal) -> float:
        return float(value)


class SeatsIn(BaseModel):
    seats: StrictInt = Field(ge=1, le=1_000_000)
