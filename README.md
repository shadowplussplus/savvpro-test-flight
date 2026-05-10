# FlightHub — Flight search & booking

Internal tool for a small travel agency: **list/search flights**, **book seats**, **view bookings**, **cancel** (restores inventory). Stack: **FastAPI + SQLite** backend, **Express** static frontend.

Full specification: [`TASK.md`](TASK.md). Design decisions: [`ARCHITECTURE.md`](ARCHITECTURE.md). Operator docs: [`USER_GUIDE.md`](USER_GUIDE.md). AI workflow notes: [`AI_USAGE.md`](AI_USAGE.md).

---

## Prerequisites

- **Python 3.11+** (3.13 tested)
- **Node.js 18+**
- No external services — everything is local.

---

## Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API base: **http://127.0.0.1:8000**
- SQLite file (default): `backend/flighthub.db` (created on first run, seeded if empty)
- Override DB URL: `set DATABASE_URL=sqlite:///C:/path/custom.db` (Windows) / `export DATABASE_URL=...` (Unix)

---

## Frontend (Express)

```bash
cd frontend
npm install
npm start
```

- UI: **http://localhost:3000**
- The page calls the API at **http://127.0.0.1:8000** (see `public/app.js`). Start the backend first.

---

## Tests

From the repository root:

```bash
pip install -r backend/requirements.txt -r requirements-dev.txt
pytest
```

There are **four** tests (minimum required: three, including at least one **business rule** — “no seats remaining” rejects booking).

---

## Assumptions

- **Currency:** Prices are stored as decimal numbers; the UI formats them as **USD** for display only.
- **Time zones:** Flight times are stored with UTC; filters use the **UTC calendar date**.
- **Passenger lookup:** **Exact** match on full name as stored (case-sensitive).
- **Cancellation:** `DELETE /api/bookings/{reference}` sets status to `CANCELLED` and increments `seats_available`. A second cancel returns **409**.

---

## Fork workflow (assessment)

If you are submitting via the SavvyPro fork process, create your branch `candidate-<username>` and push per the instructions in the original fork guide from the upstream repository.
