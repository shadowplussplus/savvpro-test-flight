from contextlib import asynccontextmanager
from datetime import date, datetime, time, timezone
import uuid

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import Base, SessionLocal, engine, get_db
from app.models import Booking, BookingStatus, Flight
from app.schemas import BookingCancelRead, BookingCreate, BookingRead, FlightRead
from app.seed import seed_if_empty


def _new_booking_reference() -> str:
    return f"FH-{uuid.uuid4().hex[:10].upper()}"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(title="FlightHub API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/flights", response_model=list[FlightRead])
def list_flights(
    origin: str | None = None,
    destination: str | None = None,
    departure_date: date | None = Query(None, description="Match flights departing on this UTC calendar date"),
    db: Session = Depends(get_db),
):
    q = select(Flight).order_by(Flight.departure_at.asc())
    if origin:
        o = origin.strip().lower()
        q = q.where(func.lower(Flight.origin) == o)
    if destination:
        d = destination.strip().lower()
        q = q.where(func.lower(Flight.destination) == d)
    if departure_date:
        start = datetime.combine(departure_date, time.min, tzinfo=timezone.utc)
        end = datetime.combine(departure_date, time.max, tzinfo=timezone.utc)
        q = q.where(Flight.departure_at >= start, Flight.departure_at <= end)

    rows = db.execute(q).scalars().all()
    return rows


@app.get("/api/flights/{flight_id}", response_model=FlightRead)
def get_flight(flight_id: int, db: Session = Depends(get_db)):
    flight = db.get(Flight, flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    return flight


@app.post("/api/bookings", response_model=BookingRead, status_code=201)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)):
    flight = db.get(Flight, payload.flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")

    taken = db.execute(
        select(Booking.id).where(
            Booking.flight_id == payload.flight_id,
            Booking.seat_number == payload.seat_number,
            Booking.status == BookingStatus.CONFIRMED,
        )
    ).first()
    if taken:
        raise HTTPException(status_code=409, detail="Seat already booked on this flight")

    if flight.seats_available <= 0:
        raise HTTPException(status_code=409, detail="No seats remaining on this flight")

    booking = Booking(
        reference=_new_booking_reference(),
        flight_id=payload.flight_id,
        passenger_name=payload.passenger_name.strip(),
        passport_number=payload.passport_number.strip(),
        seat_number=payload.seat_number.strip(),
        status=BookingStatus.CONFIRMED,
    )
    flight.seats_available -= 1
    db.add(booking)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not complete booking; please retry")
    db.refresh(booking)
    row = db.execute(
        select(Booking).options(joinedload(Booking.flight)).where(Booking.id == booking.id)
    ).scalar_one()
    return row


@app.get("/api/bookings", response_model=list[BookingRead])
def search_bookings(
    passenger_name: str | None = None,
    reference: str | None = None,
    db: Session = Depends(get_db),
):
    if (passenger_name is None) == (reference is None):
        raise HTTPException(
            status_code=400,
            detail="Provide exactly one of: passenger_name, reference",
        )

    q = select(Booking).options(joinedload(Booking.flight))
    if reference:
        q = q.where(Booking.reference == reference.strip())
    else:
        q = q.where(Booking.passenger_name == passenger_name.strip())

    rows = db.execute(q.order_by(Booking.id.desc())).scalars().unique().all()
    return rows


@app.delete("/api/bookings/{reference}", response_model=BookingCancelRead)
def cancel_booking(reference: str, db: Session = Depends(get_db)):
    ref = reference.strip()
    booking = db.execute(
        select(Booking).options(joinedload(Booking.flight)).where(Booking.reference == ref)
    ).scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status == BookingStatus.CANCELLED:
        raise HTTPException(status_code=409, detail="Booking already cancelled")

    booking.status = BookingStatus.CANCELLED
    booking.flight.seats_available = min(
        booking.flight.total_seats,
        booking.flight.seats_available + 1,
    )
    db.commit()
    db.refresh(booking.flight)
    return BookingCancelRead(
        reference=booking.reference,
        status=booking.status,
        seats_available_on_flight=booking.flight.seats_available,
    )
