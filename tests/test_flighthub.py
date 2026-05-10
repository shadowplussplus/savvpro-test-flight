"""
FlightHub Test Suite
====================
Covers: flight listing, search, booking creation (business rules),
        booking retrieval, cancellation, and edge-case validation.

Run:  pytest tests/ -v

Windows note: the DB is placed in tempfile.gettempdir() to avoid the
WinError 32 file-lock that occurs when SQLite sits in the project CWD
and the engine hasn't been disposed before teardown.
"""

import sys, os, gc, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# ── Use OS temp dir so the file is never locked by the project process ──
TEST_DB_FILE = os.path.join(tempfile.gettempdir(), "test_flighthub.db")
TEST_DB_URL  = f"sqlite:///{TEST_DB_FILE}"

import database as db_module
from database import Base, get_db


# ──────────────────────────── Fixtures ────────────────────────────

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """
    Isolated session-scoped DB fixture.
    - Patches db_module.engine + SessionLocal so every import of `database`
      in the app uses the test engine during the test run.
    - Disposes the engine explicitly on teardown (critical on Windows).
    """
    # Remove any leftover from a previous crashed run
    if os.path.exists(TEST_DB_FILE):
        try:
            os.remove(TEST_DB_FILE)
        except PermissionError:
            pass

    test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
    TestSession  = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    # Patch module-level globals BEFORE creating tables or seeding
    original_engine  = db_module.engine
    original_session = db_module.SessionLocal
    db_module.engine       = test_engine
    db_module.SessionLocal = TestSession

    Base.metadata.create_all(bind=test_engine)
    db_module.seed_flights()

    yield TestSession

    # ── Teardown ──────────────────────────────────────────────────
    # Restore originals first so nothing can open new test-engine connections
    db_module.engine       = original_engine
    db_module.SessionLocal = original_session

    # Dispose releases all pooled SQLite file handles (required on Windows)
    test_engine.dispose()
    gc.collect()

    try:
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)
    except PermissionError:
        pass  # non-fatal; OS temp dir is cleaned on next reboot


@pytest.fixture(scope="session")
def client(setup_test_db):
    TestSession = setup_test_db
    from main import app

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


# ──────────────────────────── Health ────────────────────────────

class TestHealth:
    def test_health_check(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


# ──────────────────────────── Flights ────────────────────────────

class TestFlights:
    def test_list_all_flights_returns_20(self, client):
        r = client.get("/api/flights")
        assert r.status_code == 200
        data = r.json()
        assert data["total"] == 20
        assert len(data["flights"]) == 20

    def test_flight_has_required_fields(self, client):
        r = client.get("/api/flights")
        f = r.json()["flights"][0]
        required = {
            "id", "origin", "destination", "departure_dt",
            "duration_minutes", "price_per_seat",
            "available_seats", "airline", "duration_formatted",
        }
        assert required.issubset(f.keys())

    def test_search_by_origin(self, client):
        r = client.get("/api/flights?origin=ISB")
        assert r.status_code == 200
        flights = r.json()["flights"]
        assert all(f["origin"] == "ISB" for f in flights)
        assert len(flights) >= 1

    def test_search_by_destination(self, client):
        r = client.get("/api/flights?destination=DXB")
        assert r.status_code == 200
        flights = r.json()["flights"]
        assert all(f["destination"] == "DXB" for f in flights)

    def test_search_by_origin_and_destination(self, client):
        r = client.get("/api/flights?origin=ISB&destination=DXB")
        assert r.status_code == 200
        flights = r.json()["flights"]
        assert all(f["origin"] == "ISB" and f["destination"] == "DXB" for f in flights)

    def test_search_no_results_returns_empty_list(self, client):
        r = client.get("/api/flights?origin=ZZZ&destination=QQQ")
        assert r.status_code == 200
        data = r.json()
        assert data["total"] == 0
        assert data["flights"] == []

    def test_get_single_flight(self, client):
        r = client.get("/api/flights/FH-001")
        assert r.status_code == 200
        assert r.json()["id"] == "FH-001"

    def test_get_nonexistent_flight_returns_404(self, client):
        r = client.get("/api/flights/FH-999")
        assert r.status_code == 404

    def test_duration_formatted_correctly(self, client):
        r = client.get("/api/flights/FH-001")
        # FH-001 is 420 minutes = 7h 00m
        assert r.json()["duration_formatted"] == "7h 00m"

    def test_get_available_seats(self, client):
        r = client.get("/api/flights/FH-001/seats")
        assert r.status_code == 200
        data = r.json()
        assert data["flight_id"] == "FH-001"
        assert len(data["available_seats"]) > 0

    def test_routes_endpoint(self, client):
        r = client.get("/api/flights/routes")
        assert r.status_code == 200
        assert "airports" in r.json()


# ──────────────────────────── Bookings — Business Rules ────────────────────────────

class TestBookingBusinessRules:
    """
    Core business-rule tests — verifying logic, not just HTTP plumbing.
    """

    def test_successful_booking_returns_201_with_reference(self, client):
        """A valid booking must return 201 and an 8-char reference."""
        r = client.post("/api/bookings", json={
            "flight_id": "FH-003",
            "passenger_name": "Alice Johnson",
            "passport_number": "AB123456",
            "seat": "5A",
        })
        assert r.status_code == 201
        data = r.json()
        assert len(data["reference"]) == 8
        assert data["status"] == "confirmed"
        assert data["seat"] == "5A"
        assert data["passenger_name"] == "Alice Johnson"

    def test_duplicate_seat_booking_is_rejected(self, client):
        """
        BUSINESS RULE: booking the same seat twice on the same flight → 409.
        """
        r1 = client.post("/api/bookings", json={
            "flight_id": "FH-004",
            "passenger_name": "Bob Smith",
            "passport_number": "CD987654",
            "seat": "10B",
        })
        assert r1.status_code == 201

        r2 = client.post("/api/bookings", json={
            "flight_id": "FH-004",
            "passenger_name": "Carol White",
            "passport_number": "EF112233",
            "seat": "10B",   # same seat!
        })
        assert r2.status_code == 409
        assert "already booked" in r2.json()["detail"].lower()

    def test_overbooking_rejected_when_no_seats(self, client, setup_test_db):
        """
        BUSINESS RULE: booking when available_seats == 0 → 409.
        """
        from database import Flight
        with setup_test_db() as s:
            f = s.query(Flight).filter(Flight.id == "FH-014").first()
            if f:
                f.available_seats = 0
                s.commit()

        r = client.post("/api/bookings", json={
            "flight_id": "FH-014",
            "passenger_name": "David Lee",
            "passport_number": "GH445566",
            "seat": "1A",
        })
        assert r.status_code == 409
        assert "fully booked" in r.json()["detail"].lower()

    def test_cancellation_restores_seat_count(self, client):
        """
        BUSINESS RULE: cancelling a booking must restore available_seats by 1.
        """
        initial = client.get("/api/flights/FH-005").json()["available_seats"]

        book_r = client.post("/api/bookings", json={
            "flight_id": "FH-005",
            "passenger_name": "Eve Davis",
            "passport_number": "IJ778899",
            "seat": "2C",
        })
        assert book_r.status_code == 201
        ref = book_r.json()["reference"]

        after_book = client.get("/api/flights/FH-005").json()["available_seats"]
        assert after_book == initial - 1

        cancel_r = client.delete(f"/api/bookings/{ref}/cancel")
        assert cancel_r.status_code == 200
        assert cancel_r.json()["status"] == "cancelled"

        after_cancel = client.get("/api/flights/FH-005").json()["available_seats"]
        assert after_cancel == initial

    def test_cancelling_already_cancelled_booking_returns_409(self, client):
        """BUSINESS RULE: double-cancellation → 409."""
        book_r = client.post("/api/bookings", json={
            "flight_id": "FH-006",
            "passenger_name": "Frank Miller",
            "passport_number": "KL001122",
            "seat": "3D",
        })
        ref = book_r.json()["reference"]

        client.delete(f"/api/bookings/{ref}/cancel")
        r = client.delete(f"/api/bookings/{ref}/cancel")
        assert r.status_code == 409
        assert "already cancelled" in r.json()["detail"].lower()

    def test_booking_nonexistent_flight_returns_404(self, client):
        r = client.post("/api/bookings", json={
            "flight_id": "FH-999",
            "passenger_name": "Ghost User",
            "passport_number": "ZZ000000",
            "seat": "1A",
        })
        assert r.status_code == 404

    def test_invalid_seat_format_returns_422(self, client):
        r = client.post("/api/bookings", json={
            "flight_id": "FH-007",
            "passenger_name": "Isla Turner",
            "passport_number": "MN334455",
            "seat": "99Z",  # invalid: row > 30, col > F
        })
        assert r.status_code == 422

    def test_short_passenger_name_returns_422(self, client):
        r = client.post("/api/bookings", json={
            "flight_id": "FH-007",
            "passenger_name": "X",
            "passport_number": "MN334455",
            "seat": "4A",
        })
        assert r.status_code == 422

    def test_booking_generates_unique_references(self, client):
        """Two bookings on the same flight must have different references."""
        base = {"flight_id": "FH-008", "passenger_name": "Jane Doe", "passport_number": "OP556677"}
        r1 = client.post("/api/bookings", json={**base, "seat": "6A"})
        r2 = client.post("/api/bookings", json={**base, "seat": "6B"})
        assert r1.status_code == 201
        assert r2.status_code == 201
        assert r1.json()["reference"] != r2.json()["reference"]


# ──────────────────────────── Booking Retrieval ────────────────────────────

class TestBookingRetrieval:
    def test_search_by_reference(self, client):
        r_book = client.post("/api/bookings", json={
            "flight_id": "FH-009",
            "passenger_name": "Carlos Ruiz",
            "passport_number": "QR889900",
            "seat": "7E",
        })
        ref = r_book.json()["reference"]
        r = client.get(f"/api/bookings?reference={ref}")
        assert r.status_code == 200
        assert r.json()["total"] == 1
        assert r.json()["bookings"][0]["reference"] == ref

    def test_search_by_passenger_name_partial(self, client):
        r = client.get("/api/bookings?passenger_name=Carlos")
        assert r.status_code == 200
        assert r.json()["total"] >= 1

    def test_search_without_params_returns_400(self, client):
        r = client.get("/api/bookings")
        assert r.status_code == 400

    def test_get_booking_by_reference_directly(self, client):
        r_book = client.post("/api/bookings", json={
            "flight_id": "FH-010",
            "passenger_name": "Maria Santos",
            "passport_number": "ST112233",
            "seat": "8F",
        })
        ref = r_book.json()["reference"]
        r = client.get(f"/api/bookings/{ref}")
        assert r.status_code == 200
        data = r.json()
        assert data["passenger_name"] == "Maria Santos"
        assert data["seat"] == "8F"

    def test_booking_response_includes_flight_details(self, client):
        seats = client.get("/api/flights/FH-001/seats").json()["available_seats"]
        seat  = seats[0]
        ref   = client.post("/api/bookings", json={
            "flight_id": "FH-001",
            "passenger_name": "Nina Patel",
            "passport_number": "UV334455",
            "seat": seat,
        }).json()["reference"]

        detail = client.get(f"/api/bookings/{ref}").json()
        assert detail["flight"] is not None
        assert detail["flight"]["id"] == "FH-001"

    def test_get_nonexistent_booking_returns_404(self, client):
        r = client.get("/api/bookings/XXXXXXXX")
        assert r.status_code == 404
