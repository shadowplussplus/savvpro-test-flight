# ✈ FlightHub — Internal Flight Booking System

A full-stack internal booking tool for travel agency staff. Search available flights, book seats for passengers, view bookings by name or reference, and cancel when needed.

---

## Tech Stack

| Layer    | Technology                    |
|----------|-------------------------------|
| Backend  | Python · FastAPI · SQLAlchemy |
| Database | SQLite (file-based, local)    |
| Frontend | Node.js · Express · Vanilla JS|

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **pip** and **npm**

---

## Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/hariscs414/savvpro-test-flight.git
cd savvpro-test-flight
git checkout candidate-hariscs414
```

### 2. Start the Backend (FastAPI)

```bash
cd backend

# Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# Install dependencies
venv\Scripts\activate
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**  
Interactive Swagger docs at: **http://localhost:8000/docs**

> **Note:** On first startup the database is created automatically (`flighthub.db`) and seeded with 20 sample flights.

---

### 3. Start the Frontend (Express)

Open a **second terminal**:

```bash
cd frontend
npm install
node server.js
```

The UI will be available at: **http://localhost:3000**

---

## Running Tests

```bash
# From the project root (with venv active)
pip install pytest httpx
pytest tests/ -v
```

All 27 tests should pass.

---

## Project Structure

```
flighthub/
├── backend/
│   ├── main.py           # FastAPI application entry point
│   ├── database.py       # SQLAlchemy models, session, seed data
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── routers/
│   │   ├── flights.py    # GET /api/flights endpoints
│   │   └── bookings.py   # POST/GET/DELETE /api/bookings endpoints
│   └── requirements.txt
├── frontend/
│   ├── server.js         # Express server (serves static files)
│   ├── package.json
│   └── public/
│       └── index.html    # Single-page application
├── tests/
│   └── test_flighthub.py # 27 tests covering all features
├── README.md
├── ARCHITECTURE.md
├── AI_USAGE.md
├── USER_GUIDE.md
└── .gitignore
```

---

## Assumptions

1. **Currency** — all prices are in USD.
2. **Seat layout** — Boeing/Airbus standard: rows 1–30, columns A–F (window/aisle/window × 2 with aisle gap between C and D).
3. **Timezone** — all times stored and returned as UTC. The UI renders in the user's local browser timezone.
4. **Passport uniqueness** — the same passport number can appear on multiple bookings (different flights or re-booking after cancellation). This mirrors real-world booking behaviour where the agency doesn't enforce uniqueness.
5. **No authentication** — this is an internal staff tool; auth is out of scope per the brief.
6. **No payment** — bookings are confirmed immediately, per the brief.
