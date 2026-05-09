# FlightHub Architecture

## Overview
FlightHub is an internal flight search and booking tool built using a clean, decoupled architecture. The backend is a robust REST API developed with Python, FastAPI, and SQLAlchemy utilizing SQLite for data persistence. The frontend is a lightweight Node.js Express server acting as a static file host for a vanilla HTML/CSS/JS client, ensuring zero dependency bloat and high performance.

## Data Model

### Flight Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | Integer | Primary Key, Index | Unique flight identifier |
| flight_number | String | Index | Airline flight number |
| origin | String | Index | Departure city code |
| destination | String | Index | Arrival city code |
| departure_datetime | DateTime | None | Date and time of departure |
| duration_minutes | Integer | None | Flight duration |
| price_per_seat | Float | None | Cost per passenger |
| seats_available | Integer | None | Remaining bookable capacity |

### Booking Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | Integer | Primary Key, Index | Unique booking identifier |
| booking_reference | String | Unique, Index | Alphanumeric booking reference |
| flight_id | Integer | Foreign Key | References `flights.id` |
| passenger_name | String | None | Full passenger name |
| passport_number | String | None | Passport or ID number |
| seat_number | String | None | Chosen seat identifier |
| status | String | Default "confirmed" | "confirmed" or "cancelled" |
| created_at | DateTime | Default now | Booking timestamp |

## API Endpoints

| Method | Path | Description | Success Code | Error Codes |
|---|---|---|---|---|
| GET | `/flights` | List all flights with available seats | 200 | None |
| GET | `/flights/search` | Search flights by origin, destination, date | 200 | 422 |
| POST | `/bookings` | Create a new booking for a flight | 201 | 404, 409, 422 |
| GET | `/bookings` | Retrieve bookings by reference or name | 200 | 400, 422 |
| DELETE | `/bookings/{reference}` | Cancel an existing booking | 200 | 400, 404 |

## Ambiguity Decisions
- **Overbooking:** When seats_available reaches 0, POST `/bookings` returns HTTP 409 Conflict. No waitlist. Rationale: safest rule for an internal tool — staff can see availability before attempting a booking.
- **UI Layout:** Search-first layout. Flights shown as scannable cards prioritising route, price, and seat availability. Booking via modal keeps context. My Bookings section uses reference/name lookup.
