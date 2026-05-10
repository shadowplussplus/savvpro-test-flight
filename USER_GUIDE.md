# USER_GUIDE.md — FlightHub User Guide

## Accessing the Application

| Service  | URL                         |
|----------|-----------------------------|
| UI       | http://localhost:3000       |
| API docs | http://localhost:8000/docs  |
| API root | http://localhost:8000       |

---

## Using the UI

### 1. Searching Flights

Open **http://localhost:3000**. The Flights view loads automatically with all 20 available flights.

- **From / To** — Select origin and destination airports from the dropdowns. Selecting one or both narrows results.
- **Departure Date** — Pick a date to filter flights departing that day.
- **Available Seats Only** — Tick the checkbox to hide fully-booked flights.
- Click **Search Flights** to apply filters.
- Click **✕** to clear all filters and reload everything.

---

### 2. Booking a Seat

1. Click any flight card (or the **Book** button on the right).
2. A booking modal opens showing the flight summary.
3. **Seat Map**: an interactive 30×6 grid appears:
   - Grey cells = available (click to select)
   - Red cells = already taken
   - Gold cell = your current selection
   - ABC / DEF columns are split by an aisle gap
4. Click a grey seat to select it. Your selection is confirmed below the map.
5. Fill in **Full Legal Name** and **Passport Number** in the form.
6. Click **Confirm Booking**.
7. A boarding-pass style confirmation appears with your **8-character booking reference**. Save this reference.

---

### 3. Viewing Bookings

Click **My Bookings** in the top navigation.

- Search by **Passenger Name** (partial match — e.g. "Ali" will find "Alice Johnson")
- Or search by exact **Booking Reference** (e.g. `AB3X9KLM`)
- Press **Enter** or click **Search**

Each result shows:
- Booking reference (gold monospace)
- Passenger name and route
- Seat number
- Status (confirmed / cancelled)
- **Cancel** button (greyed out if already cancelled)

---

### 4. Cancelling a Booking

1. Find the booking via the **My Bookings** search.
2. Click the **Cancel** button on the booking row.
3. A confirmation dialog appears — click **Yes, Cancel** to proceed.
4. The booking status updates to `cancelled` and the seat is released back to the flight.

---

## API Reference (curl examples)

All examples assume the backend is running on `http://localhost:8000`.

---

### Health Check

```bash
curl http://localhost:8000/
```
```json
{"status":"ok","service":"FlightHub API","version":"1.0.0"}
```

---

### List All Flights

```bash
curl "http://localhost:8000/api/flights"
```

### Search by Origin

```bash
curl "http://localhost:8000/api/flights?origin=ISB"
```

### Search by Route + Date

```bash
curl "http://localhost:8000/api/flights?origin=LHR&destination=DXB&departure_date=2026-05-11"
```

### Available Flights Only

```bash
curl "http://localhost:8000/api/flights?available_only=true"
```

### Get Single Flight

```bash
curl "http://localhost:8000/api/flights/FH-001"
```

### Get Available Seats for a Flight

```bash
curl "http://localhost:8000/api/flights/FH-001/seats"
```
```json
{
  "flight_id": "FH-001",
  "available_seats": ["1A","1B","1C","1D","1E","1F","2A",...],
  "total_available": 180
}
```

---

### Book a Flight

```bash
curl -X POST "http://localhost:8000/api/bookings" \
  -H "Content-Type: application/json" \
  -d '{
    "flight_id": "FH-001",
    "passenger_name": "Alice Johnson",
    "passport_number": "AB123456",
    "seat": "12A"
  }'
```
```json
{
  "id": 1,
  "reference": "K7X2MNP4",
  "flight_id": "FH-001",
  "passenger_name": "Alice Johnson",
  "passport_number": "AB123456",
  "seat": "12A",
  "status": "confirmed",
  "booked_at": "2026-05-10T08:00:00",
  "flight": { ... }
}
```

**Error — fully booked (HTTP 409):**
```json
{"detail": "This flight is fully booked. No seats are available."}
```

**Error — seat taken (HTTP 409):**
```json
{"detail": "Seat 12A is already booked on this flight. Please choose another seat."}
```

**Error — invalid seat format (HTTP 422):**
```json
{"detail": [{"msg": "Seat must be in format ROW+COL (e.g. 12A). Rows 1-30, Cols A-F"}]}
```

---

### Search Bookings by Passenger Name

```bash
curl "http://localhost:8000/api/bookings?passenger_name=Alice"
```

### Search Bookings by Reference

```bash
curl "http://localhost:8000/api/bookings?reference=K7X2MNP4"
```

### Get Single Booking

```bash
curl "http://localhost:8000/api/bookings/K7X2MNP4"
```

### Cancel a Booking

```bash
curl -X DELETE "http://localhost:8000/api/bookings/K7X2MNP4/cancel"
```
```json
{
  "reference": "K7X2MNP4",
  "status": "cancelled",
  "message": "Booking K7X2MNP4 has been successfully cancelled. Seat 12A is now available."
}
```

**Error — already cancelled (HTTP 409):**
```json
{"detail": "This booking is already cancelled"}
```

---

## Seed Data Reference

The system starts with 20 pre-seeded flights across these routes:

| Flight ID | Route                     | Price   | Cabin    |
|-----------|---------------------------|---------|----------|
| FH-001    | London → Dubai            | $299    | Economy  |
| FH-002    | Dubai → London            | $319    | Economy  |
| FH-003    | New York → Los Angeles    | $189    | Economy  |
| FH-004    | Los Angeles → New York    | $199    | Economy  |
| FH-005    | London → Paris            | $89     | Economy  |
| FH-006    | Paris → London            | $85     | Economy  |
| FH-007    | Singapore → Sydney        | $420    | Economy  |
| FH-008    | Sydney → Singapore        | $399    | Economy  |
| FH-009    | Islamabad → Dubai         | $149    | Economy  |
| FH-010    | Dubai → Islamabad         | $159    | Economy  |
| FH-011    | Karachi → London          | $359    | Economy  |
| FH-012    | London → New York         | $649    | Business |
| FH-013    | Islamabad → Karachi       | $45     | Economy  |
| FH-014    | Karachi → Islamabad       | $48     | Economy  |
| FH-015    | Islamabad → Dubai         | $139    | Economy  |
| FH-016    | Dubai → Paris             | $380    | Economy  |
| FH-017    | New York → Paris          | $520    | Economy  |
| FH-018    | Singapore → London        | $890    | Business |
| FH-019    | Islamabad → Karachi       | $42     | Economy  |
| FH-020    | Karachi → Dubai           | $129    | Economy  |

---

## Common Issues

| Issue | Fix |
|-------|-----|
| UI shows "API Offline" | Ensure backend is running on port 8000 |
| "No seats available" | The flight is fully booked; try another flight |
| 422 on passport number | Must be 5–20 uppercase letters/digits only |
| No results in booking search | Both fields empty — enter a name or reference |
| CORS error in browser | Ensure backend has CORS enabled (it does by default) |
