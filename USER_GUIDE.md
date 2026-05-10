# User Guide

## Step-by-Step Instructions

1. **Search Flights**: Navigate to the home page, enter an origin (e.g., KHI) and destination (e.g., LHE). Click "Search" to view available options.
2. **Book a Flight**: Click the orange "Book Now" button on any flight card. Fill out the passenger name and passport number. Use the visual, interactive seat picker to select an available seat (greyed-out seats are unavailable). Click "Confirm Booking" and the reference code will be copied to your clipboard (starts with `FH-`).
3. **View a Booking**: Click on the "My Bookings" tab in the navigation bar. Enter your reference code and passenger name and click "Search Bookings".
4. **Cancel a Booking**: Locate your ticket in "My Bookings" and press the red "Cancel Booking" button to free up the seat and void the ticket.

## cURL Examples

**List all flights:**
```bash
curl http://localhost:8000/flights
```

**Fetch Seat Map for a Flight:**
```bash
curl http://localhost:8000/flights/1/seats
```

**Create a booking:**
```bash
curl -X POST http://localhost:8000/bookings -H "Content-Type: application/json" -d '{"flight_id":1,"passenger_name":"Ali Khan","passport_number":"AB1234567","seat_number":"1A"}'
```

**Lookup a booking (by reference or name):**
```bash
curl "http://localhost:8000/bookings?ref=FH-A1B2C3"
curl "http://localhost:8000/bookings?name=Ali%20Khan"
```

**Cancel a booking:**
```bash
curl -X DELETE http://localhost:8000/bookings/FH-A1B2C3
```
