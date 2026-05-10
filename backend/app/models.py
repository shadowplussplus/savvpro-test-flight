import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class BookingStatus(str, enum.Enum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class Flight(Base):
    __tablename__ = "flights"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    origin: Mapped[str] = mapped_column(String(64), index=True)
    destination: Mapped[str] = mapped_column(String(64), index=True)
    departure_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration_minutes: Mapped[int] = mapped_column()
    price_per_seat: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    total_seats: Mapped[int] = mapped_column()
    seats_available: Mapped[int] = mapped_column()

    bookings: Mapped[list["Booking"]] = relationship(back_populates="flight")


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (UniqueConstraint("reference", name="uq_booking_reference"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    reference: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    flight_id: Mapped[int] = mapped_column(ForeignKey("flights.id"), index=True)
    passenger_name: Mapped[str] = mapped_column(String(256), index=True)
    passport_number: Mapped[str] = mapped_column(String(64))
    seat_number: Mapped[str] = mapped_column(String(16))
    status: Mapped[BookingStatus] = mapped_column(
        SAEnum(BookingStatus, native_enum=False, length=16),
        default=BookingStatus.CONFIRMED,
    )

    flight: Mapped["Flight"] = relationship(back_populates="bookings")
