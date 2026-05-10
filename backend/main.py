"""FlightHub — FastAPI entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import init_db, seed_flights
from routers import flights, bookings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_flights()
    yield


app = FastAPI(
    title="FlightHub API",
    description="Internal flight search and booking system.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(flights.router, prefix="/api/flights", tags=["Flights"])
app.include_router(bookings.router, prefix="/api/bookings", tags=["Bookings"])


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "service": "FlightHub API", "version": "1.0.0"}
