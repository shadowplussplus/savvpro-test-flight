from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models import BookingStatus


class FlightBase(BaseModel):
    origin: str
    destination: str
    departure_at: datetime
    duration_minutes: int = Field(ge=1)
    price_per_seat: Decimal = Field(ge=0)
    total_seats: int = Field(ge=1)
    seats_available: int = Field(ge=0)


class FlightRead(FlightBase):
    id: int

    model_config = {"from_attributes": True}


class BookingCreate(BaseModel):
    flight_id: int = Field(ge=1)
    passenger_name: str = Field(min_length=1, max_length=256)
    passport_number: str = Field(min_length=1, max_length=64)
    seat_number: str = Field(min_length=1, max_length=16)

    @field_validator("passenger_name", "passport_number", "seat_number")
    @classmethod
    def strip_nonempty(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("must not be empty")
        return s


class BookingRead(BaseModel):
    reference: str
    passenger_name: str
    passport_number: str
    seat_number: str
    status: BookingStatus
    flight: FlightRead

    model_config = {"from_attributes": True}


class BookingCancelRead(BaseModel):
    reference: str
    status: BookingStatus
    seats_available_on_flight: int
