"""API tests including business rules for bookings."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Booking, BookingStatus, Flight


def _full_par_ber_flight(db: Session) -> Flight:
    flight = db.execute(
        select(Flight).where(Flight.origin == "PAR", Flight.destination == "BER")
    ).scalar_one()
    while flight.seats_available > 0:
        flight.seats_available -= 1
    db.commit()
    db.refresh(flight)
    return flight


def test_booking_rejected_when_no_seats_remaining(client):
    """Business rule: staff cannot book when inventory is exhausted."""
    db = SessionLocal()
    try:
        flight = _full_par_ber_flight(db)
    finally:
        db.close()

    res = client.post(
        "/api/bookings",
        json={
            "flight_id": flight.id,
            "passenger_name": "Alex Rivera",
            "passport_number": "X1234567",
            "seat_number": "1A",
        },
    )
    assert res.status_code == 409
    assert "seat" in res.json()["detail"].lower() or "remaining" in res.json()["detail"].lower()


def test_duplicate_active_seat_conflict(client):
    db = SessionLocal()
    try:
        lon_nyc = db.execute(
            select(Flight).where(Flight.origin == "LON", Flight.destination == "NYC")
        ).scalar_one()
        fid = lon_nyc.id
    finally:
        db.close()

    payload = {
        "flight_id": fid,
        "passenger_name": "Jamie Doe",
        "passport_number": "P998877",
        "seat_number": "7C",
    }
    first = client.post("/api/bookings", json=payload)
    assert first.status_code == 201

    dup = client.post(
        "/api/bookings",
        json={
            **payload,
            "passenger_name": "Someone Else",
            "passport_number": "P111111",
        },
    )
    assert dup.status_code == 409


def test_cancel_restores_seat_inventory(client):
    db = SessionLocal()
    try:
        lon_nyc = db.execute(
            select(Flight).where(Flight.origin == "LON", Flight.destination == "NYC")
        ).scalar_one()
        before = lon_nyc.seats_available
        fid = lon_nyc.id
    finally:
        db.close()

    book = client.post(
        "/api/bookings",
        json={
            "flight_id": fid,
            "passenger_name": "Taylor Smith",
            "passport_number": "S7654321",
            "seat_number": "9F",
        },
    )
    assert book.status_code == 201
    ref = book.json()["reference"]

    cancel = client.delete(f"/api/bookings/{ref}")
    assert cancel.status_code == 200
    assert cancel.json()["seats_available_on_flight"] == before

    db = SessionLocal()
    try:
        booking = db.execute(select(Booking).where(Booking.reference == ref)).scalar_one()
        assert booking.status == BookingStatus.CANCELLED
    finally:
        db.close()


def test_bookings_lookup_requires_single_identifier(client):
    r = client.get("/api/bookings")
    assert r.status_code == 400
