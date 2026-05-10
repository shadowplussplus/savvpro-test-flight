from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Flight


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
    ]
    db.add_all(flights)
    db.commit()
