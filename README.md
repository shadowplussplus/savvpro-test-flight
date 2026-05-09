# FlightHub

Internal flight search & booking tool.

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
1. `cd tests`
2. `pytest test_api.py -v`

## Assumptions
- The application is an internal tool, meaning authentication is omitted for simplicity.
- Flight times and prices are mocked realistically but operate entirely locally.
- A basic Vanilla JS architecture is used rather than React/Vue to keep overhead low.
- Timezones are inherently local to the server for the purpose of the MVP.
