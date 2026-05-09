from database import SessionLocal
from models import Flight

def test():
    db = SessionLocal()
    print("Querying flights...")
    flights = db.query(Flight).all()
    print(f"Found {len(flights)} flights")
    db.close()

if __name__ == "__main__":
    test()
