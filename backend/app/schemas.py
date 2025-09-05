# backend/app/schemas.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class StationCreate(BaseModel):
    name: str
    provider: Optional[str] = None
    latitude: float
    longitude: float
    price_per_kwh: Optional[float] = None
    power_kw: Optional[float] = None
    rating: Optional[float] = None
    num_chargers: Optional[int] = 2
    avg_session_mins: Optional[float] = 30.0

class StationOut(BaseModel):
    id: int
    name: str
    provider: Optional[str]
    latitude: float
    longitude: float
    price_per_kwh: Optional[float]
    power_kw: Optional[float]
    rating: Optional[float]
    num_chargers: int
    avg_session_mins: float

    class Config:
        from_attributes = True

class StatusUpdate(BaseModel):
    station_id: int
    available_ports: int
    queue_length: int

class BookingCreate(BaseModel):
    user_id: str
    station_id: int
    connector_type: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class BookingOut(BaseModel):
    id: int
    user_id: str
    station_id: int
    connector_type: Optional[str]
    start_time: datetime
    end_time: Optional[datetime]
    status: str

    class Config:
        from_attributes = True
