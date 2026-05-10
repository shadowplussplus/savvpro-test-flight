import sys
import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))

from main import app
from database import Base, get_db
from models import Flight

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_flighthub.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    # Insert flight with 1 seat for testing overbooking
    flight = Flight(
        flight_number="TEST01",
        origin="Lahore",
        origin_code="LHE",
        destination="Karachi",
        destination_code="KHI",
        departure_datetime=datetime.now() + timedelta(days=1),
        duration_minutes=120,
        price_per_seat=15000.0,
        seats_available=1,
        total_seats=60
    )
    db.add(flight)
    db.commit()
    yield
    Base.metadata.drop_all(bind=engine)

def test_flight_listing():
    response = client.get("/flights")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    
    first_flight = data[0]
    expected_keys = ["flight_number", "origin", "origin_code", "destination", "destination_code", "departure_datetime", "price_per_seat", "seats_available", "total_seats"]
    for key in expected_keys:
        assert key in first_flight

def test_overbooking():
    response = client.get("/flights")
    flights = response.json()
    flight_id = flights[0]["id"]
    
    # Book the only seat
    book_response1 = client.post("/bookings", json={
        "flight_id": flight_id,
        "passenger_name": "Test User 1",
        "passport_number": "P123",
        "seat_number": "1A"
    })
    assert book_response1.status_code == 201
    
    # Try to book again
    book_response2 = client.post("/bookings", json={
        "flight_id": flight_id,
        "passenger_name": "Test User 2",
        "passport_number": "P124",
        "seat_number": "1B"
    })
    assert book_response2.status_code == 409
    assert "fully booked" in book_response2.json()["detail"].lower()

def test_missing_fields_validation():
    response = client.post("/bookings", json={})
    assert response.status_code == 422

def test_cancellation_restores_seat():
    # Add a flight with 10 seats
    db = TestingSessionLocal()
    flight = Flight(
        flight_number="TEST02",
        origin="Islamabad",
        origin_code="ISB",
        destination="Lahore",
        destination_code="LHE",
        departure_datetime=datetime.now() + timedelta(days=2),
        duration_minutes=60,
        price_per_seat=10000.0,
        seats_available=10,
        total_seats=60
    )
    db.add(flight)
    db.commit()
    db.refresh(flight)
    flight_id = flight.id
    initial_seats = 10
    db.close()
    
    # Book
    book_response = client.post("/bookings", json={
        "flight_id": flight_id,
        "passenger_name": "Cancel Test",
        "passport_number": "C123",
        "seat_number": "2A"
    })
    assert book_response.status_code == 201
    booking_ref = book_response.json()["booking_reference"]
    
    # Cancel
    cancel_response = client.delete(f"/bookings/{booking_ref}")
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"
    
    # Verify seat restored
    flights_res_after = client.get("/flights")
    flight_after = next(f for f in flights_res_after.json() if f["id"] == flight_id)
    assert flight_after["seats_available"] == initial_seats
