# FlightHub

Internal flight search & booking tool made by Abdullah Javed.
Github account: https://github.com/Abdullah-Javed127
Email: abdullah127c@gmail.com

## Prerequisites
- Python 3.10+
- Node.js 18+

## Backend Setup
1. `cd backend`
2. `python -m venv venv`
3. Activate environment (`venv\Scripts\activate` on Windows, `source venv/bin/activate` on Mac/Linux)
4. `pip install -r requirements.txt`
5. `python seed.py`
6. `uvicorn main:app --reload --port 8000`

## Frontend Setup
1. `cd frontend`
2. `npm install`
3. `node server.js`
4. Open `http://localhost:3000`

## Running Tests
From the project root directory:
```
pytest tests/test_api.py -v
```

## Assumptions
- The application is an internal tool, meaning authentication is omitted for simplicity.
- Flight times and prices are mocked realistically but operate entirely locally.
- All seeded flights assume a fixed small economy aircraft layout (Total Seats: 60, across 10 rows and A-F columns).
- A basic Vanilla JS architecture is used with interactive components (like the visual seat picker and skeleton loaders) to keep overhead low while maintaining a premium feel.
- Timezones are inherently local to the server for the purpose of the MVP.
