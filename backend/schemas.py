"""Pydantic v2 schemas for FlightHub."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum
import re


class BookingStatus(str, Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class FlightResponse(BaseModel):
    id: str
    origin: str
    origin_city: str
    destination: str
    destination_city: str
    departure_dt: datetime
    arrival_dt: datetime
    duration_minutes: int
    airline: str
    aircraft: str
    total_seats: int
    available_seats: int
    price_per_seat: float
    cabin_class: str
    duration_formatted: str = ""
    is_available: bool = True

    model_config = {"from_attributes": True}

    def model_post_init(self, __context):
        h, m = divmod(self.duration_minutes, 60)
        self.duration_formatted = f"{h}h {m:02d}m"
        self.is_available = self.available_seats > 0


class FlightListResponse(BaseModel):
    total: int
    flights: List[FlightResponse]


class BookingCreate(BaseModel):
    flight_id: str = Field(..., description="Flight ID e.g. FH-001")
    passenger_name: str = Field(..., min_length=2, max_length=100)
    passport_number: str = Field(..., min_length=5, max_length=20)
    seat: str = Field(..., description="e.g. 12A")

    @field_validator("passenger_name")
    @classmethod
    def clean_name(cls, v):
        v = v.strip()
        if not re.match(r"^[A-Za-z\s\-'\.]+$", v):
            raise ValueError("Name may only contain letters, spaces, hyphens, apostrophes and dots")
        return v

    @field_validator("passport_number")
    @classmethod
    def clean_passport(cls, v):
        v = v.strip().upper()
        if not re.match(r"^[A-Z0-9]{5,20}$", v):
            raise ValueError("Passport must be 5-20 alphanumeric characters")
        return v

    @field_validator("seat")
    @classmethod
    def clean_seat(cls, v):
        v = v.strip().upper()
        if not re.match(r"^([1-9]|[12][0-9]|30)[A-F]$", v):
            raise ValueError("Seat must be ROW+COL e.g. 12A (rows 1-30, cols A-F)")
        return v


class BookingResponse(BaseModel):
    id: int
    reference: str
    flight_id: str
    passenger_name: str
    passport_number: str
    seat: str
    status: BookingStatus
    booked_at: datetime
    flight: Optional[FlightResponse] = None

    model_config = {"from_attributes": True}


class BookingListResponse(BaseModel):
    total: int
    bookings: List[BookingResponse]


class CancelResponse(BaseModel):
    reference: str
    status: BookingStatus
    message: str


class AvailableSeatsResponse(BaseModel):
    flight_id: str
    available_seats: List[str]
    total_available: int
