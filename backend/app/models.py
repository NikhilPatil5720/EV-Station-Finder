# backend/app/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    provider = Column(String, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    # For MCDM
    price_per_kwh = Column(Float, nullable=True)   # cost criterion (minimize)
    power_kw = Column(Float, nullable=True)        # benefit criterion (maximize)
    rating = Column(Float, nullable=True)          # benefit criterion (maximize)

    # For queueing
    num_chargers = Column(Integer, default=2)      # c
    avg_session_mins = Column(Float, default=30.0) # service time ~ 1/mu

    status = relationship("StationStatus", back_populates="station", uselist=False)
    bookings = relationship("Booking", back_populates="station")


class StationStatus(Base):
    __tablename__ = "station_status"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    available_ports = Column(Integer, default=0)
    queue_length = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)

    station = relationship("Station", back_populates="status")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    connector_type = Column(String, nullable=True)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    status = Column(String, default="reserved")

    station = relationship("Station", back_populates="bookings")
