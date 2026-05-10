"""Bookings router.

Overbooking policy: Hard block. If available_seats == 0 → HTTP 409.
Seat-level uniqueness: same seat on same flight (confirmed) → HTTP 409.
On cancel: available_seats += 1, capped at total_seats.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from database import get_db, Flight, Booking, BookingStatus, generate_reference, get_available_seat_labels
from schemas import (
    BookingCreate, BookingResponse, BookingListResponse,
    CancelResponse, BookingStatus as SchemaBStatus,
)

router = APIRouter()


def _resp(b): return BookingResponse.model_validate(b)


@router.post("", response_model=BookingResponse, status_code=201, summary="Book a flight")
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)):
    flight = db.query(Flight).filter(Flight.id == payload.flight_id.upper()).first()
    if not flight:
        raise HTTPException(404, f"Flight '{payload.flight_id}' not found")

    if flight.available_seats <= 0:
        raise HTTPException(409, "This flight is fully booked. No seats are available.")

    seat_taken = db.query(Booking).filter(
        Booking.flight_id == flight.id,
        Booking.seat == payload.seat,
        Booking.status == BookingStatus.CONFIRMED,
    ).first()
    if seat_taken:
        raise HTTPException(409, f"Seat {payload.seat} is already booked on this flight. Please choose another seat.")

    if payload.seat not in get_available_seat_labels(flight.id, db):
        raise HTTPException(422, f"Seat {payload.seat} is not available on this flight.")

    ref = _unique_ref(db)
    booking = Booking(
        reference=ref,
        flight_id=flight.id,
        passenger_name=payload.passenger_name.strip(),
        passport_number=payload.passport_number.upper().strip(),
        seat=payload.seat,
        status=BookingStatus.CONFIRMED,
    )
    db.add(booking)
    flight.available_seats -= 1
    db.commit()
    db.refresh(booking)
    return _resp(booking)


@router.get("", response_model=BookingListResponse, summary="Search bookings")
def search_bookings(
    passenger_name: Optional[str] = Query(None),
    reference: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    if not passenger_name and not reference:
        raise HTTPException(400, "Provide at least one of: 'passenger_name' or 'reference'")

    q = db.query(Booking)
    if reference:
        q = q.filter(func.upper(Booking.reference) == reference.upper())
    else:
        q = q.filter(Booking.passenger_name.ilike(f"%{passenger_name}%"))

    bookings = q.order_by(Booking.booked_at.desc()).all()
    return BookingListResponse(total=len(bookings), bookings=[_resp(b) for b in bookings])


@router.get("/{reference}", response_model=BookingResponse, summary="Get booking")
def get_booking(reference: str, db: Session = Depends(get_db)):
    b = db.query(Booking).filter(func.upper(Booking.reference) == reference.upper()).first()
    if not b:
        raise HTTPException(404, f"Booking '{reference}' not found")
    return _resp(b)


@router.delete("/{reference}/cancel", response_model=CancelResponse, summary="Cancel booking")
def cancel_booking(reference: str, db: Session = Depends(get_db)):
    b = db.query(Booking).filter(func.upper(Booking.reference) == reference.upper()).first()
    if not b:
        raise HTTPException(404, f"Booking '{reference}' not found")
    if b.status == BookingStatus.CANCELLED:
        raise HTTPException(409, "This booking is already cancelled")

    b.status = BookingStatus.CANCELLED
    b.flight.available_seats = min(b.flight.available_seats + 1, b.flight.total_seats)
    db.commit()

    return CancelResponse(
        reference=b.reference,
        status=SchemaBStatus.CANCELLED,
        message=f"Booking {b.reference} has been successfully cancelled. Seat {b.seat} is now available.",
    )


def _unique_ref(db: Session) -> str:
    for _ in range(10):
        ref = generate_reference()
        if not db.query(Booking).filter(Booking.reference == ref).first():
            return ref
    raise HTTPException(500, "Failed to generate unique reference, try again.")
