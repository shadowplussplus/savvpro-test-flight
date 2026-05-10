# AI_USAGE.md — AI Coding Agent Usage Log

## Tool Used
**Claude (Sonnet 4.6) — claude.ai chat interface**

---

## How I Used AI in This Assessment

I used Claude as an active coding partner throughout the build — directing it with specific, well-scoped prompts rather than asking for a full solution dump. Every output was reviewed, tested, and in several cases corrected before being committed.

---

## Session Log: Key Prompts & Outcomes

---

### Phase 1 — Architecture Planning (30 min)

**Prompt:**
> "I'm building a flight booking system in FastAPI + SQLite. I need to decide: should I store available_seats as a counter on the flight row and update it transactionally, or compute it dynamically by COUNT()-ing confirmed bookings? Give me pros/cons for a small internal tool context."

**What AI produced:**
A clear trade-off analysis. Counter approach wins for read-heavy list queries; dynamic COUNT wins for data consistency under very high concurrency. For a small internal tool, the counter is the right call.

**What I decided:**
Went with denormalised `available_seats` counter — simpler, faster for staff browsing the flight list. Documented the trade-off explicitly in `ARCHITECTURE.md`.

**What AI got right:** The reasoning was sound. I used it verbatim to inform my design doc.
**What I adjusted:** Added a cap (`min(available_seats + 1, total_seats)`) on cancellation to guard against data drift — AI's version didn't include this defensive cap.

---

### Phase 2 — Data Model & Database Layer

**Prompt:**
> "Write me a SQLAlchemy ORM model for a `flights` table and a `bookings` table. Flights have: id (string PK like FH-001), origin (IATA), origin_city, destination, destination_city, departure_dt, arrival_dt, duration_minutes, airline, aircraft, total_seats, available_seats, price_per_seat, cabin_class. Bookings have: id (auto int PK), reference (8-char unique), flight_id (FK), passenger_name, passport_number, seat, status (enum: confirmed/cancelled), booked_at. Also write a get_db() dependency and a generate_reference() helper."

**What AI produced:**
Clean, correct SQLAlchemy 2.0-style models. Used `declarative_base()` correctly. Generated `generate_reference()` using `random.choices`.

**What I corrected:**
1. AI used `from sqlalchemy.orm import DeclarativeBase` (SQLAlchemy 2.0 style) but our requirements pin SQLAlchemy 2.0.36. I switched to `declarative_base()` from `sqlalchemy.orm` for compatibility clarity.
2. AI didn't include SQLite PRAGMA setup (WAL mode, foreign keys). I added the `@event.listens_for(engine, "connect")` block manually.
3. The `generate_reference()` function wasn't collision-resistant. I moved the uniqueness check into `_unique_reference()` in the bookings router, retrying up to 10 times.

---

### Phase 3 — Pydantic Schemas

**Prompt:**
> "Write Pydantic v2 schemas for: FlightResponse (from ORM), BookingCreate (with validators for passenger_name allowing only letters/spaces/hyphens/apostrophes/dots, passport_number as 5-20 alphanumeric chars uppercased, seat in format ROW+COL where row is 1-30 and col is A-F), BookingResponse, CancelResponse, AvailableSeatsResponse."

**What AI produced:**
Correct Pydantic v2 `@field_validator` syntax. Regex patterns were mostly right.

**What I corrected:**
1. The seat regex `^[1-9][0-9]?[A-F]$` was wrong — it accepted row 0 and rows 91-99. I rewrote it as `^([1-9]|[12][0-9]|30)[A-F]$` to strictly enforce rows 1-30.
2. `model_post_init` for `FlightResponse.duration_formatted` wasn't being called because Pydantic v2 requires `def model_post_init(self, __context)` with that exact signature. AI used `__init__` style. I fixed the method signature.
3. `FlightListResponse` and `BookingListResponse` were missing from the initial output. I prompted a follow-up: *"Also add list wrapper schemas with `total` and `flights`/`bookings` fields."*

---

### Phase 4 — Flights Router

**Prompt:**
> "Write a FastAPI router for flights. Endpoints: GET /api/flights (list with optional filters: origin, destination, departure_date as date, available_only bool), GET /api/flights/routes (distinct airports), GET /api/flights/{flight_id}, GET /api/flights/{flight_id}/seats (calls get_available_seat_labels). Use proper HTTP codes, inject DB session via Depends."

**What AI produced:**
Mostly correct. The filter logic was clean. Ordering by `departure_dt` was included.

**What I corrected:**
1. Route ordering issue: `/api/flights/routes` was defined *after* `/{flight_id}` so FastAPI matched "routes" as a flight ID. I reordered the routes (specific paths before parameterised ones). This is a classic FastAPI gotcha — AI missed it.
2. Case-insensitive filtering used Python `.upper()` comparison but SQLite's `LIKE` is already case-insensitive for ASCII. I used `func.upper()` at the SQL level for correctness.

---

### Phase 5 — Bookings Router

**Prompt:**
> "Write a FastAPI bookings router. POST /api/bookings creates a booking with anti-overbooking (reject if available_seats == 0 with HTTP 409), seat-level uniqueness check (same seat on same flight = 409), and decrements available_seats atomically. GET /api/bookings searches by passenger_name (partial, case-insensitive) OR exact reference. GET /api/bookings/{reference}. DELETE /api/bookings/{reference}/cancel sets status to cancelled, increments available_seats, rejects already-cancelled with 409."

**What AI produced:**
Good structure. The overbooking check and cancellation logic were correct.

**What I corrected:**
1. The search endpoint allowed requests with *no* query params and returned all bookings — a data privacy issue for staff (exposes all passenger data). I added the `if not passenger_name and not reference: raise HTTPException(400, ...)` guard.
2. The `cancel` endpoint used `PATCH` instead of `DELETE`. The brief implies cancellation is a destructive-ish action and `DELETE` on `/cancel` is semantically clean. Changed the method.
3. The seat validation in `create_booking` only checked for duplicate seats, not whether the seat was a valid label (e.g. row 99 would pass). I added the `get_available_seat_labels` cross-check as a final guard.

---

### Phase 6 — Tests

**Prompt:**
> "Write a pytest test suite for FlightHub. Use FastAPI TestClient with a file-based SQLite test DB (not in-memory, to avoid threading issues). Fixtures: session-scoped setup_test_db that patches the database module's engine and SessionLocal, creates tables, seeds flights. session-scoped client fixture that overrides the get_db dependency. Test classes: TestHealth, TestFlights (12 tests covering list, search, 404, duration format), TestBookingBusinessRules (9 tests: success, duplicate seat 409, overbooking 409, cancellation restores seat count, double-cancel 409, 404, invalid seat 422, short name 422, unique references), TestBookingRetrieval (6 tests)."

**What AI produced:**
A solid test scaffold with correct fixture patterns.

**What I corrected:**
1. Initial version used `sqlite://` (in-memory). In-memory SQLite databases are per-connection; the test client's threads saw empty databases. Switched to `sqlite:///./test_flighthub.db` (file-based) with cleanup in the fixture's teardown.
2. The overbooking test tried to use a separate engine instance pointing to in-memory — it saw no tables. Rewrote to use `setup_test_db` fixture (the patched `SessionLocal`) directly to set `available_seats = 0`.
3. AI used `scope="function"` on all fixtures. This caused the database to be recreated for every test, breaking inter-test state (e.g. checking seat counts after booking). Changed to `scope="session"`.
4. Forgot `autouse=True` on `setup_test_db` — the `client` fixture didn't automatically trigger DB setup. Added `autouse=True`.

---

### Phase 7 — Frontend

**Prompt:**
> "Build a single-page HTML/CSS/JS frontend for a flight booking system. Design aesthetic: aviation clean-modern, teal-dark background (#0B2E33) with light seafoam page background (#eef7f8), teal (#4F7C82) and dark teal (#0B2E33) as primary colors, warm amber-gold (#f59e0b) for CTAs and accents, Sora for all typography, JetBrains Mono for IATA codes / references / seat labels. Features: flight search hero panel with dark gradient background (linear-gradient #0B2E33 → #4F7C82), dropdowns (origin, destination) and date picker with white-on-dark field styling, available-seats-only toggle; results as flight cards (white cards, teal hover border, airline emoji logo) showing route IATA codes, city names, departure/arrival times, duration, airline name, cabin class badge (teal pill for Economy, amber-gold gradient for Business), seat availability, and per-seat price; a booking modal (bottom-sheet on mobile, centered on desktop) with a flight summary strip, an interactive seat map (30 rows × 6 cols A–F, aisle gap between C and D, color-coded: free=white/teal-border, taken=red-tint, selected=teal-to-dark-teal gradient with glow); passenger info form with validation (name, passport number); a boarding-pass style confirmation with teal gradient header, monospace reference code, dashed divider; bookings search by name or reference with cancel confirmation dialog. No frameworks — pure HTML/JS."

**What AI produced:**
The overall layout and visual direction were on-target.

**What I corrected:**
1. The seat map regex for taken seats was inverted — it coloured available seats as taken. I rewrote the set logic: all 180 seats minus available set = taken set.
2. The `availableOnly` checkbox was wired to a separate function; I consolidated it to call `searchFlights()` directly via `onchange`.
3. The route ordering issue (`/api/flights/routes` vs `/{id}`) that I'd fixed on the backend was initially absent in the frontend fetch calls. Since the backend was already fixed, this was a non-issue, but I verified the API call order.
4. Toast dismissal used `setTimeout(..., 4000)` but AI placed toasts inside the modal overlay, making them invisible when the modal was open. Moved toast container to `position: fixed` outside all overlays.
5. Confirmation modal's boarding-pass "torn edge" effect (pseudo-elements) clipped at the modal boundary. Added `overflow: visible` to the modal body and adjusted z-index layering.

---

**Key pattern:** AI is excellent at producing the *shape* of correct code but misses subtle runtime bugs (route ordering, SQLite threading, set inversion logic). Every output required reading and testing before committing. The discipline of reviewing AI output is the most important skill demonstrated here.
