from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List, Optional
import uuid

from database import engine, Base, get_db
from models import Flight, Booking
from schemas import FlightOut, SearchParams, BookingCreate, BookingOut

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

@app.post("/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(booking_in: BookingCreate, db: Session = Depends(get_db)):
    flight = db.query(Flight).filter(Flight.id == booking_in.flight_id).first()
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
        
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
    if not ref and not name:
        raise HTTPException(status_code=400, detail="Please provide a booking reference or passenger name")
        
    query = db.query(Booking)
    conditions = []
    
    if ref:
        conditions.append(Booking.booking_reference == ref)
    if name:
        conditions.append(Booking.passenger_name.ilike(f"%{name}%"))
        
    query = query.filter(or_(*conditions))
    return query.all()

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
