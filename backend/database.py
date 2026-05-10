"""
FlightHub Database — SQLite via SQLAlchemy
Single-file database layer: models, engine, session, seed data, helpers.
"""

from datetime import datetime, timedelta
import enum
import os
import random
import string

from sqlalchemy import (
    Column, Integer, String, Float, DateTime,
    ForeignKey, Enum as SAEnum, event, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./flighthub.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, _):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ─── Enums ───

class BookingStatus(str, enum.Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


# ─── Models ───

class Flight(Base):
    __tablename__ = "flights"

    id               = Column(String, primary_key=True)
    origin           = Column(String(3), nullable=False)
    origin_city      = Column(String,    nullable=False)
    destination      = Column(String(3), nullable=False)
    destination_city = Column(String,    nullable=False)
    departure_dt     = Column(DateTime,  nullable=False)
    arrival_dt       = Column(DateTime,  nullable=False)
    duration_minutes = Column(Integer,   nullable=False)
    airline          = Column(String,    nullable=False)
    aircraft         = Column(String,    nullable=False)
    total_seats      = Column(Integer,   nullable=False)
    available_seats  = Column(Integer,   nullable=False)
    price_per_seat   = Column(Float,     nullable=False)
    cabin_class      = Column(String,    default="Economy")

    bookings = relationship("Booking", back_populates="flight")


class Booking(Base):
    __tablename__ = "bookings"

    id              = Column(Integer, primary_key=True, autoincrement=True)
    reference       = Column(String(8), unique=True, nullable=False, index=True)
    flight_id       = Column(String,    ForeignKey("flights.id"), nullable=False)
    passenger_name  = Column(String,    nullable=False)
    passport_number = Column(String,    nullable=False)
    seat            = Column(String,    nullable=False)
    status          = Column(SAEnum(BookingStatus), default=BookingStatus.CONFIRMED, nullable=False)
    booked_at       = Column(DateTime,  default=datetime.utcnow, nullable=False)

    flight = relationship("Flight", back_populates="bookings")


# ─── Helpers ───

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_reference() -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=8))


SEAT_ROWS = list(range(1, 31))
SEAT_COLS = ["A", "B", "C", "D", "E", "F"]


def get_available_seat_labels(flight_id: str, db) -> list:
    booked = (
        db.query(Booking.seat)
        .filter(Booking.flight_id == flight_id, Booking.status == BookingStatus.CONFIRMED)
        .all()
    )
    booked_seats = {b.seat for b in booked}
    return [f"{r}{c}" for r in SEAT_ROWS for c in SEAT_COLS if f"{r}{c}" not in booked_seats]


# ─── Schema ───

def init_db():
    Base.metadata.create_all(bind=engine)


# ─── Seed data ───

FLIGHTS_SEED = [
    ("FH-001","LHR","London",   "DXB","Dubai",        1, 8,420,"Emirates",            "Boeing 777",  180,299.00,"Economy"),
    ("FH-002","DXB","Dubai",    "LHR","London",        1,14,435,"Emirates",            "Boeing 777",  180,319.00,"Economy"),
    ("FH-003","JFK","New York", "LAX","Los Angeles",   1, 6,330,"Delta",               "Airbus A320", 150,189.00,"Economy"),
    ("FH-004","LAX","Los Angeles","JFK","New York",    1,10,320,"Delta",               "Airbus A320", 150,199.00,"Economy"),
    ("FH-005","LHR","London",   "CDG","Paris",         1, 7, 75,"British Airways",     "Airbus A319", 120, 89.00,"Economy"),
    ("FH-006","CDG","Paris",    "LHR","London",        1,12, 80,"Air France",          "Airbus A319", 120, 85.00,"Economy"),
    ("FH-007","SIN","Singapore","SYD","Sydney",        1,22,480,"Singapore Airlines",  "Airbus A380", 200,420.00,"Economy"),
    ("FH-008","SYD","Sydney",   "SIN","Singapore",     2, 6,495,"Qantas",              "Boeing 787",  180,399.00,"Economy"),
    ("FH-009","ISB","Islamabad","DXB","Dubai",         1, 2,210,"PIA",                 "Boeing 777",  160,149.00,"Economy"),
    ("FH-010","DXB","Dubai",    "ISB","Islamabad",     1,16,220,"Emirates",            "Boeing 777",  160,159.00,"Economy"),
    ("FH-011","KHI","Karachi",  "LHR","London",        1, 1,480,"PIA",                 "Boeing 777",  180,359.00,"Economy"),
    ("FH-012","LHR","London",   "JFK","New York",      1,11,435,"British Airways",     "Boeing 747",  200,649.00,"Business"),
    ("FH-013","ISB","Islamabad","KHI","Karachi",       1, 9, 90,"AirSial",             "Airbus A320", 120, 45.00,"Economy"),
    ("FH-014","KHI","Karachi",  "ISB","Islamabad",     1,17, 95,"PIA",                 "Airbus A320", 120, 48.00,"Economy"),
    ("FH-015","ISB","Islamabad","DXB","Dubai",         3, 3,215,"FlyDubai",            "Boeing 737",  140,139.00,"Economy"),
    ("FH-016","DXB","Dubai",    "CDG","Paris",         2,10,390,"Emirates",            "Airbus A380", 220,380.00,"Economy"),
    ("FH-017","JFK","New York", "CDG","Paris",         2, 9,435,"Air France",          "Boeing 787",  200,520.00,"Economy"),
    ("FH-018","SIN","Singapore","LHR","London",        1,23,780,"Singapore Airlines",  "Airbus A380", 200,890.00,"Business"),
    ("FH-019","ISB","Islamabad","KHI","Karachi",       2, 7, 90,"AirSial",             "Airbus A320", 120, 42.00,"Economy"),
    ("FH-020","KHI","Karachi",  "DXB","Dubai",         2, 5,195,"FlyDubai",            "Boeing 737",  140,129.00,"Economy"),
]


def seed_flights():
    db = SessionLocal()
    try:
        if db.query(Flight).count() > 0:
            return
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        for row in FLIGHTS_SEED:
            fid, orig, orig_city, dest, dest_city, offset, hour, dur, airline, aircraft, seats, price, cabin = row
            dep = today + timedelta(days=offset, hours=hour)
            arr = dep + timedelta(minutes=dur)
            db.add(Flight(
                id=fid, origin=orig, origin_city=orig_city,
                destination=dest, destination_city=dest_city,
                departure_dt=dep, arrival_dt=arr, duration_minutes=dur,
                airline=airline, aircraft=aircraft,
                total_seats=seats, available_seats=seats,
                price_per_seat=price, cabin_class=cabin,
            ))
        db.commit()
        print(f"✈  Seeded {len(FLIGHTS_SEED)} flights.")
    finally:
        db.close()
