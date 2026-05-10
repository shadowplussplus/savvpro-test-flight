# AI usage — FlightHub

## Tool

**Cursor** (in-editor agent) was used as the primary AI coding assistant for this assessment.

## How it was used

- Requirements were taken from `TASK.md`; the agent drafted **`ARCHITECTURE.md`** (data model, API surface, and documented resolutions for deliberate ambiguities: overbooking rule and UI priorities).
- Implementation was generated iteratively: FastAPI + SQLAlchemy + SQLite backend, Express static frontend, pytest suite, and documentation files (`README.md`, `USER_GUIDE.md`, this file).
- The agent ran **pytest** locally and adjusted tests (SQLAlchemy 2 query style, SQLite `:memory:` pooling via `StaticPool`) after failures.

## Example prompts (paraphrased)

- “Read `TASK.md` fully, write `ARCHITECTURE.md`, then build the application.”
- “Ensure booking fails when no seats remain and cancellation restores inventory.”

## What went wrong / corrections

- **SQLite in-memory tests:** The default `:memory:` SQLite setup creates a separate empty database per connection, so tests saw empty tables while the API used another connection. **Fix:** use `StaticPool` for in-memory SQLite in `backend/app/database.py`, and reset schema inside the `client` fixture before each test.
- **ORM usage in tests:** An early draft used legacy `Table.select()` patterns; **fix:** use SQLAlchemy 2 `select(Model)...scalar_one()` consistently.

## Human review

You should still skim security (none expected for a local toy app), dependency versions, and that URLs/ports match your environment before submitting.
