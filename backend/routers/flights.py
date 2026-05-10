"""Flights router."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import date, datetime, timedelta

from database import get_db, Flight, get_available_seat_labels
from schemas import FlightResponse, FlightListResponse, AvailableSeatsResponse

router = APIRouter()


def _resp(f): return FlightResponse.model_validate(f)


@router.get("/routes", summary="Distinct airports for dropdowns")
def get_routes(db: Session = Depends(get_db)):
    origins = db.query(Flight.origin, Flight.origin_city).distinct().all()
    dests   = db.query(Flight.destination, Flight.destination_city).distinct().all()
    airports = {code: city for code, city in list(origins) + list(dests)}
    return {"airports": [{"code": k, "city": v} for k, v in sorted(airports.items(), key=lambda x: x[1])]}


@router.get("", response_model=FlightListResponse, summary="List / search flights")
def list_flights(
    origin: Optional[str]  = Query(None),
    destination: Optional[str] = Query(None),
    departure_date: Optional[date] = Query(None),
    available_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    q = db.query(Flight)
    if origin:
        q = q.filter(func.upper(Flight.origin) == origin.upper())
    if destination:
        q = q.filter(func.upper(Flight.destination) == destination.upper())
    if departure_date:
        start = datetime.combine(departure_date, datetime.min.time())
        q = q.filter(Flight.departure_dt >= start, Flight.departure_dt < start + timedelta(days=1))
    if available_only:
        q = q.filter(Flight.available_seats > 0)
    flights = q.order_by(Flight.departure_dt).all()
    return FlightListResponse(total=len(flights), flights=[_resp(f) for f in flights])


@router.get("/{flight_id}", response_model=FlightResponse, summary="Single flight")
def get_flight(flight_id: str, db: Session = Depends(get_db)):
    f = db.query(Flight).filter(Flight.id == flight_id.upper()).first()
    if not f:
        raise HTTPException(404, f"Flight '{flight_id}' not found")
    return _resp(f)


@router.get("/{flight_id}/seats", response_model=AvailableSeatsResponse, summary="Available seats")
def available_seats(flight_id: str, db: Session = Depends(get_db)):
    f = db.query(Flight).filter(Flight.id == flight_id.upper()).first()
    if not f:
        raise HTTPException(404, f"Flight '{flight_id}' not found")
    seats = get_available_seat_labels(flight_id.upper(), db)
    return AvailableSeatsResponse(flight_id=flight_id.upper(), available_seats=seats, total_available=len(seats))
