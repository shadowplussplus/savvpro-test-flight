# FlightHub — Architecture

## Purpose

FlightHub is a small internal tool for a travel agency: search flights, book seats, list bookings, and cancel bookings. No payments; bookings confirm immediately. Everything runs locally with SQLite.

---

## Stack

| Layer | Technology |
|-------|------------|
| API | Python 3.11+, FastAPI |
| Persistence | SQLite via SQLAlchemy 2.x |
| Frontend | Node.js, Express (static HTML + vanilla JS) |

---

## Deliberate ambiguity resolutions

### 1. Overbooking (“handle overbooking appropriately”)

**Decision:** The system **never** allocates more seats than the flight has. Seat inventory is maintained with an atomic **check-and-decrement** on `Flight.seats_available` inside a single database transaction.

**Rules:**

- Before inserting a booking, the API verifies `seats_available > 0`.
- The booking insert and `seats_available -= 1` run in the **same** transaction.
- If two staff try to book the last seat concurrently, SQLite serializes writes; one succeeds and one receives **409 Conflict** with a clear message (“no seats remaining” or equivalent).
- **Seat-level uniqueness:** No two **confirmed** bookings may share the same `(flight_id, seat_number)`. If the chosen seat is already taken, the API returns **409 Conflict** without decrementing inventory (inventory is only decremented when the booking commits successfully).

**Cancelled bookings:** Status is set to `CANCELLED`; `seats_available` is incremented by one so the seat returns to the pool. Cancelled rows remain for audit/debugging but are excluded from active seat conflicts.

### 2. UI — “display relevant flight information”

**Decision:** The UI is a single-page staff console with:

1. **Search strip** at the top: origin, destination, departure date (optional filters).
2. **Flight grid:** cards showing origin → destination, **departure date & time**, **duration**, **price per seat**, **seats available**, and flight id (for support).
3. **Booking panel:** passenger full name, passport number, flight id, seat code — submit creates a booking and shows the **booking reference**.
4. **Lookup:** search bookings by **passenger name** (exact match on stored full name) or **booking reference** (exact).
5. **Cancel:** enter booking reference to cancel and refresh availability.

The layout prioritizes scanning flights quickly, then common actions (book / lookup / cancel) without leaving the page.

---

## Data model

### `Flight`

| Column | Type | Notes |
|--------|------|--------|
| `id` | Integer PK | Auto |
| `origin` | String | Airport/city code or label |
| `destination` | String | |
| `departure_at` | DateTime (UTC) | Combined date + time |
| `duration_minutes` | Integer | For display and sorting |
| `price_per_seat` | Decimal | Currency unit documented as generic “units” |
| `total_seats` | Integer | Immutable capacity |
| `seats_available` | Integer | Must satisfy `0 ≤ seats_available ≤ total_seats` |

### `Booking`

| Column | Type | Notes |
|--------|------|--------|
| `id` | Integer PK | Auto |
| `reference` | String (unique) | Human-readable id, e.g. `FH-` + uppercase alphanumeric |
| `flight_id` | FK → Flight | |
| `passenger_name` | String | Full name |
| `passport_number` | String | Stored as provided |
| `seat_number` | String | E.g. `12A` — must be unique per flight among confirmed bookings |
| `status` | Enum | `CONFIRMED` \| `CANCELLED` |

**Indexes:** Unique on `booking.reference`. Application enforces unique `(flight_id, seat_number)` for `CONFIRMED` bookings.

---

## API design

Base URL (local): `http://127.0.0.1:8000`

### Health

- `GET /health` — `200 OK`, `{ "status": "ok" }`

### Flights

- `GET /api/flights`  
  Query params (all optional): `origin`, `destination`, `departure_date` (`YYYY-MM-DD`).  
  Filters are case-insensitive for origin/destination; date matches the calendar day of `departure_at` (UTC).

- `GET /api/flights/{flight_id}` — single flight or `404`.

### Bookings

- `POST /api/bookings`  
  JSON body: `flight_id`, `passenger_name`, `passport_number`, `seat_number`.  
  Success: `201 Created` with booking payload including reference and embedded flight summary.  
  Errors: `404` (flight missing), `409` (no seats / duplicate seat), `422` (validation).

- `GET /api/bookings`  
  Exactly one of: `passenger_name` or `reference` (required).  
  Returns list (may be empty). `400` if neither or both provided.

- `DELETE /api/bookings/{reference}`  
  Cancels if `CONFIRMED`; idempotent-friendly: cancelling already-cancelled returns `409` or `404` per implementation (documented in README). Successful cancel: `200 OK`, body includes updated booking.

### HTTP semantics

- Validation errors use FastAPI/Pydantic defaults (`422`) with readable `detail`.
- Domain conflicts use `409`; missing resources use `404`.

---

## CORS

The FastAPI app enables CORS for the Express dev origin (`http://localhost:3000`) so the browser can call the API during local development.

---

## Frontend ↔ backend

Express serves static files from `frontend/public/` and listens on port **3000**. The UI calls the API at **8000** (configurable via `API_BASE` in the page script).

---

## Testing strategy

- **pytest** + `httpx.AsyncClient` (or TestClient) against an in-memory SQLite database.
- At least one test asserts the **business rule**: booking fails when `seats_available` is zero (or last seat race semantics).
- Additional tests cover validation and cancellation restoring availability.

---

## Repository layout

```
/backend/       FastAPI app, SQLAlchemy models, seed data
/frontend/      Express static server
/tests/         pytest suite
```

Database file default: `backend/flighthub.db` (gitignored).
