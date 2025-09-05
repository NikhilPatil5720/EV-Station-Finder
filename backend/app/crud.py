# backend/app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy import text

def create_station(db: Session, station: schemas.StationCreate):
    geom = from_shape(Point(station.lon, station.lat), srid=4326)
    db_obj = models.Station(
        name=station.name,
        provider=station.provider,
        geom=geom,
        connectors=station.connectors,
        price_per_kwh=station.price_per_kwh,
        power_kw=station.power_kw,
        amenities=station.amenities,
        rating=station.rating
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

def get_station(db: Session, station_id: int):
    return db.query(models.Station).filter(models.Station.id==station_id).first()

def get_nearby_stations(db: Session, lon: float, lat: float, radius_meters: int=5000, limit: int=20):
    # Use ST_DWithin with geography to measure meters distance
    sql = text(f"""
        SELECT id, name, provider, price_per_kwh, power_kw, rating,
               ST_X(ST_AsText(geom)) as lon_text, ST_Y(ST_AsText(geom)) as lat_text,
               ST_Distance(geom::geography, ST_SetSRID(ST_MakePoint(:lon, :lat),4326)::geography) as distance_m
        FROM stations
        WHERE ST_DWithin(geom::geography, ST_SetSRID(ST_MakePoint(:lon, :lat),4326)::geography, :radius)
        ORDER BY distance_m
        LIMIT :limit
    """)
    res = db.execute(sql, {"lon": lon, "lat": lat, "radius": radius_meters, "limit": limit})
    return [dict(r) for r in res]

def create_booking(db: Session, booking: schemas.BookingCreate):
    db_obj = models.Booking(
        user_id=booking.user_id,
        station_id=booking.station_id,
        connector_type=booking.connector_type,
        start_time=booking.start_time,
        end_time=booking.end_time,
        status="reserved"
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj
