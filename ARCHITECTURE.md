# FlightHub Architecture

## Overview
FlightHub is an internal flight search and booking tool built using a clean, decoupled architecture. The backend is a robust REST API developed with Python, FastAPI, and SQLAlchemy utilizing SQLite for data persistence. The frontend is a lightweight Node.js Express server acting as a static file host for a Single-Page Application (SPA) built with Vanilla HTML/CSS/JS. This approach ensures zero dependency bloat, fast load times, and high performance while delivering a premium interactive user experience.

## Data Model

### Flight Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | Integer | Primary Key, Index | Unique flight identifier |
| flight_number | String | Index | Airline flight number |
| origin | String | Index | Departure city full name (e.g. "Karachi") |
| origin_code | String | Index | Departure IATA airport code (e.g. "KHI") |
| destination | String | Index | Arrival city full name (e.g. "Lahore") |
| destination_code | String | Index | Arrival IATA airport code (e.g. "LHE") |
| departure_datetime | DateTime | None | Date and time of departure |
| duration_minutes | Integer | None | Flight duration in minutes |
| price_per_seat | Float | None | Cost per passenger in PKR |
| seats_available | Integer | None | Remaining bookable capacity |
| total_seats | Integer | None | Fixed total capacity of the plane (default: 60) |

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
| GET | `/flights/{flight_id}/seats` | Fetch interactive seat map availability (Row 1-10, A-F) | 200 | 404 |
| POST | `/bookings` | Create a new booking for a flight | 201 | 404, 409, 422 |
| GET | `/bookings` | Retrieve bookings by reference or name | 200 | 400, 422 |
| DELETE | `/bookings/{reference}` | Cancel an existing booking | 200 | 400, 404 |

## Ambiguity Decisions
- **Overbooking & Seat Selection:** When `seats_available` reaches 0, POST `/bookings` returns HTTP 409 Conflict. To prevent user frustration, the backend automatically filters out fully booked flights from search results so they are not displayed in the frontend. A visual seat map API (`GET /flights/{flight_id}/seats`) provides real-time state for a 60-seat layout (Rows 1-10, A-F).
- **UI Layout:** Search-first layout. Flights are displayed as horizontal, full-width scannable cards prioritizing route symmetry, price, and seat availability. The booking modal integrates a visual seat picker. To mirror real-world privacy, the "My Bookings" section is empty by default and requires explicit lookup (by reference or name). Booked tickets are displayed using a 3-column "Ticket Aesthetic" (perforated edges, color-coded status bars) that maintains symmetry with the search results. Animated skeleton loaders are used instead of text to improve perceived performance during data fetches.
