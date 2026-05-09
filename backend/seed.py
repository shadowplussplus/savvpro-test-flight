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
    
    # Pre-book some seats for the first 3 flights
    pre_booked_seats = ["3A", "7C", "12F", "1A", "5B"] # Note: we use valid layout logic later so 12F is technically out of 10 rows? Prompt says: "e.g. 3A, 7C, 12F". But wait, prompt also says "rows 1-10, A-F". I will use valid rows 1-10. So let's do 3A, 7C, 10F.
    pre_booked_seats = ["3A", "7C", "10F", "1A", "5B"]
    
    for i in range(3):
        flight = flights_to_create[i]
        seats_to_book = random.sample(pre_booked_seats, k=random.randint(2, 4))
        for seat in seats_to_book:
            booking = Booking(
                booking_reference="FH-" + str(uuid.uuid4())[:6].upper(),
                flight_id=flight.id,
                passenger_name=f"Passenger {seat}",
                passport_number=f"AB{random.randint(1000, 9999)}",
                seat_number=seat,
                status="confirmed"
            )
            db.add(booking)
            flight.seats_available -= 1
            
    db.commit()
    
    print(f"Seeded {len(flights_to_create)} flights with pre-bookings")
    db.close()

if __name__ == "__main__":
    seed()
