from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Flight


def seed_if_empty(db: Session) -> None:
    existing = db.execute(select(Flight.id).limit(1)).scalar_one_or_none()
    if existing is not None:
        return

    utc = timezone.utc
    base = datetime(2026, 6, 1, 8, 0, tzinfo=utc)

    flights = [
        Flight(
            origin="NYC",
            destination="LON",
            departure_at=base,
            duration_minutes=420,
            price_per_seat=Decimal("549.00"),
            total_seats=180,
            seats_available=180,
        ),
        Flight(
            origin="NYC",
            destination="PAR",
            departure_at=base + timedelta(hours=3),
            duration_minutes=390,
            price_per_seat=Decimal("499.00"),
            total_seats=160,
            seats_available=160,
        ),
        Flight(
            origin="LON",
            destination="NYC",
            departure_at=base + timedelta(days=1, hours=10),
            duration_minutes=435,
            price_per_seat=Decimal("589.00"),
            total_seats=200,
            seats_available=200,
        ),
        Flight(
            origin="PAR",
            destination="BER",
            departure_at=base + timedelta(days=2),
            duration_minutes=110,
            price_per_seat=Decimal("129.00"),
            total_seats=120,
            seats_available=3,
        ),
        Flight(
            origin="BER",
            destination="ROM",
            departure_at=base + timedelta(days=3, hours=14),
            duration_minutes=145,
            price_per_seat=Decimal("159.00"),
            total_seats=140,
            seats_available=140,
        ),
        Flight(
            origin="DXB",
            destination="SIN",
            departure_at=base + timedelta(days=4, hours=22),
            duration_minutes=470,
            price_per_seat=Decimal("799.00"),
            total_seats=300,
            seats_available=300,
        ),
        # Extra routes / dates for search & filter demos
        Flight(
            origin="LAX",
            destination="SFO",
            departure_at=base.replace(hour=14, minute=30),
            duration_minutes=95,
            price_per_seat=Decimal("89.00"),
            total_seats=150,
            seats_available=150,
        ),
        Flight(
            origin="TOR",
            destination="YVR",
            departure_at=base + timedelta(days=1, hours=6),
            duration_minutes=330,
            price_per_seat=Decimal("319.00"),
            total_seats=178,
            seats_available=178,
        ),
        Flight(
            origin="MIA",
            destination="MAD",
            departure_at=base + timedelta(days=5, hours=19),
            duration_minutes=495,
            price_per_seat=Decimal("629.00"),
            total_seats=220,
            seats_available=220,
        ),
        Flight(
            origin="SYD",
            destination="AKL",
            departure_at=datetime(2026, 6, 15, 21, 45, tzinfo=utc),
            duration_minutes=190,
            price_per_seat=Decimal("415.00"),
            total_seats=190,
            seats_available=190,
        ),
        Flight(
            origin="NYC",
            destination="LON",
            departure_at=datetime(2026, 6, 10, 22, 15, tzinfo=utc),
            duration_minutes=415,
            price_per_seat=Decimal("599.00"),
            total_seats=180,
            seats_available=180,
        ),
    ]

    db.add_all(flights)
    db.flush()

    # Helper to grab flight by list index (stable insert order above).
    def fid(idx: int) -> int:
        return flights[idx].id

    dummy_bookings = [
        Booking(
            reference="FH-DUMMY-NYC-4A",
            flight_id=fid(0),
            passenger_name="Sara Ahmed",
            passport_number="UK44556677",
            seat_number="4A",
            status=BookingStatus.CONFIRMED,
        ),
        Booking(
            reference="FH-DUMMY-NYC-7C",
            flight_id=fid(0),
            passenger_name="James Okonkwo",
            passport_number="NG22334455",
            seat_number="7C",
            status=BookingStatus.CONFIRMED,
        ),
        Booking(
            reference="FH-DUMMY-LON-12B",
            flight_id=fid(2),
            passenger_name="Marco Rossi",
            passport_number="IT88776655",
            seat_number="12B",
            status=BookingStatus.CONFIRMED,
        ),
        Booking(
            reference="FH-DUMMY-DXB-31K",
            flight_id=fid(5),
            passenger_name="Li Wei",
            passport_number="CN66112233",
            seat_number="31K",
            status=BookingStatus.CONFIRMED,
        ),
        Booking(
            reference="FH-DUMMY-TOR-3F",
            flight_id=fid(7),
            passenger_name="Ava Tremblay",
            passport_number="CA99887766",
            seat_number="3F",
            status=BookingStatus.CONFIRMED,
        ),
        # Cancelled record: seat never counted as sold (demo lookup only).
        Booking(
            reference="FH-DUMMY-CANCELLED",
            flight_id=fid(4),
            passenger_name="Priya Nair",
            passport_number="IN55443322",
            seat_number="5F",
            status=BookingStatus.CANCELLED,
        ),
    ]

    seat_deltas = {
        fid(0): 2,
        fid(2): 1,
        fid(5): 1,
        fid(7): 1,
    }
    for flight in flights:
        dec = seat_deltas.get(flight.id, 0)
        if dec:
            flight.seats_available -= dec

    db.add_all(dummy_bookings)
    db.commit()
