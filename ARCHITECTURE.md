# FlightHub — Architecture & Design Decisions

## 1. Data Model

### Entity Relationship

```
┌──────────────┐          ┌───────────────┐
│    Flight    │  1  ──  N │    Booking    │
└──────────────┘          └───────────────┘
```

### `flights` table

| Column           | Type       | Notes                                   |
|------------------|------------|-----------------------------------------|
| id               | VARCHAR PK | Human-readable, e.g. `FH-001`           |
| origin           | VARCHAR(3) | IATA airport code                       |
| origin_city      | VARCHAR    | Full city name for display              |
| destination      | VARCHAR(3) | IATA airport code                       |
| destination_city | VARCHAR    | Full city name for display              |
| departure_dt     | DATETIME   | UTC timestamp                           |
| arrival_dt       | DATETIME   | UTC timestamp                           |
| duration_minutes | INTEGER    | Computed from dep/arr, stored directly  |
| airline          | VARCHAR    |                                         |
| aircraft         | VARCHAR    | Aircraft type, e.g. "Boeing 777"        |
| total_seats      | INTEGER    | Fixed capacity                          |
| available_seats  | INTEGER    | Decremented on booking, incremented on cancel |
| price_per_seat   | FLOAT      | USD                                     |
| cabin_class      | VARCHAR    | "Economy" or "Business"                 |

**Design choice: denormalised `available_seats`**  
Rather than computing seat availability by counting confirmed bookings every request, I maintain an `available_seats` counter on the flight row. This is updated transactionally when bookings are created or cancelled. It keeps list queries O(1) per flight and avoids expensive COUNT subqueries on large tables — important for a staff tool that may be filtered and sorted frequently.

---

### `bookings` table

| Column          | Type       | Notes                                       |
|-----------------|------------|---------------------------------------------|
| id              | INTEGER PK | Auto-increment surrogate key                |
| reference       | VARCHAR(8) | Unique, alphanumeric, URL-safe, user-facing |
| flight_id       | VARCHAR FK | References `flights.id`                     |
| passenger_name  | VARCHAR    | Full legal name                             |
| passport_number | VARCHAR    | Uppercased, 5–20 chars                      |
| seat            | VARCHAR    | e.g. "12A"                                  |
| status          | ENUM       | `confirmed` or `cancelled`                  |
| booked_at       | DATETIME   | UTC, auto-set on insert                     |

**Why a soft-delete (status) rather than hard delete?**  
Cancelled bookings are preserved for audit purposes — common in any booking domain. The seat is released without the historical record disappearing.

---

## 2. API Design

Base URL: `http://localhost:8000`

### Flights

| Method | Path                          | Description                        |
|--------|-------------------------------|------------------------------------|
| GET    | `/api/flights`                | List all flights (filterable)      |
| GET    | `/api/flights/routes`         | Distinct airports for dropdowns    |
| GET    | `/api/flights/{id}`           | Single flight detail               |
| GET    | `/api/flights/{id}/seats`     | Available seat labels for seat map |

Query params for `/api/flights`:
- `origin` — IATA code filter (case-insensitive)
- `destination` — IATA code filter (case-insensitive)
- `departure_date` — YYYY-MM-DD, filters to that calendar day
- `available_only` — boolean, filters out fully-booked flights

### Bookings

| Method | Path                              | Description                  |
|--------|-----------------------------------|------------------------------|
| POST   | `/api/bookings`                   | Create a new booking         |
| GET    | `/api/bookings`                   | Search by name or reference  |
| GET    | `/api/bookings/{reference}`       | Single booking detail        |
| DELETE | `/api/bookings/{reference}/cancel`| Cancel a booking             |

---

## 3. Resolving Deliberate Ambiguities

### "Handle overbooking appropriately"

**Decision: Hard block at booking time. First-come, first-served.**

When a booking request arrives:

1. The `available_seats` counter on the flight is checked atomically. If it is `0`, the request is rejected with `HTTP 409 Conflict` and the message _"This flight is fully booked. No seats are available."_
2. The specific seat requested is also validated against existing confirmed bookings to prevent two simultaneous requests claiming the same seat (a seat-level uniqueness constraint at the application layer, backed by a DB filter).
3. On success, `available_seats` is decremented within the same transaction as the booking insert.

**Why hard block?** The brief says _"no payment system — bookings are confirmed immediately"_ and the context is a **small travel agency** with staff using an internal tool — not a high-concurrency consumer site. A waitlist or oversell buffer would add complexity without serving the stated use case. The error message is explicit and actionable for staff.

**On cancellation:** `available_seats` is incremented by 1, capped at `total_seats` to guard against any data drift.

---

### "Display relevant flight information" (UI prioritisation)

**Decision: Route-first, price-prominent, scannable card layout.**

The UI prioritises the information a travel agent needs to answer a customer query in under 3 seconds:

1. **Origin → Destination cities** (largest type) — where are we going?
2. **Departure time + date** — when?
3. **Duration** — how long?
4. **Airline + Aircraft** — which carrier?
5. **Seat availability** (with urgency colouring for <10 seats)
6. **Price** (Playfair Display, gold — distinct from operational data)
7. **Cabin class** badge

The seat map is rendered lazily — only when a flight is opened for booking — as a 30×6 interactive grid with ABC/DEF split for the aisle gap. This mirrors physical aircraft layouts and helps staff communicate seat location to passengers.

---

## 4. Technology Choices

### SQLite + WAL Mode
Sufficient for the described workload (internal staff tool, single agency). WAL (Write-Ahead Logging) mode is enabled via PRAGMA to improve concurrent read performance. Foreign key enforcement is enabled per connection.

### FastAPI + Pydantic v2
Pydantic v2 validators provide strict type coercion, regex-backed field validation (seat format, passport format, name sanitisation), and clean OpenAPI documentation for free. The `/docs` endpoint is an asset for the reviewing team.

### Express Frontend
No bundler or framework needed. Vanilla JS with `fetch()` keeps the frontend dependency footprint to one package (`express`). The seat map, filtering, and modal system are ~400 lines of plain JS — straightforward to read and test manually.

---

## 5. Security Considerations (internal tool scope)

- Passenger name restricted to `[A-Za-z\s\-'\.]` — prevents basic injection in name fields.
- Passport number uppercased and validated as `[A-Z0-9]{5,20}`.
- Seat validated against a strict regex `^([1-9]|[12][0-9]|30)[A-F]$` before any DB query.
- CORS is open (`*`) — appropriate for an internal LAN tool; would be locked to specific origins in production.
