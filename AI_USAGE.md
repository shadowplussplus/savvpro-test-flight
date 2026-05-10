## Prompt Log Summary
| # | Goal | AI Mistake | Correction Made |
|---|------|--------------|------------|-----------------|
| 1 | Project scaffold | [0] | [0] |
| 2 | DB models + seed  | [1] | [1] |
| 3 | Flight endpoints  | [0] | [0] |
| 4 | Booking endpoints  | [0] | [0] |
| 5 | Frontend shell  | [0] | [0] |
| 6 | Flight search UI  | [0] | [0] |
| 7 | Booking UI | [0] | [0] |
| 8 | Tests + docs | [0] | [0] |

---Iterations on improving and removing small bugs, errors and UI improvements; there were multiple smaller prompts used here, the main model for this was Gemini flash which has a generous free tier limit.

| 9 | Seat Map + Booking Integration + UI Improvements + Testing | [2] | [2] |

---- 

Approx total tokens: 100,000 - 150,000 (Antigravity or its extenstions don't show any token usage detail)
Total Prompts: 17

## Explainations of the AI mistakes
| 2 | DB models + seed | [fill] | [1] | [1] |
Explaination: In the prompt the format was "Inserts 15 flights: mix of Pakistan domestic (KHI→LHE, LHE→ISB, 
  ISB→KHI, KHI→ISB, LHE→KHI, ISB→LHE) and international 
  (LHE→DXB, KHI→DOH, ISB→AUH, KHI→DXB)"

This caused the data to only include the abbrevations of the names of the cities, not the full name. This can cause the users confusion, so I fixed it by including the full names and the abbrevations. 

---

Random issue after a small prompt, the frontend wasnt loading up the data from the backend, i checked the console logs and found a small JS syntax error, it was a small fix after all. 

---

The main issue with AI and using a lighter model like google flash to correct any minor bugs is that it may underestimate the issue and may end up making it worse, so the prompts needs to be very precise and detailed. Some UI fixes such as in the search flight and my bookings, field validations; the system was not requiring the fields to be filled. I tried to fix this, but that caused a form logic error, so then I had to fix that aswell. This the price we have to pay sometimes for a free tier model.
 

## Tool Used
Google Antigravity (Gemini Pro(Low) + Gemini flash) -> For Coding
Claude Web (free) -> For the creation of the prompts


## What I Directed vs What AI Generated
I used CLAUDE Web to generate the prompts, I Gave the task.md file and the Readme.md file and then explained to the model how I wanted the task to be carried out. I made it clear I don't want aheavy  frontend using NextJS or etc because this is a MVP. Then I used the prompts on Google Antigravity to generate the code, first using Gemini Pro(Low) and then using Gemini flash for the UI improvements. 

Anti Gravity gave me pretty good code, it just needed a few tweaks here and there. There was one issue  with the prompt which I have documented above. Other then that, it was small prompts to improve the UI as I tested the App more  and more. Gemini Flash is a light model, it cannot handlt a large complex prompt, it works best on small prompts. ANd considering it is almost free, it is a great model to use for MVP development. 

## gemini.md file (it contains skills for antigravity)
Project: FlightHub — internal flight search & booking tool
Stack: Python FastAPI (port 8000) + SQLite via SQLAlchemy | Node.js Express (port 3000) serving HTML/CSS/JS
Structure: /backend, /frontend, /tests at root level
Style: Clean professional MVP. Cards layout. Blue (#2563EB) + orange (#F6821F) color scheme.
Subtle hover animations (card lift, button color shift, cursor:pointer). No UI frameworks.
Rules:
- No external APIs, no paid services, everything runs locally
- SQLite only
- Validate all inputs, correct HTTP status codes always
- Keep files focused and small
- Commit format: feat:, fix:, chore:, test:, docs:, push into this branch: candidate-Abdullah-Javed127, not into the main branch


## All the Major prompts
----------------------------------------------------------------------
The first initial 8 prompts are here:

Prompt 1 — Project Scaffold
Initialise the FlightHub project from scratch on the current branch. 
Do not use any starter templates or boilerplate generators.

Create this folder structure at root:
/backend
/frontend  
/tests
.gitignore

.gitignore must cover: Python (__pycache__, *.pyc, venv/, .env, *.db), 
Node (node_modules/, npm-debug.log), OS (.DS_Store)

/backend: create requirements.txt with these packages only:
fastapi, uvicorn, sqlalchemy, pydantic, httpx, pytest

/frontend: run npm init -y, then npm install express

Do not write any application code yet.

Stage all files and commit: "chore: initialise project structure and dependencies"

-------------

Prompt 2 — Backend: Models + Seed Data
Work inside /backend. Create three files:

database.py:
- SQLAlchemy engine pointing to sqlite:///./flighthub.db
- SessionLocal factory
- Base declarative class
- get_db() dependency function for FastAPI

models.py — two SQLAlchemy models:
Flight:
  id (int, PK), flight_number (str), origin (str), destination (str),
  departure_datetime (datetime), duration_minutes (int),
  price_per_seat (float), seats_available (int)

Booking:
  id (int, PK), booking_reference (str, unique),
  flight_id (int, FK → flights.id), passenger_name (str),
  passport_number (str), seat_number (str),
  status (str, default "confirmed"), created_at (datetime, default now)

schemas.py — Pydantic schemas for all request and response shapes:
- FlightOut (response schema for a flight)
- BookingCreate (request body: flight_id, passenger_name, passport_number, seat_number)
- BookingOut (response: all booking fields + nested FlightOut)
- SearchParams (optional query params: origin, destination, date)
- MessageResponse (for error/info messages: just a message field)

seed.py — standalone script that:
- Calls Base.metadata.create_all() to initialise all tables
- Inserts 15 flights: mix of Pakistan domestic (KHI→LHE, LHE→ISB, 
  ISB→KHI, KHI→ISB, LHE→KHI, ISB→LHE) and international 
  (LHE→DXB, KHI→DOH, ISB→AUH, KHI→DXB)
- Spread departures across next 30 days, vary times, prices (PKR 8000–45000), 
  seat counts (between 3 and 40, some with low seats for testing)
- Prints "Seeded X flights" on success

Run seed.py and confirm output.

Commit: "feat: add database models, Pydantic schemas, and seed flight data"

-------------

Prompt 3 — Backend: Flight Endpoints
Create /backend/main.py with a FastAPI app instance.

Add CORSMiddleware allowing all origins, methods, and headers 
(frontend runs on port 3000).

Import models, schemas, database. Call Base.metadata.create_all() on startup.

Implement two endpoints using the Pydantic schemas from schemas.py:

GET /flights
- Returns List[FlightOut] of all flights where seats_available > 0
- 200 on success

GET /flights/search
- Query params: origin (str, optional), destination (str, optional), date (str optional, format YYYY-MM-DD)
- Filter case-insensitively on origin and destination if provided
- Filter by date portion of departure_datetime if date provided
- If no params given, return all available flights
- If no matches: return 200 with {"flights": [], "message": "No flights found matching your search."}
- If matches: return 200 with {"flights": [...], "message": null}

All query params validated. Proper 422 on bad input from Pydantic automatically.

Test both endpoints on FastAPI /docs page, confirm correct responses.

Commit: "feat: add flight listing and search endpoints"

-------------

Prompt 4 — Backend: Booking Endpoints
Add three endpoints to /backend/main.py:

POST /bookings
- Body validated by BookingCreate Pydantic schema
- Fetch flight by flight_id — if not found: 404 "Flight not found"
- If seats_available == 0: 409 "This flight is fully booked"
- Check if seat_number already exists on this flight in bookings 
  with status=confirmed — if so: 409 "This seat is already taken"
- Generate booking_reference: "FH-" + first 6 chars of uuid4() uppercased
- Create Booking record, decrement flight.seats_available by 1, commit
- Return 201 BookingOut

GET /bookings
- Query params: ref (str, optional), name (str, optional)
- If neither provided: 400 "Please provide a booking reference or passenger name"
- Search by booking_reference exact match OR passenger_name 
  case-insensitive partial match
- Return List[BookingOut] with nested flight details
- If empty: return [] (200)

DELETE /bookings/{booking_reference}
- If not found: 404 "Booking not found"
- If status already cancelled: 400 "Booking is already cancelled"
- Set status = "cancelled", increment flight.seats_available by 1, commit
- Return 200 BookingOut with updated status

Test all three endpoints on /docs, including the fully booked 409 case.

Commit: "feat: add booking creation, lookup, and cancellation endpoints"

-------------

Prompt 5 — Frontend: Express + UI Shell
Inside /frontend, create server.js:
- Express app on port 3000
- Serve /public as static directory
- Single route: GET / serves public/index.html
- Console.log "FlightHub running on http://localhost:3000"

Inside /frontend/public, create three files:

index.html:
- Link Google Font Inter via CDN
- Link style.css and app.js
- Top navbar: dark background (#1E293B), left side "✈ FlightHub" in blue, 
  right side two nav links: "Search Flights" and "My Bookings"
- Two section divs: id="search-section" and id="bookings-section"
- search-section contains: a search form (inputs: origin, destination, date, 
  plus Search button and Clear button) and a div id="flights-grid"
- bookings-section (hidden by default) contains: a lookup form 
  (inputs: booking reference OR passenger name, plus a Search button) 
  and a div id="bookings-results"
- A modal div id="booking-modal" hidden by default (for the booking form)

style.css — complete stylesheet:
- Font: Inter throughout
- CSS variables: --blue: #2563EB, --orange: #F6821F, --dark: #1E293B, 
  --bg: #F8FAFC, --card: #FFFFFF, --muted: #64748B
- body: background var(--bg), no margin
- Navbar: full width, var(--dark), flex space-between, padding 16px 32px
- Nav links: white, no underline, hover → var(--blue), transition 0.2s
- Logo: var(--blue), font-weight 700, font-size 1.3rem
- .card: background white, border-radius 12px, padding 24px, 
  box-shadow 0 2px 8px rgba(0,0,0,0.08), transition: transform 0.2s, box-shadow 0.2s
- .card:hover: transform translateY(-4px), box-shadow 0 8px 24px rgba(0,0,0,0.12)
- .btn-primary: var(--blue) bg, white text, border none, 
  padding 10px 20px, border-radius 8px, cursor pointer, 
  font-weight 600, transition 0.2s, hover → #1D4ED8
- .btn-orange: same but var(--orange), hover → #E07320
- .btn-danger: same but #EF4444, hover → #DC2626
- .badge-seats-low: small orange pill badge
- .badge-confirmed: green pill, .badge-cancelled: red pill
- Search form: flex row, gap 12px, flex-wrap wrap, margin bottom 32px
- Inputs: padding 10px 14px, border 1px solid #E2E8F0, border-radius 8px, 
  font-size 0.95rem, focus → outline var(--blue)
- #flights-grid: CSS grid, grid-template-columns repeat(auto-fill, minmax(300px, 1fr)), gap 20px
- .flight-card route text: font-size 1.3rem, font-weight 700
- .price: var(--blue), font-size 1.2rem, font-weight 700
- Modal overlay: fixed full screen, dark semi-transparent bg, 
  flex center, z-index 1000
- Modal box: white, border-radius 16px, padding 32px, max-width 480px, width 90%
- .empty-state: text-align center, color var(--muted), padding 60px 20px
- Section container: max-width 1200px, margin 0 auto, padding 32px

app.js:
- console.log("FlightHub loaded")
- Nav click handlers that show/hide sections
- const API = "http://localhost:8000"

Start the server, confirm the page loads and nav toggles work.

Commit: "feat: add Express server and complete frontend UI shell"

-------------

Prompt 6 — Frontend: Flight Search & Listing
In /frontend/public/app.js, implement the Search Flights section.

loadFlights(params = {}):
- Builds query string from params object (origin, destination, date — only include non-empty)
- If no params: fetch GET /flights
- If params: fetch GET /flights/search with query string
- Shows "Loading flights..." in #flights-grid while fetching
- On success: if flights array empty, show .empty-state div with message from API 
  or "No flights found. Try a different search."
- On success with flights: render flight cards

renderFlightCard(flight):
Each card (.card .flight-card) must show:
- Route: "ORIGIN → DESTINATION" large bold
- Flight number: small muted text below route
- Departure: formatted as "Mon 12 May · 14:30" (use JS Date formatting)
- Duration: converted from minutes e.g. "1h 45m"
- Price: "PKR X,XXX" styled in blue .price class
- Seats available: if ≤ 5 show orange .badge-seats-low "X seats left", 
  else show muted "X seats available"
- "Book Now" button (.btn-orange) with data-flight-id attribute

Search form submit handler:
- Prevent default
- Read origin, destination, date input values
- Call loadFlights({ origin, destination, date }) with non-empty values only

Clear button handler:
- Reset form inputs
- Call loadFlights() to reload all flights

Call loadFlights() on page load.

Handle fetch errors: show "Failed to load flights. Is the backend running?" in #flights-grid.

Commit: "feat: implement flight search and listing UI"

-------------

Prompt 7 — Frontend: Booking + My Bookings
In app.js, implement the booking modal and My Bookings section.

BOOKING MODAL:
openBookingModal(flightId, flightLabel):
- Populate modal with a heading showing the flight route
- Form fields: Passenger Full Name (text, required), 
  Passport Number (text, required), Seat Number (text, required, 
  placeholder e.g. "12A")
- Submit button (.btn-orange "Confirm Booking") and Cancel button
- Cancel button closes modal

Booking form submit:
- POST /bookings with JSON body: { flight_id, passenger_name, passport_number, seat_number }
- Show loading state on button ("Booking...")
- On 201: close modal, show success message inline on the flight card: 
  "✓ Booked! Reference: FH-XXXXXX" in green
- On 409: show error message inside modal in red (do not close modal)
- On any other error: show "Something went wrong. Please try again."
- After successful booking, refresh the flight cards (seats count will update)

Wire "Book Now" buttons from Prompt 6 to openBookingModal()

MY BOOKINGS SECTION:
Lookup form submit:
- Read ref input and name input values
- Build GET /bookings?ref=X or GET /bookings?name=X (ref takes priority if both filled)
- Render results in #bookings-results

renderBookingCard(booking):
- Card showing: reference (bold, blue), flight route + departure datetime, 
  passenger name, seat number, status badge (.badge-confirmed or .badge-cancelled)
- If status is confirmed: show red "Cancel Booking" (.btn-danger) button

Cancel button click:
- DELETE /bookings/{reference}
- On success: re-run the same lookup to refresh results
- On error: show error message on the card

If no results: show .empty-state "No bookings found."

Commit: "feat: implement booking modal and My Bookings section"

-------------

Prompt 8 — Tests + All Documentation
TESTS — create /tests/test_api.py using pytest and httpx TestClient:

Import the FastAPI app from backend.main. Use a TestClient.
Before tests run, call seed logic or insert at least one flight with 
seats_available=1 for overbooking test.

Test 1 — Flight listing:
GET /flights returns 200, response is a list, 
each item has: flight_number, origin, destination, 
departure_datetime, price_per_seat, seats_available

Test 2 — Overbooking (business rule):
Create a flight with seats_available=1. Book it once (201).
Attempt to book it again — must return 409 with "fully booked" in message body.

Test 3 — Missing fields validation:
POST /bookings with empty body returns 422

Test 4 — Cancellation restores seat:
Book a flight (201), note booking_reference.
DELETE /bookings/{reference} returns 200 with status=cancelled.
GET /flights and confirm that flight's seats_available is back to original.

Run all tests. All must pass before continuing.

ARCHITECTURE.md — write at root:
- Overview paragraph (2–3 sentences)
- Data model table: columns, types, constraints for both Flight and Booking
- API endpoint table: Method | Path | Description | Success Code | Error Codes
- Ambiguity decisions:
  Overbooking: "When seats_available reaches 0, POST /bookings returns 
  HTTP 409 Conflict. No waitlist. Rationale: safest rule for an internal 
  tool — staff can see availability before attempting a booking."
  UI Layout: "Search-first layout. Flights shown as scannable cards 
  prioritising route, price, and seat availability. Booking via modal 
  keeps context. My Bookings section uses reference/name lookup."

README.md — write at root:
- Prerequisites: Python 3.10+, Node.js 18+
- Backend setup: cd backend → python -m venv venv → activate → 
  pip install -r requirements.txt → python seed.py → 
  uvicorn main:app --reload --port 8000
- Frontend setup: cd frontend → npm install → node server.js
- Open http://localhost:3000
- Running tests: cd tests → pytest test_api.py -v
- Assumptions: list any decisions made

USER_GUIDE.md — write at root:
- Step by step: search flights, book a flight, view a booking, cancel a booking
- 3 curl examples:
  curl http://localhost:8000/flights
  curl -X POST http://localhost:8000/bookings -H "Content-Type: application/json" 
    -d '{"flight_id":1,"passenger_name":"Ali Khan","passport_number":"AB1234567","seat_number":"14A"}'
  curl -X DELETE http://localhost:8000/bookings/FH-A1B2C3

------------------------------------------------------------------------

Fixes:
The seed data currently uses only airport codes. Update the following:

In /backend/models.py, add two new columns to the Flight model:
- origin_code (str) — e.g. "KHI"
- destination_code (str) — e.g. "LHE"

Rename the existing origin and destination columns to store full city names:
- origin → "Karachi"
- destination → "Lahore"

In /backend/schemas.py, update FlightOut to include all four fields:
origin, origin_code, destination, destination_code

In /backend/seed.py, update all 15 flights to have both full name and code.
Use this mapping:
KHI = Karachi, LHE = Lahore, ISB = Islamabad,
DXB = Dubai, DOH = Doha, AUH = Abu Dhabi,
MUX = Multan, SKT = Sialkot, PEW = Peshawar

Example seed entry format:
origin="Karachi", origin_code="KHI",
destination="Dubai", destination_code="DXB"

In /backend/main.py, update the search logic for GET /flights/search:
- origin param: match against BOTH origin (full name, case-insensitive) 
  AND origin_code (case-insensitive). Either match returns the flight.
- destination param: same dual-match logic.
- date param: unchanged.

Drop and recreate the database, then re-run seed.py to repopulate.

Test: search with "KHI" should return same results as searching "Karachi".

Commit: "fix: add full city names and dual search by name or airport code"

----------------

Prompt 10 (rework of the Frontend after the change of naming schemes)

Redesign the flight cards in /frontend/public/style.css and 
/frontend/public/app.js to be full-width horizontal cards, 
one per row, inspired by professional flight search UIs.

STYLE CHANGES in style.css:

Change #flights-grid from CSS grid to flex column:
  display: flex;
  flex-direction: column;
  gap: 16px;

.flight-card redesign:
  display: grid;
  grid-template-columns: 180px 1fr auto;
  align-items: center;
  gap: 24px;
  padding: 24px 32px;
  border-radius: 12px;
  width: 100%;
  box-sizing: border-box;

Left column (.card-left):
  display: flex;
  flex-direction: column;
  gap: 4px;
  - Flight number: font-weight 700, font-size 1rem, color var(--dark)
  - Departure date: font-size 0.85rem, color var(--muted)
  - Badge (e.g. "Direct"): small pill, background #EFF6FF, 
    color var(--blue), font-size 0.75rem, padding 2px 10px, border-radius 20px

Center column (.card-center):
  display: flex;
  align-items: center;
  gap: 0;
  flex: 1;

  .departure-block and .arrival-block:
    display: flex;
    flex-direction: column;
    min-width: 160px;
    - Time: font-size 1.6rem, font-weight 700, color var(--dark)
    - City full name: font-size 1rem, font-weight 600, color var(--dark)
    - City code: font-size 0.8rem, color var(--muted)

  .flight-line (the middle connector):
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    padding: 0 20px;
    - Top: stops text e.g. "Direct" or "1 Stop", font-size 0.8rem, color var(--muted)
    - Middle: horizontal line with ✈ icon centered, color var(--muted)
    - Bottom: duration e.g. "2h 15m", font-size 0.85rem, color var(--muted)

Right column (.card-right):
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 12px;
  - Seats badge: if ≤5 show orange "X seats left", else muted "X seats available"
  - Price: font-size 1.5rem, font-weight 800, color var(--blue), 
    prefixed with "PKR " in smaller normal weight span
  - "Book Now" button (.btn-orange), full width of right column

MARKUP CHANGES in app.js — update renderFlightCard() to output this structure:

<div class="card flight-card">
  <div class="card-left">
    <span class="flight-number">PK-301</span>
    <span class="flight-date">Mon 12 May</span>
    <span class="badge-direct">Direct</span>
  </div>
  <div class="card-center">
    <div class="departure-block">
      <span class="time">14:30</span>
      <span class="city-name">Karachi</span>
      <span class="city-code">KHI</span>
    </div>
    <div class="flight-line">
      <span class="stops-text">Direct</span>
      <div class="line-with-icon">──────✈──────</div>
      <span class="duration">2h 15m</span>
    </div>
    <div class="arrival-block">
      <span class="time">16:45</span>
      <span class="city-name">Lahore</span>
      <span class="city-code">LHE</span>
    </div>
  </div>
  <div class="card-right">
    <span class="seats-badge">...</span>
    <span class="price"><span class="price-currency">PKR </span>12,500</span>
    <button class="btn-orange" data-flight-id="1">Book Now</button>
  </div>
</div>

For the departure time: extract just the time portion (HH:MM) from departure_datetime.
For the arrival: calculate arrival = departure + duration_minutes.
Duration display: convert minutes to "Xh Ym" format.

Reload the page and confirm cards are full width, readable, and clean.

Commit: "feat: redesign flight cards to full-width horizontal layout"

-------------------------------------------------------------------------------
(Prompts for further enhancements)

prompt 10 (Backend: Seat Map Endpoint + Frontend Integration)

Task: Implement Visual Seat Map with Live Availability
Update the application to include a visual seat selection system. All code must adhere to the marking rubric, ensuring high code quality, correct HTTP codes, and proper documentation.

Phase 1: Backend Implementation
1. Models & Database (/backend/models.py & /backend/seed.py)
Update Model: Add an integer column total_seats to the Flight model.

Seed Data: Update all 15 flights in seed.py.

Set total_seats = 60 (representing a 10 rows × 6 seats configuration).

Set seats_available = 60 for most flights.

Pick 2-3 flights to have lower seats_available (e.g., 55, 57) and pre-insert confirmed Bookings with specific seat numbers (e.g., "3A", "7C", "12F").

2. Schemas (/backend/schemas.py)
SeatStatus: { seat: str, status: str } (where status is "available" or "booked").

SeatMapResponse: { flight_id: int, seats: List[SeatStatus] }.

3. API Logic (/backend/main.py)
GET /flights/{flight_id}/seats:

Return 404 if the flight is missing.

Generate a layout of 60 seats: Rows 1–10, Columns A–F (e.g., "1A" to "10F").

Cross-reference with the Bookings table for confirmed statuses.

Return a SeatMapResponse.

POST /bookings Validation:

Verify the submitted seat_number exists in the 1-10, A-F grid. Return 400 "Invalid seat number" if it does not.

Maintain existing checks for seat availability.

Commit: feat: add seat map endpoint with live availability

Phase 2: Frontend Implementation
1. Styling (/frontend/public/style.css)
Implement the following classes for a professional UI:

.seat-map-container: Margin 16px 0.

.cabin-layout: A flex container (column) with max-height: 280px, overflow-y: auto, and a 1px solid #E2E8F0 border.

.seat-row: Flex layout with a 20px width .row-number.

.aisle-gap: A 16px width spacer between seats C and D.

.seat-btn: 36px square buttons with hover states for available seats and specific styles for .selected (blue) and .booked (grey, cursor: not-allowed).

.seat-legend: A footer showing "Available", "Selected", and "Booked" status colors.

2. Interactive Logic (/frontend/public/app.js)
Update openBookingModal:

Immediately fetch the seat map from the new GET endpoint.

Render the 10x6 grid dynamically.

Selection Logic: Clicking an available seat must update a selectedSeat variable, toggle the .selected class, and display "Selected: [Seat]" in the UI.

Form Submission:

Remove the old text input.

Prevent submission and show an error if selectedSeat is null.

Pass selectedSeat as the seat_number in the POST request.

Commit: feat: add interactive seat picker with live availability map

