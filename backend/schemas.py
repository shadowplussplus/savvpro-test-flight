from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List

class FlightOut(BaseModel):
    id: int
    flight_number: str
    origin: str
    origin_code: str
    destination: str
    destination_code: str
    departure_datetime: datetime
    duration_minutes: int
    price_per_seat: float
    seats_available: int
    total_seats: int

    model_config = ConfigDict(from_attributes=True)

class BookingCreate(BaseModel):
    flight_id: int
    passenger_name: str
    passport_number: str
    seat_number: str

class BookingOut(BaseModel):
    id: int
    booking_reference: str
    flight_id: int
    passenger_name: str
    passport_number: str
    seat_number: str
    status: str
    created_at: datetime
    flight: FlightOut

    model_config = ConfigDict(from_attributes=True)

class SeatStatus(BaseModel):
    seat: str
    status: str

class SeatMapResponse(BaseModel):
    flight_id: int
    seats: List[SeatStatus]

class SearchParams(BaseModel):
    origin: Optional[str] = None
    destination: Optional[str] = None
    date: Optional[str] = None

class MessageResponse(BaseModel):
    message: str
