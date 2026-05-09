from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from database import engine, Base, get_db
from models import Flight
from schemas import FlightOut, SearchParams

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
        query = query.filter(func.lower(Flight.origin) == params.origin.lower())
    if params.destination:
        query = query.filter(func.lower(Flight.destination) == params.destination.lower())
    if params.date:
        query = query.filter(func.strftime('%Y-%m-%d', Flight.departure_datetime) == params.date)
        
    flights = query.all()
    
    flight_dicts = [FlightOut.model_validate(f).model_dump() for f in flights]
    
    if not flights:
        return {"flights": [], "message": "No flights found matching your search."}
    
    return {"flights": flight_dicts, "message": None}
