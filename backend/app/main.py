# # # backend/app/main.py
# # from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
# # from sqlalchemy.orm import Session
# # from typing import List
# # from math import radians, sin, cos, asin, sqrt, factorial
# # from database import Base, engine, SessionLocal
# # from ingest import fetch_stations
# # import time

# # import threading
# # import models
# # import models, schemas
# # models.Base.metadata.create_all(bind=engine)

# # app = FastAPI(title="EV Project Backend (SQLite)")

# # from fastapi.middleware.cors import CORSMiddleware

# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # # ---------- Database Dependency ----------
# # def get_db():
# #     db = SessionLocal()
# #     try:
# #         yield db
# #     finally:
# #         db.close()

# # # ---------- Home ----------
# # @app.get("/")
# # def home():
# #     return {"message": "EV Project Running 🚗⚡ (SQLite)"}

# # # ---------- Helpers ----------
# # def haversine_km(lat1, lon1, lat2, lon2):
# #     R = 6371.0
# #     dlat = radians(lat2 - lat1)
# #     dlon = radians(lon2 - lon1)
# #     a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
# #     c = 2 * asin(sqrt(a))
# #     return R * c

# # # ---------- Stations ----------
# # @app.post("/stations", response_model=schemas.StationOut)
# # def add_station(payload: schemas.StationCreate, db: Session = Depends(get_db)):
# #     s = models.Station(**payload.model_dump())
# #     db.add(s)
# #     db.commit()
# #     db.refresh(s)
# #     st = models.StationStatus(station_id=s.id, available_ports=s.num_chargers, queue_length=0)
# #     db.add(st)
# #     db.commit()
# #     return s

# # @app.get("/stations", response_model=List[schemas.StationOut])
# # def list_stations(db: Session = Depends(get_db)):
# #     return db.query(models.Station).all()

# # from pydantic import BaseModel

# # class StatusUpdate(BaseModel):
# #     station_id: int
# #     queue_length: int

# # @app.post("/status")
# # def update_status(payload: StatusUpdate, db: Session = Depends(get_db)):
# #     station_id = payload.station_id
# #     queue_length = payload.queue_length
# #     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
# #     if st:
# #         st.queue_length = queue_length
# #     else:
# #         st = models.StationStatus(station_id=station_id, queue_length=queue_length, available_ports=0)
# #         db.add(st)
# #     db.commit()
# #     db.refresh(st)
# #     return {"message": "Queue updated", "station_id": station_id, "queue_length": queue_length}


# # @app.get("/stations/nearby")
# # def nearby_stations(lat: float, lon: float, radius_km: float = 5.0, db: Session = Depends(get_db)):
# #     out = []
# #     stations = db.query(models.Station).all()
# #     for s in stations:
# #         d = haversine_km(lat, lon, s.latitude, s.longitude)
# #         if d <= radius_km:
# #             st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
# #             out.append({
# #                 "id": s.id,
# #                 "name": s.name,
# #                 "provider": s.provider,
# #                 "latitude": s.latitude,
# #                 "longitude": s.longitude,
# #                 "distance_km": round(d, 3),
# #                 "price_per_kwh": s.price_per_kwh,
# #                 "power_kw": s.power_kw,
# #                 "rating": s.rating,
# #                 "queue_length": st.queue_length if st else 0,   # ✅ Include queue
# #             })
# #     return sorted(out, key=lambda x: x["distance_km"])

# # #  ---------- Queue Simulation ----------
# # def release_port_after_time(station_id: int, mins: int):
# #     """
# #     Decrement queue and free a port after `mins`.
# #     Runs in a separate thread with its own DB session.
# #     """
# #     def task():
# #         print(f"[DEBUG] Timer started for {mins} mins at station {station_id}")
# #         time.sleep(mins * 60)
# #         db = SessionLocal()
# #         try:
# #             st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
# #             if st:
# #                 st.queue_length = max(0, st.queue_length - 1)
# #                 st.available_ports += 1
# #                 db.commit()
# #             print(f"[DEBUG] Queue updated for station {station_id} after {mins} mins.")
# #         finally:
# #             db.close()

# #     threading.Thread(target=task, daemon=True).start()

# # # ---------- Bookings ----------
# # @app.post("/bookings", response_model=schemas.BookingOut)
# # def create_booking(b: schemas.BookingCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
# #     s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
# #     if not s:
# #         raise HTTPException(404, "Station not found")

# #     booking = models.Booking(**b.model_dump())
# #     db.add(booking)
# #     db.commit()
# #     db.refresh(booking)

# #     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
# #     if st:
# #         st.queue_length += 1
# #         if st.available_ports > 0:
# #             st.available_ports -= 1
# #         db.commit()
# #         background_tasks.add_task(release_port_after_time, s.id, s.avg_session_mins, db)

# #     return booking

# # @app.get("/bookings", response_model=List[schemas.BookingOut])
# # def list_bookings(db: Session = Depends(get_db)):
# #     return db.query(models.Booking).all()

# # @app.get("/station-status/{station_id}")
# # def station_status(station_id: int, db: Session = Depends(get_db)):
# #     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
# #     if not st:
# #         raise HTTPException(404, "Station not found")
# #     s = db.query(models.Station).filter(models.Station.id == station_id).first()
# #     return {
# #         "station_id": station_id,
# #         "queue_length": st.queue_length,
# #         "available_ports": st.available_ports,
# #         "avg_session_mins": s.avg_session_mins if s else None
# #     }

# # # ---------- Wait Time (M/M/c) ----------
# # def erlang_c(lmbda, mu, c):
# #     rho = lmbda / (c * mu)
# #     if rho >= 1: return 1.0
# #     summ = sum((lmbda/mu)**n / factorial(n) for n in range(c))
# #     last = ((lmbda/mu)**c / (factorial(c) * (1 - rho)))
# #     P0 = 1.0 / (summ + last)
# #     Pc = last * P0
# #     return Pc

# # def mmc_wait_time_minutes(lmbda_per_hr, avg_session_mins, c):
# #     if c <= 0 or avg_session_mins <= 0: return None
# #     mu = 60.0 / avg_session_mins
# #     if lmbda_per_hr <= 0: return 0.0
# #     rho = lmbda_per_hr / (c * mu)
# #     if rho >= 1: return float("inf")
# #     Pc = erlang_c(lmbda_per_hr, mu, c)
# #     Wq_hours = (Pc * (1.0 / mu)) / (c * (1 - rho))
# #     return Wq_hours * 60.0

# # @app.get("/wait-time/{station_id}")
# # def wait_time(station_id: int, arrival_rate_per_hour: float = Query(4.0, ge=0.0), db: Session = Depends(get_db)):
# #     s = db.query(models.Station).filter(models.Station.id == station_id).first()
# #     if not s: raise HTTPException(404, "Station not found")
# #     wq_mins = mmc_wait_time_minutes(arrival_rate_per_hour, s.avg_session_mins, s.num_chargers)
# #     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
# #     return {
# #         "station_id": station_id,
# #         "num_chargers": s.num_chargers,
# #         "avg_session_mins": s.avg_session_mins,
# #         "arrival_rate_per_hour": arrival_rate_per_hour,
# #         "queue_length_now": st.queue_length if st else 0,
# #         "expected_wait_minutes": None if wq_mins is None else (9999 if wq_mins == float('inf') else round(wq_mins, 1))
# #     }

# # # ---------- Seed Demo ----------
# # @app.post("/seed-demo")
# # def seed_demo(db: Session = Depends(get_db)):
# #     db.query(models.Station).delete(); db.commit()
# #     stations = [
# #         models.Station(name="Baner Charging Hub", provider="Tata Power", latitude=18.5590, longitude=73.7890, price_per_kwh=12, power_kw=50, rating=4.5, num_chargers=5, avg_session_mins=40),
# #         models.Station(name="Hadapsar EV Station", provider="Jio BP", latitude=18.4967, longitude=73.9410, price_per_kwh=10, power_kw=60, rating=4.0, num_chargers=4, avg_session_mins=35),
# #         models.Station(name="Shivajinagar QuickCharge", provider="ChargeZone", latitude=18.5308, longitude=73.8478, price_per_kwh=11, power_kw=45, rating=4.2, num_chargers=3, avg_session_mins=30),
# #     ]
# #     db.add_all(stations); db.commit()
# #     return {"message": f"Seeded {len(stations)} stations"}







# # @app.get("/my-bookings/{user_id}")
# # def my_bookings(user_id: str, db: Session = Depends(get_db)):
# #     bookings = db.query(models.Booking).filter(models.Booking.user_id == user_id).all()
# #     result = []
# #     for b in bookings:
# #         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == b.station_id).first()
# #         s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
# #         result.append({
# #             "booking_id": b.id,
# #             "username": b.user_id,
# #             "station_name": s.name if s else "Unknown",
# #             "connector_type": b.connector_type,
# #             "start_time": b.start_time,
# #             "end_time": b.end_time,
# #             "queue_remaining": st.queue_length if st else 0,
# #             "status": b.status
# #         })
# #     return result




# # from fastapi import Query

# # # ---------- Ranked Stations ----------
# # @app.get("/ranked-stations")
# # def ranked_stations(
# #     lat: float,
# #     lon: float,
# #     radius_km: float = 10.0,
# #     w_distance: float = 0.3,
# #     w_price: float = 0.2,
# #     w_power: float = 0.2,
# #     w_queue: float = 0.2,
# #     w_rating: float = 0.1,
# #     db: Session = Depends(get_db)
# # ):
# #     stations = db.query(models.Station).all()
# #     ranked = []
# #     for s in stations:
# #         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
# #         queue_len = st.queue_length if st else 0
# #         dist = haversine_km(lat, lon, s.latitude, s.longitude)
# #         if dist > radius_km: 
# #             continue

# #         # Simple scoring: lower distance/price/queue = better, higher power/rating = better
# #         score = (
# #             w_distance * (1 / (1 + dist)) +
# #             w_price * (1 / (1 + s.price_per_kwh)) +
# #             w_power * s.power_kw +
# #             w_queue * (1 / (1 + queue_len)) +
# #             w_rating * s.rating
# #         )
# #         ranked.append({
# #             "entity": s,
# #             "distance_km": dist,
# #             "queue_length": queue_len,
# #             "score": score
# #         })
# #     ranked.sort(key=lambda x: x["score"], reverse=True)
# #     return ranked

# # # ---------- Top N Recommendations ----------
# # @app.get("/recommendations")
# # def recommendations(
# #     lat: float,
# #     lon: float,
# #     radius_km: float = 10.0,
# #     top_n: int = 3,
# #     w_distance: float = 0.3,
# #     w_price: float = 0.2,
# #     w_power: float = 0.2,
# #     w_queue: float = 0.2,
# #     w_rating: float = 0.1,
# #     db: Session = Depends(get_db)
# # ):
# #     ranked = ranked_stations(lat, lon, radius_km, w_distance, w_price, w_power, w_queue, w_rating, db)
# #     return ranked[:top_n]


# # # ---------- Ingest Stations ----------
# # @app.post("/ingest-stations")
# # def ingest_stations(lat: float, lon: float, db: Session = Depends(get_db)):
# #     data = fetch_stations(lat, lon)
# #     stations_added = []
# #     for item in data:
# #         try:
# #             station = models.Station(
# #                 name=item["AddressInfo"]["Title"],
# #                 latitude=item["AddressInfo"]["Latitude"],
# #                 longitude=item["AddressInfo"]["Longitude"],
# #                 price_per_kwh=20.0,
# #                 power_kw=50.0,
# #                 rating=4.0,
# #                 num_chargers=3,
# #                 avg_session_mins=30
# #             )
# #             db.add(station)
# #             stations_added.append(station)
# #         except Exception as e:
# #             print("⚠️ Skip station:", e)
# #     db.commit()
# #     return {"inserted": len(stations_added)}













# # //new version

# # backend/app/main.py
# from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy.orm import Session
# from typing import List
# from math import radians, sin, cos, asin, sqrt, factorial
# from datetime import datetime
# import threading
# import time

# from database import Base, engine, SessionLocal
# from ingest import fetch_stations
# import models, schemas

# models.Base.metadata.create_all(bind=engine)

# app = FastAPI(title="EV Project Backend (SQLite)")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # ---------- DB Dependency ----------
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# # ---------- Home ----------
# @app.get("/")
# def home():
#     return {"message": "EV Project Running 🚗⚡ (SQLite)"}

# # ---------- Helpers ----------
# def haversine_km(lat1, lon1, lat2, lon2):
#     R = 6371.0
#     dlat = radians(lat2 - lat1)
#     dlon = radians(lon2 - lon1)
#     a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
#     c = 2 * asin(sqrt(a))
#     return R * c

# # ---------- Stations ----------
# @app.post("/stations", response_model=schemas.StationOut)
# def add_station(payload: schemas.StationCreate, db: Session = Depends(get_db)):
#     s = models.Station(**payload.model_dump())
#     db.add(s)
#     db.commit()
#     db.refresh(s)
#     st = models.StationStatus(station_id=s.id, available_ports=s.num_chargers, queue_length=0)
#     db.add(st)
#     db.commit()
#     return s

# @app.get("/stations", response_model=List[schemas.StationOut])
# def list_stations(db: Session = Depends(get_db)):
#     return db.query(models.Station).all()

# from pydantic import BaseModel
# class StatusUpdate(BaseModel):
#     station_id: int
#     queue_length: int

# @app.post("/status")
# def update_status(payload: StatusUpdate, db: Session = Depends(get_db)):
#     st = db.query(models.StationStatus).filter(
#         models.StationStatus.station_id == payload.station_id
#     ).first()
#     if st:
#         st.queue_length = payload.queue_length
#     else:
#         st = models.StationStatus(
#             station_id=payload.station_id,
#             queue_length=payload.queue_length,
#             available_ports=0
#         )
#         db.add(st)
#     db.commit()
#     db.refresh(st)
#     return {"message": "Queue updated", "station_id": payload.station_id, "queue_length": payload.queue_length}

# @app.get("/stations/nearby")
# def nearby_stations(lat: float, lon: float, radius_km: float = 5.0, db: Session = Depends(get_db)):
#     out = []
#     stations = db.query(models.Station).all()
#     for s in stations:
#         d = haversine_km(lat, lon, s.latitude, s.longitude)
#         if d <= radius_km:
#             st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#             out.append({
#                 "id": s.id,
#                 "name": s.name,
#                 "provider": s.provider,
#                 "latitude": s.latitude,
#                 "longitude": s.longitude,
#                 "distance_km": round(d, 3),
#                 "price_per_kwh": s.price_per_kwh,
#                 "power_kw": s.power_kw,
#                 "rating": s.rating,
#                 "queue_length": st.queue_length if st else 0,
#                 "avg_session_mins": s.avg_session_mins,
#             })
#     return sorted(out, key=lambda x: x["distance_km"])

# # ---------- Queue Simulation ----------
# def release_port_after_time(station_id: int, mins: int):
#     """
#     Decrement queue and free a port after `mins`.
#     Runs in a separate thread with its own DB session.
#     """
#     def task():
#         print(f"[DEBUG] Timer started for {mins} mins at station {station_id}")
#         time.sleep(max(0, mins) * 60)
#         db = SessionLocal()
#         try:
#             st = db.query(models.StationStatus).filter(
#                 models.StationStatus.station_id == station_id
#             ).first()
#             if st:
#                 st.queue_length = max(0, st.queue_length - 1)
#                 st.available_ports += 1
#                 db.commit()
#             print(f"[DEBUG] Queue updated for station {station_id} after {mins} mins.")
#         finally:
#             db.close()

#     threading.Thread(target=task, daemon=True).start()

# # ---------- Bookings ----------
# @app.post("/bookings", response_model=schemas.BookingOut)
# def create_booking(b: schemas.BookingCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
#     s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
#     if not s:
#         raise HTTPException(404, "Station not found")

#     # Persist booking
#     booking = models.Booking(**b.model_dump())
#     db.add(booking)
#     db.commit()
#     db.refresh(booking)

#     # Queue + port accounting
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#     if st:
#         st.queue_length += 1
#         if st.available_ports > 0:
#             st.available_ports -= 1
#         db.commit()

#     # Determine minutes to hold the port = (end - start) fallback to avg_session_mins
#     mins = s.avg_session_mins
#     try:
#         start_dt = booking.start_time if isinstance(booking.start_time, datetime) else datetime.fromisoformat(str(booking.start_time))
#         end_dt = booking.end_time if isinstance(booking.end_time, datetime) else datetime.fromisoformat(str(booking.end_time))
#         diff = (end_dt - start_dt).total_seconds() / 60.0
#         if diff and diff > 0:
#             mins = int(round(diff))
#     except Exception as e:
#         print("[WARN] Could not parse booking duration; using station avg_session_mins:", e)

#     # Start background auto-release
#     background_tasks.add_task(release_port_after_time, s.id, mins)

#     return booking

# @app.get("/bookings", response_model=List[schemas.BookingOut])
# def list_bookings(db: Session = Depends(get_db)):
#     return db.query(models.Booking).all()

# @app.get("/station-status/{station_id}")
# def station_status(station_id: int, db: Session = Depends(get_db)):
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#     if not st:
#         raise HTTPException(404, "Station not found")
#     s = db.query(models.Station).filter(models.Station.id == station_id).first()
#     return {
#         "station_id": station_id,
#         "queue_length": st.queue_length,
#         "available_ports": st.available_ports,
#         "avg_session_mins": s.avg_session_mins if s else None
#     }

# # ---------- Wait Time (M/M/c) ----------
# def erlang_c(lmbda, mu, c):
#     rho = lmbda / (c * mu)
#     if rho >= 1: return 1.0
#     summ = sum((lmbda/mu)**n / factorial(n) for n in range(c))
#     last = ((lmbda/mu)**c / (factorial(c) * (1 - rho)))
#     P0 = 1.0 / (summ + last)
#     Pc = last * P0
#     return Pc

# def mmc_wait_time_minutes(lmbda_per_hr, avg_session_mins, c):
#     if c <= 0 or avg_session_mins <= 0: return None
#     mu = 60.0 / avg_session_mins
#     if lmbda_per_hr <= 0: return 0.0
#     rho = lmbda_per_hr / (c * mu)
#     if rho >= 1: return float("inf")
#     Pc = erlang_c(lmbda_per_hr, mu, c)
#     Wq_hours = (Pc * (1.0 / mu)) / (c * (1 - rho))
#     return Wq_hours * 60.0

# @app.get("/wait-time/{station_id}")
# def wait_time(station_id: int, arrival_rate_per_hour: float = Query(4.0, ge=0.0), db: Session = Depends(get_db)):
#     s = db.query(models.Station).filter(models.Station.id == station_id).first()
#     if not s: raise HTTPException(404, "Station not found")
#     wq_mins = mmc_wait_time_minutes(arrival_rate_per_hour, s.avg_session_mins, s.num_chargers)
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#     return {
#         "station_id": station_id,
#         "num_chargers": s.num_chargers,
#         "avg_session_mins": s.avg_session_mins,
#         "arrival_rate_per_hour": arrival_rate_per_hour,
#         "queue_length_now": st.queue_length if st else 0,
#         "expected_wait_minutes": None if wq_mins is None else (9999 if wq_mins == float('inf') else round(wq_mins, 1))
#     }

# # ---------- Seed Demo ----------
# @app.post("/seed-demo")
# def seed_demo(db: Session = Depends(get_db)):
#     db.query(models.Station).delete(); db.commit()
#     stations = [
#         models.Station(name="Baner Charging Hub", provider="Tata Power", latitude=18.5590, longitude=73.7890, price_per_kwh=12, power_kw=50, rating=4.5, num_chargers=5, avg_session_mins=40),
#         models.Station(name="Hadapsar EV Station", provider="Jio BP", latitude=18.4967, longitude=73.9410, price_per_kwh=10, power_kw=60, rating=4.0, num_chargers=4, avg_session_mins=35),
#         models.Station(name="Shivajinagar QuickCharge", provider="ChargeZone", latitude=18.5308, longitude=73.8478, price_per_kwh=11, power_kw=45, rating=4.2, num_chargers=3, avg_session_mins=30),
#     ]
#     db.add_all(stations); db.commit()
#     return {"message": f"Seeded {len(stations)} stations"}

# # ---------- My Bookings (flat list - backward compatible) ----------
# @app.get("/my-bookings/{user_id}")
# def my_bookings(user_id: str, db: Session = Depends(get_db)):
#     bookings = db.query(models.Booking).filter(models.Booking.user_id == user_id).all()
#     result = []
#     for b in bookings:
#         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == b.station_id).first()
#         s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
#         result.append({
#             "booking_id": b.id,
#             "username": b.user_id,
#             "station_name": s.name if s else "Unknown",
#             "connector_type": b.connector_type,
#             "start_time": b.start_time,
#             "end_time": b.end_time,
#             "queue_remaining": st.queue_length if st else 0,
#             "status": b.status
#         })
#     return result

# # ---------- My Bookings (split into upcoming/past) ----------
# @app.get("/my-bookings/{user_id}/split")
# def my_bookings_split(user_id: str, db: Session = Depends(get_db)):
#     bookings = db.query(models.Booking).filter(models.Booking.user_id == user_id).all()

#     def to_obj(b: models.Booking):
#         s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
#         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == b.station_id).first()
#         return {
#             "booking_id": b.id,
#             "username": b.user_id,
#             "station_name": s.name if s else "Unknown",
#             "connector_type": b.connector_type,
#             "start_time": b.start_time,
#             "end_time": b.end_time,
#             "queue_remaining": st.queue_length if st else 0,
#             "status": b.status
#         }

#     now = datetime.utcnow()
#     upcoming = [to_obj(b) for b in bookings if b.end_time and b.end_time > now]
#     past     = [to_obj(b) for b in bookings if b.end_time and b.end_time <= now]

#     # Upcoming: latest first; Past: oldest first
#     upcoming.sort(key=lambda x: x["start_time"], reverse=True)
#     past.sort(key=lambda x: x["start_time"])

#     return {"upcoming": upcoming, "past": past}

# # ---------- Ranked Stations ----------
# @app.get("/ranked-stations")
# def ranked_stations(
#     lat: float,
#     lon: float,
#     radius_km: float = 10.0,
#     w_distance: float = 0.3,
#     w_price: float = 0.2,
#     w_power: float = 0.2,
#     w_queue: float = 0.2,
#     w_rating: float = 0.1,
#     db: Session = Depends(get_db)
# ):
#     stations = db.query(models.Station).all()
#     ranked = []
#     for s in stations:
#         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#         queue_len = st.queue_length if st else 0
#         dist = haversine_km(lat, lon, s.latitude, s.longitude)
#         if dist > radius_km:
#             continue

#         score = (
#             w_distance * (1 / (1 + dist)) +
#             w_price * (1 / (1 + s.price_per_kwh)) +
#             w_power * s.power_kw +
#             w_queue * (1 / (1 + queue_len)) +
#             w_rating * s.rating
#         )
#         ranked.append({
#             "entity": s,
#             "distance_km": dist,
#             "queue_length": queue_len,
#             "score": score
#         })
#     ranked.sort(key=lambda x: x["score"], reverse=True)
#     return ranked


# # ---------- Top N Recommendations ----------
# @app.get("/recommendations")
# def recommendations(
#     lat: float,
#     lon: float,
#     radius_km: float = 10.0,
#     top_n: int = 3,
#     w_distance: float = 0.3,
#     w_price: float = 0.2,
#     w_power: float = 0.2,
#     w_queue: float = 0.2,
#     w_rating: float = 0.1,
#     db: Session = Depends(get_db)
# ):
#     ranked = ranked_stations(lat, lon, radius_km, w_distance, w_price, w_power, w_queue, w_rating, db)
#     return ranked[:top_n]

# # ---------- Ingest Stations ----------
# @app.post("/ingest-stations")
# def ingest_stations(lat: float, lon: float, db: Session = Depends(get_db)):
#     data = fetch_stations(lat, lon)
#     stations_added = []
#     for item in data:
#         try:
#             station = models.Station(
#                 name=item["AddressInfo"]["Title"],
#                 latitude=item["AddressInfo"]["Latitude"],
#                 longitude=item["AddressInfo"]["Longitude"],
#                 price_per_kwh=20.0,
#                 power_kw=50.0,
#                 rating=4.0,
#                 num_chargers=3,
#                 avg_session_mins=30
#             )
#             db.add(station)
#             stations_added.append(station)
#         except Exception as e:
#             print("⚠️ Skip station:", e)
#     db.commit()
#     return {"inserted": len(stations_added)}



























































































# # backend/app/main.py
# from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
# from sqlalchemy.orm import Session
# from typing import List
# from math import radians, sin, cos, asin, sqrt, factorial
# from database import Base, engine, SessionLocal
# from ingest import fetch_stations
# import time

# import threading
# import models
# import models, schemas
# models.Base.metadata.create_all(bind=engine)

# app = FastAPI(title="EV Project Backend (SQLite)")

# from fastapi.middleware.cors import CORSMiddleware

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # ---------- Database Dependency ----------
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# # ---------- Home ----------
# @app.get("/")
# def home():
#     return {"message": "EV Project Running 🚗⚡ (SQLite)"}

# # ---------- Helpers ----------
# def haversine_km(lat1, lon1, lat2, lon2):
#     R = 6371.0
#     dlat = radians(lat2 - lat1)
#     dlon = radians(lon2 - lon1)
#     a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
#     c = 2 * asin(sqrt(a))
#     return R * c

# # ---------- Stations ----------
# @app.post("/stations", response_model=schemas.StationOut)
# def add_station(payload: schemas.StationCreate, db: Session = Depends(get_db)):
#     s = models.Station(**payload.model_dump())
#     db.add(s)
#     db.commit()
#     db.refresh(s)
#     st = models.StationStatus(station_id=s.id, available_ports=s.num_chargers, queue_length=0)
#     db.add(st)
#     db.commit()
#     return s

# @app.get("/stations", response_model=List[schemas.StationOut])
# def list_stations(db: Session = Depends(get_db)):
#     return db.query(models.Station).all()

# from pydantic import BaseModel

# class StatusUpdate(BaseModel):
#     station_id: int
#     queue_length: int

# @app.post("/status")
# def update_status(payload: StatusUpdate, db: Session = Depends(get_db)):
#     station_id = payload.station_id
#     queue_length = payload.queue_length
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#     if st:
#         st.queue_length = queue_length
#     else:
#         st = models.StationStatus(station_id=station_id, queue_length=queue_length, available_ports=0)
#         db.add(st)
#     db.commit()
#     db.refresh(st)
#     return {"message": "Queue updated", "station_id": station_id, "queue_length": queue_length}


# @app.get("/stations/nearby")
# def nearby_stations(lat: float, lon: float, radius_km: float = 5.0, db: Session = Depends(get_db)):
#     out = []
#     stations = db.query(models.Station).all()
#     for s in stations:
#         d = haversine_km(lat, lon, s.latitude, s.longitude)
#         if d <= radius_km:
#             st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#             out.append({
#                 "id": s.id,
#                 "name": s.name,
#                 "provider": s.provider,
#                 "latitude": s.latitude,
#                 "longitude": s.longitude,
#                 "distance_km": round(d, 3),
#                 "price_per_kwh": s.price_per_kwh,
#                 "power_kw": s.power_kw,
#                 "rating": s.rating,
#                 "queue_length": st.queue_length if st else 0,   # ✅ Include queue
#             })
#     return sorted(out, key=lambda x: x["distance_km"])

# #  ---------- Queue Simulation ----------
# def release_port_after_time(station_id: int, mins: int):
#     """
#     Decrement queue and free a port after `mins`.
#     Runs in a separate thread with its own DB session.
#     """
#     def task():
#         print(f"[DEBUG] Timer started for {mins} mins at station {station_id}")
#         time.sleep(mins * 60)
#         db = SessionLocal()
#         try:
#             st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#             if st:
#                 st.queue_length = max(0, st.queue_length - 1)
#                 st.available_ports += 1
#                 db.commit()
#             print(f"[DEBUG] Queue updated for station {station_id} after {mins} mins.")
#         finally:
#             db.close()

#     threading.Thread(target=task, daemon=True).start()

# # ---------- Bookings ----------
# @app.post("/bookings", response_model=schemas.BookingOut)
# def create_booking(b: schemas.BookingCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
#     s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
#     if not s:
#         raise HTTPException(404, "Station not found")

#     booking = models.Booking(**b.model_dump())
#     db.add(booking)
#     db.commit()
#     db.refresh(booking)

#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#     if st:
#         st.queue_length += 1
#         if st.available_ports > 0:
#             st.available_ports -= 1
#         db.commit()
#         background_tasks.add_task(release_port_after_time, s.id, s.avg_session_mins, db)

#     return booking

# @app.get("/bookings", response_model=List[schemas.BookingOut])
# def list_bookings(db: Session = Depends(get_db)):
#     return db.query(models.Booking).all()

# @app.get("/station-status/{station_id}")
# def station_status(station_id: int, db: Session = Depends(get_db)):
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#     if not st:
#         raise HTTPException(404, "Station not found")
#     s = db.query(models.Station).filter(models.Station.id == station_id).first()
#     return {
#         "station_id": station_id,
#         "queue_length": st.queue_length,
#         "available_ports": st.available_ports,
#         "avg_session_mins": s.avg_session_mins if s else None
#     }

# # ---------- Wait Time (M/M/c) ----------
# def erlang_c(lmbda, mu, c):
#     rho = lmbda / (c * mu)
#     if rho >= 1: return 1.0
#     summ = sum((lmbda/mu)**n / factorial(n) for n in range(c))
#     last = ((lmbda/mu)**c / (factorial(c) * (1 - rho)))
#     P0 = 1.0 / (summ + last)
#     Pc = last * P0
#     return Pc

# def mmc_wait_time_minutes(lmbda_per_hr, avg_session_mins, c):
#     if c <= 0 or avg_session_mins <= 0: return None
#     mu = 60.0 / avg_session_mins
#     if lmbda_per_hr <= 0: return 0.0
#     rho = lmbda_per_hr / (c * mu)
#     if rho >= 1: return float("inf")
#     Pc = erlang_c(lmbda_per_hr, mu, c)
#     Wq_hours = (Pc * (1.0 / mu)) / (c * (1 - rho))
#     return Wq_hours * 60.0

# @app.get("/wait-time/{station_id}")
# def wait_time(station_id: int, arrival_rate_per_hour: float = Query(4.0, ge=0.0), db: Session = Depends(get_db)):
#     s = db.query(models.Station).filter(models.Station.id == station_id).first()
#     if not s: raise HTTPException(404, "Station not found")
#     wq_mins = mmc_wait_time_minutes(arrival_rate_per_hour, s.avg_session_mins, s.num_chargers)
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#     return {
#         "station_id": station_id,
#         "num_chargers": s.num_chargers,
#         "avg_session_mins": s.avg_session_mins,
#         "arrival_rate_per_hour": arrival_rate_per_hour,
#         "queue_length_now": st.queue_length if st else 0,
#         "expected_wait_minutes": None if wq_mins is None else (9999 if wq_mins == float('inf') else round(wq_mins, 1))
#     }

# # ---------- Seed Demo ----------
# @app.post("/seed-demo")
# def seed_demo(db: Session = Depends(get_db)):
#     db.query(models.Station).delete(); db.commit()
#     stations = [
#         models.Station(name="Baner Charging Hub", provider="Tata Power", latitude=18.5590, longitude=73.7890, price_per_kwh=12, power_kw=50, rating=4.5, num_chargers=5, avg_session_mins=40),
#         models.Station(name="Hadapsar EV Station", provider="Jio BP", latitude=18.4967, longitude=73.9410, price_per_kwh=10, power_kw=60, rating=4.0, num_chargers=4, avg_session_mins=35),
#         models.Station(name="Shivajinagar QuickCharge", provider="ChargeZone", latitude=18.5308, longitude=73.8478, price_per_kwh=11, power_kw=45, rating=4.2, num_chargers=3, avg_session_mins=30),
#     ]
#     db.add_all(stations); db.commit()
#     return {"message": f"Seeded {len(stations)} stations"}







# @app.get("/my-bookings/{user_id}")
# def my_bookings(user_id: str, db: Session = Depends(get_db)):
#     bookings = db.query(models.Booking).filter(models.Booking.user_id == user_id).all()
#     result = []
#     for b in bookings:
#         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == b.station_id).first()
#         s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
#         result.append({
#             "booking_id": b.id,
#             "username": b.user_id,
#             "station_name": s.name if s else "Unknown",
#             "connector_type": b.connector_type,
#             "start_time": b.start_time,
#             "end_time": b.end_time,
#             "queue_remaining": st.queue_length if st else 0,
#             "status": b.status
#         })
#     return result




# from fastapi import Query

# # ---------- Ranked Stations ----------
# @app.get("/ranked-stations")
# def ranked_stations(
#     lat: float,
#     lon: float,
#     radius_km: float = 10.0,
#     w_distance: float = 0.3,
#     w_price: float = 0.2,
#     w_power: float = 0.2,
#     w_queue: float = 0.2,
#     w_rating: float = 0.1,
#     db: Session = Depends(get_db)
# ):
#     stations = db.query(models.Station).all()
#     ranked = []
#     for s in stations:
#         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#         queue_len = st.queue_length if st else 0
#         dist = haversine_km(lat, lon, s.latitude, s.longitude)
#         if dist > radius_km: 
#             continue

#         # Simple scoring: lower distance/price/queue = better, higher power/rating = better
#         score = (
#             w_distance * (1 / (1 + dist)) +
#             w_price * (1 / (1 + s.price_per_kwh)) +
#             w_power * s.power_kw +
#             w_queue * (1 / (1 + queue_len)) +
#             w_rating * s.rating
#         )
#         ranked.append({
#             "entity": s,
#             "distance_km": dist,
#             "queue_length": queue_len,
#             "score": score
#         })
#     ranked.sort(key=lambda x: x["score"], reverse=True)
#     return ranked

# # ---------- Top N Recommendations ----------
# @app.get("/recommendations")
# def recommendations(
#     lat: float,
#     lon: float,
#     radius_km: float = 10.0,
#     top_n: int = 3,
#     w_distance: float = 0.3,
#     w_price: float = 0.2,
#     w_power: float = 0.2,
#     w_queue: float = 0.2,
#     w_rating: float = 0.1,
#     db: Session = Depends(get_db)
# ):
#     ranked = ranked_stations(lat, lon, radius_km, w_distance, w_price, w_power, w_queue, w_rating, db)
#     return ranked[:top_n]


# # ---------- Ingest Stations ----------
# @app.post("/ingest-stations")
# def ingest_stations(lat: float, lon: float, db: Session = Depends(get_db)):
#     data = fetch_stations(lat, lon)
#     stations_added = []
#     for item in data:
#         try:
#             station = models.Station(
#                 name=item["AddressInfo"]["Title"],
#                 latitude=item["AddressInfo"]["Latitude"],
#                 longitude=item["AddressInfo"]["Longitude"],
#                 price_per_kwh=20.0,
#                 power_kw=50.0,
#                 rating=4.0,
#                 num_chargers=3,
#                 avg_session_mins=30
#             )
#             db.add(station)
#             stations_added.append(station)
#         except Exception as e:
#             print("⚠️ Skip station:", e)
#     db.commit()
#     return {"inserted": len(stations_added)}













# //new version

# backend/app/main.py
from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from math import radians, sin, cos, asin, sqrt, factorial
from datetime import datetime, timedelta
import threading
import time
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

from database import Base, engine, SessionLocal
from ingest import fetch_stations
import models, schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="EV Project Backend (SQLite)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- DB Dependency ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- Home ----------
@app.get("/")
def home():
    return {"message": "EV Project Running 🚗⚡ (SQLite)"}

# ---------- Helpers ----------
def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c

# ---------- Cleanup duplicates ----------
@app.post("/cleanup-duplicates")
def cleanup_duplicates(db: Session = Depends(get_db)):
    """Remove duplicate stations based on name and coordinates"""
    stations = db.query(models.Station).all()
    seen = set()
    duplicates_removed = 0
    
    for station in stations:
        key = (station.name, station.latitude, station.longitude)
        if key in seen:
            # This is a duplicate, remove it
            db.query(models.StationStatus).filter(models.StationStatus.station_id == station.id).delete()
            db.query(models.Booking).filter(models.Booking.station_id == station.id).delete()
            db.delete(station)
            duplicates_removed += 1
        else:
            seen.add(key)
    
    db.commit()
    return {"message": f"Removed {duplicates_removed} duplicate stations"}

# ---------- Stations ----------
@app.post("/stations", response_model=schemas.StationOut)
def add_station(payload: schemas.StationCreate, db: Session = Depends(get_db)):
    s = models.Station(**payload.model_dump())
    db.add(s)
    db.commit()
    db.refresh(s)
    st = models.StationStatus(station_id=s.id, available_ports=s.num_chargers, queue_length=0)
    db.add(st)
    db.commit()
    return s

@app.get("/stations", response_model=List[schemas.StationOut])
def list_stations(db: Session = Depends(get_db)):
    return db.query(models.Station).all()

from pydantic import BaseModel
class StatusUpdate(BaseModel):
    station_id: int
    queue_length: int

@app.post("/status")
def update_status(payload: StatusUpdate, db: Session = Depends(get_db)):
    st = db.query(models.StationStatus).filter(
        models.StationStatus.station_id == payload.station_id
    ).first()
    if st:
        st.queue_length = payload.queue_length
    else:
        st = models.StationStatus(
            station_id=payload.station_id,
            queue_length=payload.queue_length,
            available_ports=0
        )
        db.add(st)
    db.commit()
    db.refresh(st)
    return {"message": "Queue updated", "station_id": payload.station_id, "queue_length": payload.queue_length}

# @app.get("/stations/nearby")
# def nearby_stations(lat: float, lon: float, radius_km: float = 5.0, db: Session = Depends(get_db)):
#     out = []
#     stations = db.query(models.Station).all()
#     for s in stations:
#         d = haversine_km(lat, lon, s.latitude, s.longitude)
#         if d <= radius_km:
#             st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#             out.append({
#                 "id": s.id,
#                 "name": s.name,
#                 "provider": s.provider,
#                 "latitude": s.latitude,
#                 "longitude": s.longitude,
#                 "distance_km": round(d, 3),
#                 "price_per_kwh": s.price_per_kwh,
#                 "power_kw": s.power_kw,
#                 "rating": s.rating,
#                 "queue_length": st.queue_length if st else 0,
#                 "avg_session_mins": s.avg_session_mins,
#             })
#     return sorted(out, key=lambda x: x["distance_km"])



# improve version if no station found auto ingest station in db
@app.get("/stations/nearby")
def nearby_stations(lat: float, lon: float, radius_km: float = 5.0, db: Session = Depends(get_db)):
    out = []
    stations = db.query(models.Station).all()
    
    # Step 1: Find stations from local DB
    for s in stations:
        d = haversine_km(lat, lon, s.latitude, s.longitude)
        if d <= radius_km:
            st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
            out.append({
                "id": s.id,
                "name": s.name,
                "provider": s.provider,
                "latitude": s.latitude,
                "longitude": s.longitude,
                "distance_km": round(d, 3),
                "price_per_kwh": s.price_per_kwh,
                "power_kw": s.power_kw,
                "rating": s.rating,
                "queue_length": st.queue_length if st else 0,
                "avg_session_mins": s.avg_session_mins,
            })

    # Step 2: If no stations in DB, auto-ingest from external API
    if not out:
        data = fetch_stations(lat, lon)
        stations_added = []
        for item in data:
            try:
                # Check if station already exists by name and coordinates
                existing_station = db.query(models.Station).filter(
                    models.Station.name == item["AddressInfo"]["Title"],
                    models.Station.latitude == item["AddressInfo"]["Latitude"],
                    models.Station.longitude == item["AddressInfo"]["Longitude"]
                ).first()
                
                if existing_station:
                    # Station already exists, use existing one
                    station = existing_station
                else:
                    # Create new station
                    station = models.Station(
                        name=item["AddressInfo"]["Title"],
                        latitude=item["AddressInfo"]["Latitude"],
                        longitude=item["AddressInfo"]["Longitude"],
                        price_per_kwh=20.0,
                        power_kw=50.0,
                        rating=4.0,
                        num_chargers=3,
                        avg_session_mins=30
                    )
                    db.add(station)
                    db.commit()
                    db.refresh(station)

                # Check if station status already exists
                st_status = db.query(models.StationStatus).filter(
                    models.StationStatus.station_id == station.id
                ).first()
                
                if not st_status:
                    st_status = models.StationStatus(
                        station_id=station.id,
                        available_ports=station.num_chargers,
                        queue_length=0
                    )
                    db.add(st_status)
                    db.commit()

                d = haversine_km(lat, lon, station.latitude, station.longitude)
                stations_added.append({
                    "id": station.id,
                    "name": station.name,
                    "provider": station.provider,
                    "latitude": station.latitude,
                    "longitude": station.longitude,
                    "distance_km": round(d, 3),
                    "price_per_kwh": station.price_per_kwh,
                    "power_kw": station.power_kw,
                    "rating": station.rating,
                    "queue_length": st_status.queue_length,
                    "avg_session_mins": station.avg_session_mins,
                })
            except Exception as e:
                print(f"[ERROR] Failed to ingest station: {e}")

        out = stations_added

    # Step 3: Return the result sorted by distance
    return sorted(out, key=lambda x: x["distance_km"])


# ---------- Queue Simulation ----------
def release_port_after_time(station_id: int, mins: int):
    """
    Decrement queue and free a port after `mins`.
    Runs in a separate thread with its own DB session.
    """
    def task():
        print(f"[DEBUG] Timer started for {mins} mins at station {station_id}")
        time.sleep(max(0, mins) * 60)
        db = SessionLocal()
        try:
            st = db.query(models.StationStatus).filter(
                models.StationStatus.station_id == station_id
            ).first()
            if st:
                st.queue_length = max(0, st.queue_length - 1)
                st.available_ports += 1
                db.commit()
            print(f"[DEBUG] Queue updated for station {station_id} after {mins} mins.")
        finally:
            db.close()

    threading.Thread(target=task, daemon=True).start()

# ---------- Bookings ----------
@app.post("/bookings", response_model=schemas.BookingOut)
def create_booking(b: schemas.BookingCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
    if not s:
        raise HTTPException(404, "Station not found")

    # Persist booking
    booking = models.Booking(**b.model_dump())
    db.add(booking)
    db.commit()
    db.refresh(booking)

    # Queue + port accounting
    st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
    if st:
        st.queue_length += 1
        if st.available_ports > 0:
            st.available_ports -= 1
        db.commit()
    else:
        # Create station status if it doesn't exist
        st = models.StationStatus(
            station_id=s.id,
            queue_length=1,
            available_ports=max(0, s.num_chargers - 1)
        )
        db.add(st)
        db.commit()

    # Determine minutes to hold the port = (end - start) fallback to avg_session_mins
    mins = s.avg_session_mins
    try:
        start_dt = booking.start_time if isinstance(booking.start_time, datetime) else datetime.fromisoformat(str(booking.start_time))
        end_dt = booking.end_time if isinstance(booking.end_time, datetime) else datetime.fromisoformat(str(booking.end_time))
        diff = (end_dt - start_dt).total_seconds() / 60.0
        if diff and diff > 0:
            mins = int(round(diff))
    except Exception as e:
        print("[WARN] Could not parse booking duration; using station avg_session_mins:", e)

    # Start background auto-release
    background_tasks.add_task(release_port_after_time, s.id, mins)

    return booking

@app.get("/bookings", response_model=List[schemas.BookingOut])
def list_bookings(db: Session = Depends(get_db)):
    return db.query(models.Booking).all()

@app.get("/station-status/{station_id}")
def station_status(station_id: int, db: Session = Depends(get_db)):
    st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
    if not st:
        raise HTTPException(404, "Station not found")
    s = db.query(models.Station).filter(models.Station.id == station_id).first()
    return {
        "station_id": station_id,
        "queue_length": st.queue_length,
        "available_ports": st.available_ports,
        "avg_session_mins": s.avg_session_mins if s else None
    }

# ---------- Wait Time (M/M/c) ----------
def erlang_c(lmbda, mu, c):
    rho = lmbda / (c * mu)
    if rho >= 1: return 1.0
    summ = sum((lmbda/mu)**n / factorial(n) for n in range(c))
    last = ((lmbda/mu)**c / (factorial(c) * (1 - rho)))
    P0 = 1.0 / (summ + last)
    Pc = last * P0
    return Pc




# new change m/m/c
from datetime import datetime
from dateutil.parser import parse as parse_dt  # pip install python-dateutil

def mmc_wait_time_with_queue(station_id: int, db: Session) -> float:
    st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
    s = db.query(models.Station).filter(models.Station.id == station_id).first()
    if not st or not s:
        return 0.0

    now = datetime.utcnow().replace(tzinfo=timezone.utc)
    num_chargers = s.num_chargers

    ongoing_bookings = []
    for b in db.query(models.Booking).filter(models.Booking.station_id == station_id).all():
        try:
            end_dt = isoparse(str(b.end_time))
            if end_dt.tzinfo is None:
                end_dt = end_dt.replace(tzinfo=timezone.utc)
            if end_dt > now:
                ongoing_bookings.append(end_dt)
        except Exception:
            continue

    ongoing_bookings.sort()

    if len(ongoing_bookings) <= num_chargers:
        return 0.0

    waiting_position = len(ongoing_bookings) - num_chargers
    next_free_time = ongoing_bookings[waiting_position - 1]  # zero-indexed

    expected_wait = (next_free_time - now).total_seconds() / 60.0
    return max(0.0, round(expected_wait, 1))



# ---------- Seed Demo ----------
@app.post("/seed-demo")
def seed_demo(db: Session = Depends(get_db)):
    db.query(models.Station).delete(); db.commit()
    stations = [
        models.Station(name="Baner Charging Hub", provider="Tata Power", latitude=18.5590, longitude=73.7890, price_per_kwh=12, power_kw=50, rating=4.5, num_chargers=5, avg_session_mins=40),
        models.Station(name="Hadapsar EV Station", provider="Jio BP", latitude=18.4967, longitude=73.9410, price_per_kwh=10, power_kw=60, rating=4.0, num_chargers=4, avg_session_mins=35),
        models.Station(name="Shivajinagar QuickCharge", provider="ChargeZone", latitude=18.5308, longitude=73.8478, price_per_kwh=11, power_kw=45, rating=4.2, num_chargers=3, avg_session_mins=30),
    ]
    db.add_all(stations); db.commit()
    return {"message": f"Seeded {len(stations)} stations"}

# ---------- My Bookings (flat list - backward compatible) ----------
@app.get("/my-bookings/{user_id}")
def my_bookings(user_id: str, db: Session = Depends(get_db)):
    bookings = db.query(models.Booking).filter(models.Booking.user_id == user_id).all()
    result = []
    for b in bookings:
        st = db.query(models.StationStatus).filter(models.StationStatus.station_id == b.station_id).first()
        s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
        result.append({
            "booking_id": b.id,
            "username": b.user_id,
            "station_name": s.name if s else "Unknown",
            "connector_type": b.connector_type,
            "start_time": b.start_time,
            "end_time": b.end_time,
            "queue_remaining": st.queue_length if st else 0,
            "status": b.status
        })
    return result

# ---------- My Bookings (split into upcoming/past) ----------
@app.get("/my-bookings/{user_id}/split")
def my_bookings_split(user_id: str, db: Session = Depends(get_db)):
    bookings = db.query(models.Booking).filter(models.Booking.user_id == user_id).all()

    def to_obj(b: models.Booking):
        s = db.query(models.Station).filter(models.Station.id == b.station_id).first()
        st = db.query(models.StationStatus).filter(models.StationStatus.station_id == b.station_id).first()
        return {
            "booking_id": b.id,
            "username": b.user_id,
            "station_name": s.name if s else "Unknown",
            "connector_type": b.connector_type,
            "start_time": b.start_time,
            "end_time": b.end_time,
            "queue_remaining": st.queue_length if st else 0,
            "status": b.status
        }

    now = datetime.utcnow()
    upcoming = [to_obj(b) for b in bookings if b.end_time and b.end_time > now]
    past     = [to_obj(b) for b in bookings if b.end_time and b.end_time <= now]

    # Upcoming: latest first; Past: oldest first
    upcoming.sort(key=lambda x: x["start_time"], reverse=True)
    past.sort(key=lambda x: x["start_time"])

    return {"upcoming": upcoming, "past": past}

# ---------- Ranked Stations ----------
# @app.get("/ranked-stations")
# def ranked_stations(
#     lat: float,
#     lon: float,
#     radius_km: float = 10.0,
#     w_distance: float = 0.3,
#     w_price: float = 0.2,
#     w_power: float = 0.2,
#     w_queue: float = 0.2,
#     w_wait: float = 0.1,  # Add this missing parameter
#     w_rating: float = 0.1,
#     db: Session = Depends(get_db)
# ):
#     stations = db.query(models.Station).all()
#     ranked = []
#     for s in stations:
#         st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
#         queue_len = st.queue_length if st else 0
#         dist = haversine_km(lat, lon, s.latitude, s.longitude)
#         if dist > radius_km:
#             continue

#         score = (
#             w_distance * (1 / (1 + dist)) +
#             w_price * (1 / (1 + s.price_per_kwh)) +
#             w_power * s.power_kw +
#             w_queue * (1 / (1 + queue_len)) +
#             w_rating * s.rating
#         )
#         ranked.append({
#             "entity": s,
#             "distance_km": dist,
#             "queue_length": queue_len,
#             "score": score
#         })
#     ranked.sort(key=lambda x: x["score"], reverse=True)
#     return ranked


@app.get("/ranked-stations")
def ranked_stations(
    lat: float,
    lon: float,
    radius_km: float = 10.0,
    w_distance: float = 0.3,
    w_price: float = 0.2,
    w_power: float = 0.2,
    w_queue: float = 0.2,
    w_wait: float = 0.1,
    w_rating: float = 0.1,
    db: Session = Depends(get_db)
):
    stations = db.query(models.Station).all()
    ranked = []
    for s in stations:
        st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
        queue_len = st.queue_length if st else 0
        dist = haversine_km(lat, lon, s.latitude, s.longitude)
        if dist - radius_km > 1e-6:
            continue

        expected_wait = mmc_wait_time_with_queue(s.id, db)

        score = (
            w_distance * (1 / (1 + dist)) +
            w_price * (1 / (1 + s.price_per_kwh)) +
            w_power * s.power_kw +
            w_queue * (1 / (1 + queue_len)) +
            w_wait * (1 / (1 + expected_wait)) +
            w_rating * s.rating
        )
        ranked.append({
            "entity": s,
            "distance_km": dist,
            "queue_length": queue_len,
            "expected_wait_mins": expected_wait,
            "score": score
        })
    ranked.sort(key=lambda x: x["score"], reverse=True)

    return [{
        "id": item["entity"].id,
        "name": item["entity"].name,
        "provider": item["entity"].provider,
        "latitude": item["entity"].latitude,
        "longitude": item["entity"].longitude,
        "price_per_kwh": item["entity"].price_per_kwh,
        "power_kw": item["entity"].power_kw,
        "rating": item["entity"].rating,
        "queue_length": item["queue_length"],
        "distance_km": round(item["distance_km"], 3),
        "expected_wait_mins": round(item["expected_wait_mins"], 1),
        "score": round(item["score"], 6)
    } for item in ranked]


# this is new one for testing


# ---------- MCDM Helpers (Normalization + Weighted Sum) ----------
from dataclasses import dataclass

@dataclass
class StationRow:
    id: int
    name: str
    provider: str
    latitude: float
    longitude: float
    price_per_kwh: float
    power_kw: float
    rating: float
    queue_length: int
    distance_km: float
    num_chargers: int
    avg_session_mins: int
    expected_wait_mins: float  # computed via M/M/c

def _collect_candidates(db: Session, lat: float, lon: float, radius_km: float) -> list[StationRow]:
    out = []
    stations = db.query(models.Station).all()
    for s in stations:
        d = haversine_km(lat, lon, s.latitude, s.longitude)
        if d > radius_km:
            continue

        st = db.query(models.StationStatus).filter(models.StationStatus.station_id == s.id).first()
        queue_len = st.queue_length if st else 0

        # ✅ Use new dynamic wait
        try:
            wq = mmc_wait_time_with_queue(s.id, db)
        except Exception as e:
            print(f"[ERROR] Failed to calculate wait for station {s.id}: {e}")
            wq = 0.0

        out.append(StationRow(
            id=s.id, name=s.name, provider=s.provider, latitude=s.latitude, longitude=s.longitude,
            price_per_kwh=float(s.price_per_kwh or 0), power_kw=float(s.power_kw or 0),
            rating=float(s.rating or 0), queue_length=int(queue_len),
            distance_km=float(d), num_chargers=int(s.num_chargers or 0),
            avg_session_mins=int(s.avg_session_mins or 30), expected_wait_mins=float(wq)
        ))
    return out

def _min_max(values: list[float]) -> tuple[float, float]:
    if not values:
        return 0.0, 1.0
    mn, mx = min(values), max(values)
    if mn == mx:
        # avoid divide-by-zero; treat them as all "mid" after normalization
        return mn, mn + 1.0
    return mn, mx

def _normalize_benefit(values: list[float]) -> list[float]:
    mn, mx = _min_max(values)
    return [(v - mn) / (mx - mn) for v in values]

def _normalize_cost(values: list[float]) -> list[float]:
    # lower is better -> convert to benefit by 1 - minmax
    mn, mx = _min_max(values)
    return [1.0 - ((v - mn) / (mx - mn)) for v in values]

def _weighted_sum(rows: list[StationRow], weights: dict[str, float]) -> list[dict]:
    # Build columns
    dist = [r.distance_km for r in rows]            # cost
    price = [r.price_per_kwh for r in rows]         # cost
    queue = [r.queue_length for r in rows]          # cost
    waitm = [r.expected_wait_mins for r in rows]    # cost
    power = [r.power_kw for r in rows]              # benefit
    rating = [r.rating for r in rows]               # benefit

    # Normalize
    ndist  = _normalize_cost(dist)
    nprice = _normalize_cost(price)
    nqueue = _normalize_cost(queue)
    nwait  = _normalize_cost(waitm)
    npower = _normalize_benefit(power)
    nrating= _normalize_benefit(rating)

    # Safe weights (default 0 if missing)
    w = lambda k: float(weights.get(k, 0.0))

    scored = []
    for i, r in enumerate(rows):
        score = (
            w("distance") * ndist[i] +
            w("price")    * nprice[i] +
            w("queue")    * nqueue[i] +
            w("wait")     * nwait[i] +
            w("power")    * npower[i] +
            w("rating")   * nrating[i]
        )
        scored.append({
            "entity": {
                "id": r.id, "name": r.name, "provider": r.provider,
                "latitude": r.latitude, "longitude": r.longitude,
                "price_per_kwh": r.price_per_kwh, "power_kw": r.power_kw,
                "rating": r.rating, "num_chargers": r.num_chargers,
                "avg_session_mins": r.avg_session_mins
            },
            "distance_km": round(r.distance_km, 3),
            "queue_length": r.queue_length,
            "expected_wait_mins": round(r.expected_wait_mins, 1),
            "score": round(score, 6)
        })
    # sort by weighted score desc
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored

# ---------- MCDM Recommendations (Weighted Sum) ----------
# ---------- MCDM Recommendations (Weighted Sum) ----------
@app.get("/recommendations/mcdm")
def recommendations_mcdm(
    lat: float,
    lon: float,
    radius_km: float = 10.0,
    top_n: int = 3,
    # user preference weights (sliders from frontend)
    w_distance: float = 0.3,
    w_price: float = 0.2,
    w_power: float = 0.2,
    w_queue: float = 0.15,
    w_wait: float = 0.1,
    w_rating: float = 0.05,
    db: Session = Depends(get_db)
):
    rows = _collect_candidates(db, lat, lon, radius_km)
    if not rows:
        return []

    # Normalize weights so total = 1
    weight_dict = {
        "distance": w_distance,
        "price":    w_price,
        "power":    w_power,
        "queue":    w_queue,
        "wait":     w_wait,
        "rating":   w_rating
    }
    total = sum(weight_dict.values())
    if total > 0:
        weight_dict = {k: v / total for k, v in weight_dict.items()}

    ranked = _weighted_sum(rows, weight_dict)
    return ranked[:max(1, top_n)]

# ---------- Queue-aware schedule suggestion ----------
# @app.get("/schedule-suggestion/{station_id}")
# def schedule_suggestion(station_id: int, db: Session = Depends(get_db)):
#     # Fetch station
#     s = db.query(models.Station).filter(models.Station.id == station_id).first()
#     if not s:
#         raise HTTPException(404, "Station not found")

#     # Fetch queue status
#     st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
#     queue_len = st.queue_length if st else 0

#     # Queue-aware expected wait
#     wq_mins = mmc_wait_time_with_queue(station_id, db)  # NEW

#     # Suggested start time
#     now = datetime.utcnow()
#     suggested_start = now if wq_mins <= 0 else (now + timedelta(minutes=float(wq_mins)))

#     return {
#         "station_id": station_id,
#         "queue_length_now": queue_len,
#         "num_chargers": s.num_chargers,
#         "avg_session_mins": s.avg_session_mins,
#         "expected_wait_minutes": round(wq_mins, 1),
#         "suggested_start_utc": suggested_start.isoformat() + "Z"
#     }







from datetime import datetime, timedelta, timezone

@app.get("/schedule-suggestion/{station_id}")
def schedule_suggestion(station_id: int, db: Session = Depends(get_db)):
    s = db.query(models.Station).filter(models.Station.id == station_id).first()
    if not s:
        raise HTTPException(404, "Station not found")

    st = db.query(models.StationStatus).filter(models.StationStatus.station_id == station_id).first()
    queue_len = st.queue_length if st else 0

    now = datetime.utcnow().replace(tzinfo=timezone.utc)
    wq_mins = mmc_wait_time_with_queue(station_id, db)

    suggested_start = now if wq_mins <= 0 else (now + timedelta(minutes=wq_mins))

    return {
        "station_id": station_id,
        "queue_length_now": queue_len,
        "num_chargers": s.num_chargers,
        "avg_session_mins": s.avg_session_mins,
        "expected_wait_minutes": round(wq_mins, 1),
        "suggested_start_utc": suggested_start.isoformat()
    }










# ---------- Top N Recommendations ----------
@app.get("/recommendations")
def recommendations(
    lat: float,
    lon: float,
    radius_km: float = 10.0,
    top_n: int = 3,
    w_distance: float = 0.3,
    w_price: float = 0.2,
    w_power: float = 0.2,
    w_queue: float = 0.2,
    w_rating: float = 0.1,
    db: Session = Depends(get_db)
):
    ranked = ranked_stations(lat, lon, radius_km, w_distance, w_price, w_power, w_queue, w_rating, db)
    return ranked[:top_n]

# ---------- Ingest Stations ----------
@app.post("/ingest-stations")
def ingest_stations(lat: float, lon: float, db: Session = Depends(get_db)):
    data = fetch_stations(lat, lon)
    stations_added = []
    for item in data:
        try:
            station = models.Station(
                name=item["AddressInfo"]["Title"],
                latitude=item["AddressInfo"]["Latitude"],
                longitude=item["AddressInfo"]["Longitude"],
                price_per_kwh=20.0,
                power_kw=50.0,
                rating=4.0,
                num_chargers=3,
                avg_session_mins=30
            )
            db.add(station)
            stations_added.append(station)
        except Exception as e:
            print("⚠️ Skip station:", e)
    db.commit()
    return {"inserted": len(stations_added)}

# ---------- Geocoding (City/State to Coordinates) ----------
@app.get("/geocode")
def geocode_location(location: str):
    """
    Convert a city/state name to latitude and longitude coordinates.
    Examples: 'New York, NY', 'Los Angeles', 'Mumbai, India'
    """
    try:
        # Initialize Nominatim geocoder
        geolocator = Nominatim(user_agent="ev-station-finder")
        
        # Geocode the location
        location_data = geolocator.geocode(location, timeout=10)
        
        if location_data:
            return {
                "success": True,
                "location": location,
                "latitude": location_data.latitude,
                "longitude": location_data.longitude,
                "display_name": location_data.address,
                "raw": location_data.raw
            }
        else:
            return {
                "success": False,
                "location": location,
                "error": "Location not found",
                "suggestion": "Try including country or state (e.g., 'Mumbai, India' or 'New York, NY')"
            }
    
    except GeocoderTimedOut:
        return {
            "success": False,
            "location": location,
            "error": "Geocoding service timed out",
            "suggestion": "Please try again"
        }
    
    except GeocoderServiceError as e:
        return {
            "success": False,
            "location": location,
            "error": f"Geocoding service error: {str(e)}",
            "suggestion": "Please try again later"
        }
    
    except Exception as e:
        return {
            "success": False,
            "location": location,
            "error": f"Unexpected error: {str(e)}",
            "suggestion": "Please check your input and try again"
        }
