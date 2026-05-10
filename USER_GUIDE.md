# FlightHub — User guide

FlightHub is a **staff-only** console: search flights, book a seat, look up bookings, and cancel by reference. Start the **backend** first, then the **frontend** (see `README.md`).

---

## Using the web UI

1. Open **http://localhost:3000** after `npm start` in `/frontend`.
2. **Flight search:** Enter optional origin, destination, and/or UTC departure date; click **Search**, or **Show all**.
3. **Book:** Note a **Flight ID** from the cards, enter passenger name, passport number, and seat (e.g. `12A`). Submit — copy the **booking reference** shown.
4. **Find bookings:** Search by **exact** booking reference **or** exact passenger full name (not both, not neither).
5. **Cancel:** Enter the booking reference and confirm; seat availability on that flight increases.

---

## API examples (`curl`)

Assume the API is at `http://127.0.0.1:8000`.

### Health check

```bash
curl -s http://127.0.0.1:8000/health
```

### List all flights

```bash
curl -s http://127.0.0.1:8000/api/flights
```

### Search flights (origin, destination, UTC date)

```bash
curl -s "http://127.0.0.1:8000/api/flights?origin=nyc&destination=lon&departure_date=2026-06-01"
```

### Book a seat

```bash
curl -s -X POST http://127.0.0.1:8000/api/bookings ^
  -H "Content-Type: application/json" ^
  -d "{\"flight_id\":1,\"passenger_name\":\"Ada Lovelace\",\"passport_number\":\"AB1234567\",\"seat_number\":\"14C\"}"
```

(On macOS/Linux use `\` line continuations and single-quote the JSON if you prefer.)

### Look up by reference

```bash
curl -s "http://127.0.0.1:8000/api/bookings?reference=FH-REPLACE_ME"
```

### Look up by passenger name (exact match)

```bash
curl -s "http://127.0.0.1:8000/api/bookings?passenger_name=Ada%20Lovelace"
```

### Cancel a booking

```bash
curl -s -X DELETE http://127.0.0.1:8000/api/bookings/FH-REPLACE_ME
```

---

## Typical responses

- **201 Created** — booking succeeded; body includes `reference` and nested `flight`.
- **409 Conflict** — no seats left, seat already taken on that flight, booking already cancelled, or integrity conflict.
- **400 Bad Request** — booking lookup missing/extra query parameters.
- **422 Unprocessable Entity** — validation errors from Pydantic (empty strings, wrong types).

See `ARCHITECTURE.md` for the full API contract and overbooking rules.
