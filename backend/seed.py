from datetime import datetime, timedelta
import random

from database import engine, Base, SessionLocal
from models import Flight, Booking
import uuid

def seed():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    routes = [
        ("KHI", "LHE", 120),
        ("LHE", "ISB", 60),
        ("ISB", "KHI", 120),
        ("KHI", "ISB", 120),
        ("LHE", "KHI", 120),
        ("ISB", "LHE", 60),
        ("LHE", "DXB", 210),
        ("KHI", "DOH", 150),
        ("ISB", "AUH", 240),
        ("KHI", "DXB", 130),
    ]

    city_map = {
        "KHI": "Karachi",
        "LHE": "Lahore",
        "ISB": "Islamabad",
        "DXB": "Dubai",
        "DOH": "Doha",
        "AUH": "Abu Dhabi",
        "MUX": "Multan",
        "SKT": "Sialkot",
        "PEW": "Peshawar"
    }

    flights_to_create = []
    base_time = datetime.now()
    
    for i in range(15):
        route = routes[i % len(routes)]
        origin_code, destination_code, duration = route
        origin = city_map[origin_code]
        destination = city_map[destination_code]
        
        days_ahead = random.randint(1, 30)
        flight_time = base_time + timedelta(days=days_ahead, hours=random.randint(0, 23))
        
        # Vary prices and seats
        price = random.uniform(8000.0, 45000.0)
        flight = Flight(
            flight_number=f"PK{100 + i}",
            origin=origin,
            origin_code=origin_code,
            destination=destination,
            destination_code=destination_code,
            departure_datetime=flight_time,
            duration_minutes=duration,
            price_per_seat=round(price, 2),
            seats_available=60,
            total_seats=60
        )
        flights_to_create.append(flight)
    
    db.add_all(flights_to_create)
    db.commit()
    
    # Initial state: All flights have 60 seats available and no pre-bookings
    for flight in flights_to_create:
        flight.seats_available = 60
    
    db.commit()
    db.close()
    print("Seeded 15 flights with 60 seats available each. No pre-bookings added.")

if __name__ == "__main__":
    seed()
