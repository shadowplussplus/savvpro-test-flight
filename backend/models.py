from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True, index=True)
    flight_number = Column(String, index=True)
    origin = Column(String, index=True)
    origin_code = Column(String, index=True)
    destination = Column(String, index=True)
    destination_code = Column(String, index=True)
    departure_datetime = Column(DateTime)
    duration_minutes = Column(Integer)
    price_per_seat = Column(Float)
    seats_available = Column(Integer)
    total_seats = Column(Integer, default=60)

    bookings = relationship("Booking", back_populates="flight")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    booking_reference = Column(String, unique=True, index=True)
    flight_id = Column(Integer, ForeignKey("flights.id"))
    passenger_name = Column(String)
    passport_number = Column(String)
    seat_number = Column(String)
    status = Column(String, default="confirmed")
    created_at = Column(DateTime, default=datetime.utcnow)

    flight = relationship("Flight", back_populates="bookings")
