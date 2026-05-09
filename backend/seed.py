from datetime import datetime, timedelta
import random

from database import engine, Base, SessionLocal
from models import Flight

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    if db.query(Flight).count() > 0:
        print("Database already seeded")
        db.close()
        return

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
        seats = random.choice([3, 5, 10, 25, 40])
        
        flight = Flight(
            flight_number=f"PK{100 + i}",
            origin=origin,
            origin_code=origin_code,
            destination=destination,
            destination_code=destination_code,
            departure_datetime=flight_time,
            duration_minutes=duration,
            price_per_seat=round(price, 2),
            seats_available=seats
        )
        flights_to_create.append(flight)
    
    db.add_all(flights_to_create)
    db.commit()
    print(f"Seeded {len(flights_to_create)} flights")
    db.close()

if __name__ == "__main__":
    seed()
