# backend/app/seed_data.py
from .database import SessionLocal, engine
from .models import Base, Station
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        s1 = Station(
            name="Test Station A",
            provider="ProviderA",
            geom=from_shape(Point(73.8567, 18.5204), srid=4326),  # Pune approx lon,lat
            connectors=[{"type":"CCS","count":2}],
            price_per_kwh=12.5,
            power_kw=50,
            rating=4.5
        )
        s2 = Station(
            name="Test Station B",
            provider="ProviderB",
            geom=from_shape(Point(73.8660, 18.5250), srid=4326),
            connectors=[{"type":"Type2","count":1}],
            price_per_kwh=10,
            power_kw=22,
            rating=4.0
        )
        db.add_all([s1, s2])
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
