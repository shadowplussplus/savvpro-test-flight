from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List, Optional
import uuid

from database import engine, Base, get_db
from models import Flight, Booking
from schemas import FlightOut, SearchParams, BookingCreate, BookingOut, SeatMapResponse, SeatStatus

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FlightHub API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/flights", response_model=List[FlightOut])
def get_flights(db: Session = Depends(get_db)):
    flights = db.query(Flight).filter(Flight.seats_available > 0).all()
    return flights

@app.get("/flights/search")
def search_flights(params: SearchParams = Depends(), db: Session = Depends(get_db)):
    if params.origin and params.destination:
        city_aliases = {
            "karachi": "khi",
            "lahore": "lhe",
            "islamabad": "isb",
            "dubai": "dxb",
            "doha": "doh",
            "abu dhabi": "auh",
            "multan": "mux",
            "sialkot": "skt",
            "peshawar": "pew"
        }
        o_norm = city_aliases.get(params.origin.lower(), params.origin.lower())
        d_norm = city_aliases.get(params.destination.lower(), params.destination.lower())
        
        if o_norm == d_norm:
            return {"flights": [], "message": "The origin and destination is the same."}

    query = db.query(Flight).filter(Flight.seats_available > 0)
    
    if params.origin:
        query = query.filter(or_(
            func.lower(Flight.origin) == params.origin.lower(),
            func.lower(Flight.origin_code) == params.origin.lower()
        ))
    if params.destination:
        query = query.filter(or_(
            func.lower(Flight.destination) == params.destination.lower(),
            func.lower(Flight.destination_code) == params.destination.lower()
        ))
    if params.date:
        query = query.filter(func.strftime('%Y-%m-%d', Flight.departure_datetime) == params.date)
        
    flights = query.all()
    
    flight_dicts = [FlightOut.model_validate(f).model_dump() for f in flights]
    
    if not flights:
        return {"flights": [], "message": "No flights found matching your search. Please try with different origin and destination."}
    
    return {"flights": flight_dicts, "message": None}

@app.get("/flights/{flight_id}/seats", response_model=SeatMapResponse)
def get_flight_seats(flight_id: int, db: Session = Depends(get_db)):
    flight = db.query(Flight).filter(Flight.id == flight_id).first()
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
        
    bookings = db.query(Booking).filter(
        Booking.flight_id == flight_id,
        Booking.status == "confirmed"
    ).all()
    
    booked_seats = {b.seat_number for b in bookings}
    seats = []
    for row in range(1, 11):
        for seat in "ABCDEF":
            seat_id = f"{row}{seat}"
            status = "booked" if seat_id in booked_seats else "available"
            seats.append(SeatStatus(seat=seat_id, status=status))
            
    return SeatMapResponse(flight_id=flight_id, seats=seats)


@app.post("/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(booking_in: BookingCreate, db: Session = Depends(get_db)):
    flight = db.query(Flight).filter(Flight.id == booking_in.flight_id).first()
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
        
    valid_seats = {f"{row}{seat}" for row in range(1, 11) for seat in "ABCDEF"}
    if booking_in.seat_number not in valid_seats:
        raise HTTPException(status_code=400, detail="Invalid seat number.")
        
    if flight.seats_available <= 0:
        raise HTTPException(status_code=409, detail="This flight is fully booked")
        
    existing_seat = db.query(Booking).filter(
        Booking.flight_id == booking_in.flight_id,
        Booking.seat_number == booking_in.seat_number,
        Booking.status == "confirmed"
    ).first()
    
    if existing_seat:
        raise HTTPException(status_code=409, detail="This seat is already taken")
        
    ref = "FH-" + str(uuid.uuid4())[:6].upper()
    
    new_booking = Booking(
        booking_reference=ref,
        flight_id=booking_in.flight_id,
        passenger_name=booking_in.passenger_name,
        passport_number=booking_in.passport_number,
        seat_number=booking_in.seat_number,
        status="confirmed"
    )
    
    db.add(new_booking)
    flight.seats_available -= 1
    db.commit()
    db.refresh(new_booking)
    
    return new_booking

@app.get("/bookings", response_model=List[BookingOut])
def get_bookings(
    ref: Optional[str] = None, 
    name: Optional[str] = None, 
    db: Session = Depends(get_db)
):
    query = db.query(Booking)
    conditions = []
    
    if ref:
        conditions.append(Booking.booking_reference == ref)
    if name:
        conditions.append(Booking.passenger_name.ilike(name))
        
    if conditions:
        from sqlalchemy import and_
        query = query.filter(and_(*conditions))
        
    return query.order_by(Booking.created_at.desc()).all()

@app.delete("/bookings/{booking_reference}", response_model=BookingOut)
def cancel_booking(booking_reference: str, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.booking_reference == booking_reference).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking is already cancelled")
        
    booking.status = "cancelled"
    booking.flight.seats_available += 1
    
    db.commit()
    db.refresh(booking)
    
    return booking
