// import { useEffect, useMemo, useState } from "react";
// import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
// import axios from "axios";

// const defaultLat = 18.5204; // Pune
// const defaultLon = 73.8567;

// // Convert backend station format to frontend-friendly
// function toStation(item) {
//   const e = item.entity ?? item;
//   return {
//     id: e.id,
//     name: e.name,
//     provider: e.provider,
//     latitude: e.latitude,
//     longitude: e.longitude,
//     price_per_kwh: e.price_per_kwh ?? item.criteria?.[1],
//     power_kw: e.power_kw ?? item.criteria?.[2],
//     rating: e.rating ?? item.criteria?.[4],
//     queue_length: item.queue_length ?? e.queue_length ?? item.criteria?.[3] ?? 0,
//     distance_km: item.distance_km ?? item.criteria?.[0],
//     score: item.score,
//     eta_mins: item.eta_mins ?? null,
//   };
// }

// export default function App() {
//   const [lat, setLat] = useState(defaultLat);
//   const [lon, setLon] = useState(defaultLon);
//   const [radius, setRadius] = useState(10);
//   const [weights, setWeights] = useState({
//     w_distance: 0.3,
//     w_price: 0.2,
//     w_power: 0.2,
//     w_queue: 0.2,
//     w_rating: 0.1,
//   });
//   const [stations, setStations] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [selected, setSelected] = useState(null);

//   const center = useMemo(() => [lat, lon], [lat, lon]);

//   const api = axios.create({
//     baseURL: "http://127.0.0.1:8000", // change if your backend runs on another port
//   });

//   // Fetch ranked stations from backend
//   async function fetchRanked() {
//     setLoading(true);
//     try {
//       const { data } = await api.get("/ranked-stations", {
//         params: { lat, lon, radius_km: radius, ...weights },
//       });
//       const list = Array.isArray(data) ? data.map(toStation) : [];
//       setStations(list);
//     } catch (err) {
//       console.error(err);
//       alert("Failed to fetch ranked stations. Check backend logs.");
//     } finally {
//       setLoading(false);
//     }
//   }

//   // Fetch top 3 recommendations
//   async function fetchRecommendations() {
//     setLoading(true);
//     try {
//       const { data } = await api.get("/recommendations", {
//         params: { lat, lon, radius_km: radius, ...weights, top_n: 3 },
//       });
//       const list = Array.isArray(data) ? data.map(toStation) : [];
//       setStations(list);
//     } catch (err) {
//       console.error(err);
//       alert("Failed to fetch recommendations.");
//     } finally {
//       setLoading(false);
//     }
//   }

//   // Update queue length in backend
//   async function updateQueue(stationId, queueLength) {
//     try {
//       await api.post("/status", {
//         station_id: stationId,
//         queue_length: Number(queueLength),
//       });
//       fetchRanked(); // refresh stations after update
//     } catch (err) {
//       console.error(err);
//       alert("Failed to update queue.");
//     }
//   }

//   // Book a station
//   async function handleBooking(stationId) {
//     try {
//       const { data } = await api.post("/bookings", {
//         station_id: stationId,
//         user_id: 1,
//       });
//       alert(`Booking confirmed! Queue length: ${data.queue_length}`);
//       fetchRanked();
//     } catch (err) {
//       console.error(err);
//       alert(err.response?.data?.detail || "Booking failed");
//     }
//   }

//   // Initial fetch & live update every 10s
//   useEffect(() => {
//     fetchRanked();
//     const interval = setInterval(fetchRanked, 10000);
//     return () => clearInterval(interval);
//   }, [lat, lon, radius, weights]);

//   return (
//     <div style={{ display: "grid", gridTemplateColumns: "380px 1fr", height: "100vh" }}>
//       {/* LEFT PANEL */}
//       <div style={{ padding: 16, borderRight: "1px solid #eee", overflow: "auto" }}>
//         <h2>⚡ EV Station Finder</h2>

//         <div style={{ display: "grid", gap: 8, marginBottom: 12 }}>
//           <label>
//             Latitude
//             <input value={lat} onChange={(e) => setLat(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>
//           <label>
//             Longitude
//             <input value={lon} onChange={(e) => setLon(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>
//           <label>
//             Radius (km)
//             <input
//               type="number"
//               min="1"
//               value={radius}
//               onChange={(e) => setRadius(Number(e.target.value))}
//               style={{ width: "100%" }}
//             />
//           </label>

//           <details>
//             <summary style={{ cursor: "pointer" }}>⚙️ Weights (optional)</summary>
//             {Object.entries(weights).map(([k, v]) => (
//               <label key={k} style={{ display: "block" }}>
//                 {k}
//                 <input
//                   type="number"
//                   step="0.05"
//                   min="0"
//                   value={v}
//                   onChange={(e) => setWeights({ ...weights, [k]: Number(e.target.value) })}
//                   style={{ width: "100%" }}
//                 />
//               </label>
//             ))}
//           </details>

//           <button
//             onClick={fetchRanked}
//             disabled={loading}
//             style={{ padding: "8px", borderRadius: "6px", background: "#007bff", color: "white" }}
//           >
//             {loading ? "Loading..." : "🔍 Find & Rank Stations"}
//           </button>

//           <button
//             onClick={fetchRecommendations}
//             disabled={loading}
//             style={{ marginTop: 6, background: "#28a745", color: "white", padding: "8px", borderRadius: "6px" }}
//           >
//             {loading ? "Loading..." : "🌟 Get Top 3 Recommendations"}
//           </button>
//         </div>

//         <hr style={{ margin: "12px 0" }} />

//         <h3>📍 Stations ({stations.length})</h3>
//         <div style={{ display: "grid", gap: 10 }}>
//           {stations.map((s) => (
//             <div
//               key={s.id}
//               onClick={() => setSelected(s)}
//               style={{
//                 padding: 10,
//                 border: "1px solid #ddd",
//                 borderRadius: 10,
//                 cursor: "pointer",
//                 background: selected?.id === s.id ? "#f0f8ff" : "white",
//                 boxShadow: "0 2px 4px rgba(0,0,0,0.05)",
//               }}
//             >
//               <div style={{ fontWeight: 600, fontSize: 15 }}>{s.name}</div>
//               <div style={{ fontSize: 12, color: "#666" }}>{s.provider}</div>
//               <div style={{ fontSize: 12, marginTop: 4 }}>
//                 {s.distance_km != null ? `${s.distance_km.toFixed(2)} km` : ""} ·
//                 {s.price_per_kwh != null ? ` ₹${s.price_per_kwh}/kWh` : ""} ·
//                 {s.power_kw != null ? `${s.power_kw} kW` : ""} · ⭐ {s.rating ?? "-"}
//                 {s.score != null ? ` · score ${s.score.toFixed(3)}` : ""}
//                 <br />
//                 ETA: {s.eta_mins != null ? `${s.eta_mins.toFixed(1)} mins` : "N/A"}
//               </div>
//               <div style={{ marginTop: 6 }}>
//                 Queue: {s.queue_length ?? 0} &nbsp;
//                 <input
//                   type="number"
//                   min="0"
//                   style={{ width: 70 }}
//                   onKeyDown={(e) => {
//                     if (e.key === "Enter") updateQueue(s.id, e.currentTarget.value);
//                   }}
//                   placeholder="set…"
//                   title="Type number and press Enter to update queue"
//                 />
//               </div>
//               <button
//                 onClick={() => handleBooking(s.id)}
//                 style={{ marginTop: 6, background: "#ff9900", color: "white", padding: "6px", borderRadius: "6px" }}
//               >
//                 Book Now
//               </button>
//             </div>
//           ))}
//         </div>
//       </div>

//       {/* MAP */}
//       <div>
//         <MapContainer center={center} zoom={12} style={{ height: "100%", width: "100%" }}>
//           <TileLayer attribution='&copy; OpenStreetMap' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
//           <Marker position={center}>
//             <Popup>
//               <b>Your Location</b>
//               <br />
//               ({lat}, {lon})
//             </Popup>
//           </Marker>
//           {stations.map((s) => (
//             <Marker key={s.id} position={[s.latitude, s.longitude]}>
//               <Popup>
//                 <div style={{ minWidth: 220 }}>
//                   <b>{s.name}</b>
//                   <br />
//                   {s.provider}
//                   <br />
//                   {s.distance_km != null ? `${s.distance_km.toFixed(2)} km away` : ""}
//                   <br />
//                   Price: {s.price_per_kwh ?? "-"} /kWh
//                   <br />
//                   Power: {s.power_kw ?? "-"} kW
//                   <br />
//                   ⭐ {s.rating ?? "-"}
//                   <br />
//                   Queue: {s.queue_length ?? 0}
//                   <br />
//                   ETA: {s.eta_mins != null ? `${s.eta_mins.toFixed(1)} mins` : "N/A"}
//                   <div style={{ marginTop: 6 }}>
//                     <input id={`q-${s.id}`} type="number" min="0" placeholder="new queue" style={{ width: 100 }} />
//                     <button
//                       onClick={() => {
//                         const v = document.getElementById(`q-${s.id}`).value || 0;
//                         updateQueue(s.id, v);
//                       }}
//                       style={{ marginLeft: 6 }}
//                     >
//                       Update
//                     </button>
//                   </div>
//                   <button
//                     onClick={() => handleBooking(s.id)}
//                     style={{ marginTop: 6, background: "#ff9900", color: "white", padding: "6px", borderRadius: "6px" }}
//                   >
//                     Book Now
//                   </button>
//                   {s.score != null && <div style={{ marginTop: 4 }}>Score: {s.score.toFixed(3)}</div>}
//                 </div>
//               </Popup>
//             </Marker>
//           ))}
//         </MapContainer>
//       </div>
//     </div>
//   );
// }










//version 2 =>


// import { useEffect, useMemo, useState } from "react";
// import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
// import { api } from "./api";

// const defaultLat = 18.5204; // Pune fallback
// const defaultLon = 73.8567;

// function toStation(item) {
//   const e = item.entity ?? item;
//   return {
//     id: e.id,
//     name: e.name,
//     provider: e.provider,
//     latitude: e.latitude,
//     longitude: e.longitude,
//     price_per_kwh: e.price_per_kwh ?? item.criteria?.[1],
//     power_kw: e.power_kw ?? item.criteria?.[2],
//     rating: e.rating ?? item.criteria?.[4],
//     queue_length: item.queue_length ?? e.queue_length ?? item.criteria?.[3] ?? 0,
//     distance_km: item.distance_km ?? item.criteria?.[0],
//     score: item.score,
//     eta_mins: item.eta_mins ?? null,
//   };
// }

// export default function App() {
//   const [lat, setLat] = useState(defaultLat);
//   const [lon, setLon] = useState(defaultLon);
//   const [radius, setRadius] = useState(10);
//   const [weights, setWeights] = useState({
//     w_distance: 0.3, w_price: 0.2, w_power: 0.2, w_queue: 0.2, w_rating: 0.1,
//   });
//   const [stations, setStations] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [selected, setSelected] = useState(null);

//   const center = useMemo(() => [lat, lon], [lat, lon]);

//   // Fetch stations from backend
//   async function fetchRanked() {
//     if (!lat || !lon) return; // coordinates not available yet
//     setLoading(true);
//     try {
//       const { data } = await api.get("/ranked-stations", {
//         params: { lat, lon, radius_km: radius, ...weights },
//       });
//       setStations(Array.isArray(data) ? data.map(toStation) : []);
//     } catch (err) {
//       console.error(err);
//       alert("Failed to fetch ranked stations. Check backend logs.");
//     } finally {
//       setLoading(false);
//     }
//   }

//   // ----------- GEOLOCATION -----------
//   const useMyLocation = () => {
//     if (navigator.geolocation) {
//       navigator.geolocation.getCurrentPosition(
//         (position) => {
//           setLat(position.coords.latitude);
//           setLon(position.coords.longitude);
//           fetchRanked(); // fetch stations immediately
//         },
//         (err) => alert("Failed to get location: " + err.message)
//       );
//     } else {
//       alert("Geolocation not supported by this browser");
//     }
//   };

//   useEffect(() => {
//     // Fetch ranked stations for default coordinates at start
//     fetchRanked();
//   }, []);

//   return (
//     <div style={{ display: "grid", gridTemplateColumns: "380px 1fr", height: "100vh" }}>

//       {/* LEFT PANEL */}
//       <div style={{ padding: 16, borderRight: "1px solid #eee", overflow: "auto" }}>
//         <h2>⚡ EV Station Finder</h2>

//         <div style={{ display: "grid", gap: 8, marginBottom: 12 }}>
//           <label>Latitude
//             <input value={lat} onChange={e => setLat(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>
//           <label>Longitude
//             <input value={lon} onChange={e => setLon(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>
//           <label>Radius (km)
//             <input value={radius} onChange={e => setRadius(Number(e.target.value))} type="number" min="1" style={{ width: "100%" }} />
//           </label>

//           <button onClick={useMyLocation} style={{ background: "#ffc107", padding: 8, borderRadius: 6 }}>
//             📍 Use My Location
//           </button>

//           <button
//             onClick={fetchRanked}
//             disabled={loading}
//             style={{ padding: 8, borderRadius: 6, background: "#007bff", color: "white" }}
//           >
//             {loading ? "Loading..." : "🔍 Find & Rank Stations"}
//           </button>
//         </div>

//         {/* STATION LIST */}
//         <h3>📍 Stations ({stations.length})</h3>
// <div style={{ display: "grid", gap: 10 }}>
//   {stations.map(s => (
//     <div
//       key={s.id}
//       onClick={() => setSelected(s)}
//       style={{
//         padding: 10,
//         border: "1px solid #ddd",
//         borderRadius: 10,
//         cursor: "pointer",
//         background: selected?.id === s.id ? "#f0f8ff" : "white",
//         boxShadow: "0 2px 4px rgba(0,0,0,0.05)"
//       }}
//     >
//       <div style={{ fontWeight: 600, fontSize: 15 }}>{s.name}</div>
//       <div style={{ fontSize: 12, color: "#666" }}>{s.provider}</div>
//       <div style={{ fontSize: 12, marginTop: 4 }}>
//         {s.distance_km != null ? `${s.distance_km.toFixed(2)} km` : ""} ·
//         {s.price_per_kwh != null ? ` ₹${s.price_per_kwh}/kWh` : ""} ·
//         {s.power_kw != null ? `${s.power_kw} kW` : ""} · ⭐ {s.rating ?? "-"}
//         {s.score != null ? ` · score ${s.score.toFixed(3)}` : ""}
//         <br />
//         ETA: {s.eta_mins != null ? `${s.eta_mins.toFixed(1)} mins` : "N/A"}
//       </div>
//       <div style={{ marginTop: 6 }}>
//         Queue: {s.queue_length ?? 0} {/* Read-only */}
//       </div>
//     </div>
//   ))}
// </div>

//       </div>

//       {/* MAP PANEL */}
//       <div>
//         <MapContainer center={center} zoom={12} style={{ height: "100%", width: "100%" }}>
//           <TileLayer attribution='&copy; OpenStreetMap' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
//           <Marker position={center}><Popup>Your Location</Popup></Marker>
//           {stations.map(s => (
//             <Marker key={s.id} position={[s.latitude, s.longitude]}>
//               <Popup>
//                 <b>{s.name}</b><br />{s.provider}<br />Distance: {s.distance_km?.toFixed(2)} km<br />
//                 Price: ₹{s.price_per_kwh}/kWh · Power: {s.power_kw} kW · ⭐ {s.rating}
//               </Popup>
//             </Marker>
//           ))}
//         </MapContainer>
//       </div>
//     </div>
//   );
// }




// // version 6 with Filters + MCDM Weights Integration
// // version 6 with Filters + MCDM Weights Integration
// import { useEffect, useMemo, useState } from "react";
// import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
// import { api } from "./api";
// import BookingModal from "./BookingModel";
// import Modal from "react-modal";
// import RoutingControl from "./RoutingControl";
// // import BookingsList from "./BookingList";

// function toStation(item) {
//   const e = item.entity ?? item;
//   const queue = item.queue_length ?? e.queue_length ?? item.criteria?.[3] ?? 0;
//   const avgMins = e.avg_session_mins ?? 30;

//   return {
//     id: e.id,
//     name: e.name,
//     provider: e.provider,
//     latitude: e.latitude,
//     longitude: e.longitude,
//     price_per_kwh: e.price_per_kwh ?? item.criteria?.[1],
//     power_kw: e.power_kw ?? item.criteria?.[2],
//     rating: e.rating ?? item.criteria?.[4],
//     queue_length: queue,
//     distance_km: item.distance_km ?? item.criteria?.[0],
//     score: item.score,
//     eta_mins: queue * avgMins,
//     avg_session_mins: avgMins
//   };
// }

// export default function App() {
//   const [lat, setLat] = useState(18.5204);
//   const [lon, setLon] = useState(73.8567);
//   const [radius, setRadius] = useState(5);
//   const [stations, setStations] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [selected, setSelected] = useState(null);
//   const center = useMemo(() => [lat, lon], [lat, lon]);

//   const [recommendations, setRecommendations] = useState([]);
//   const [routeFrom, setRouteFrom] = useState(null);
//   const [routeTo, setRouteTo] = useState(null);

//   const [showBookingModal, setShowBookingModal] = useState(false);
//   const [bookingStation, setBookingStation] = useState(null);

//   const [showBookingsModal, setShowBookingsModal] = useState(false);
//   const [myBookings, setMyBookings] = useState([]);

//   // Filters & MCDM weights
//   const [showFilters, setShowFilters] = useState(false);
//   const [weights, setWeights] = useState({
//     distance: 0.4,
//     price: 0.25,
//     queue: 0.2,
//     power: 0.1,
//     wait: 0.03,
//     rating: 0.02,
//   });

//   function getDirections(station) {
//     if (navigator.geolocation) {
//       navigator.geolocation.getCurrentPosition((pos) => {
//         setRouteFrom([pos.coords.latitude, pos.coords.longitude]);
//         setRouteTo([station.latitude, station.longitude]);
//       });
//     } else {
//       alert("Please enter your location manually.");
//     }
//   }

//   // Fetch Top 3 Recommendations (with MCDM weights)
//   async function fetchRecommendations() {
//     if (!lat || !lon) {
//       alert("Location not available yet!");
//       return;
//     }

//     try {
//       const query = new URLSearchParams({
//         lat,
//         lon,
//         radius_km: 10,
//         top_n: 3,
//         w_distance: weights.distance,
//         w_price: weights.price,
//         w_queue: weights.queue,
//         w_power: weights.power,
//         w_wait: weights.wait,
//         w_rating: weights.rating,
//       });

//       const res = await fetch(`http://localhost:8000/recommendations/mcdm?${query}`);
//       const data = await res.json();
//       setRecommendations(Array.isArray(data) ? data.map(toStation) : []);
//     } catch (err) {
//       console.error("Error fetching recommendations:", err);
//     }
//   }

//   async function fetchSchedule(stationId) {
//     try {
//       const res = await fetch(`http://localhost:8000/schedule-suggestion/${stationId}?arrival_rate_per_hour=4`);
//       const data = await res.json();
//       alert(`Expected wait: ${data.expected_wait_minutes} mins\nSuggested start: ${data.suggested_start_utc}`);
//     } catch (err) {
//       console.error("Error fetching schedule:", err);
//     }
//   }

//   async function fetchStations() {
//     setLoading(true);
//     try {
//       const { data } = await api.get("/stations/nearby", {
//         params: { lat, lon, radius_km: radius },
//       });
//       setStations(Array.isArray(data) ? data.map(toStation) : []);
//     } catch (err) {
//       console.error(err);
//       alert("Failed to fetch stations.");
//     } finally {
//       setLoading(false);
//     }
//   }

//   function openBookingModal(station) {
//     setBookingStation(station);
//     setShowBookingModal(true);
//   }

//   async function handleBooking(payload) {
//     try {
//       await api.post("/bookings", payload);
//       alert(`Booking successful!\nReport at: ${new Date(payload.start_time).toLocaleString()}`);
//       fetchStations();
//       setShowBookingModal(false);
//     } catch (err) {
//       console.error("Booking failed:", err.response || err);
//       alert("Failed to book station. Check console.");
//     }
//   }

//   async function fetchMyBookings(userId) {
//     try {
//       const { data } = await api.get(`/my-bookings/${userId}`);
//       setMyBookings(data);
//       setShowBookingsModal(true);
//     } catch (err) {
//       console.error(err);
//       alert("Failed to fetch bookings.");
//     }
//   }

//   function useMyLocation() {
//     if (navigator.geolocation) {
//       navigator.geolocation.getCurrentPosition((pos) => {
//         setLat(pos.coords.latitude);
//         setLon(pos.coords.longitude);
//       });
//     }
//   }

//   useEffect(() => {
//     if ("geolocation" in navigator) {
//       navigator.geolocation.getCurrentPosition(
//         (pos) => {
//           setLat(pos.coords.latitude);
//           setLon(pos.coords.longitude);
//         },
//         (err) => {
//           console.error("Error getting location:", err);
//         }
//       );
//     }
//   }, []);

//   useEffect(() => {
//     fetchStations();
//   }, [lat, lon, radius]);

//   const now = new Date();
//   const upcomingBookings = myBookings
//     .filter((b) => new Date(b.end_time) > now)
//     .sort((a, b) => new Date(a.start_time) - new Date(b.start_time));

//   const pastBookings = myBookings
//     .filter((b) => new Date(b.end_time) <= now)
//     .sort((a, b) => new Date(a.start_time) - new Date(b.start_time));

//   return (
//     <div style={{ display: "grid", gridTemplateColumns: "380px 1fr", height: "100vh" }}>
//       {/* LEFT PANEL */}
//       <div style={{ padding: 16, borderRight: "1px solid #eee", overflow: "auto" }}>
//         <h2>⚡ EV Station Finder</h2>

//         <button
//           onClick={() => fetchMyBookings("DemoUser")} // Replace with dynamic user
//           style={{
//             background: "#20c997",
//             color: "white",
//             padding: "10px 14px",
//             borderRadius: "8px",
//             border: "none",
//             cursor: "pointer",
//             fontWeight: 600,
//             marginBottom: "12px",
//           }}
//         >
//           📄 My Bookings
//         </button>

//         <div style={{ display: "grid", gap: 8, marginBottom: 12 }}>
//           <label>
//             Latitude
//             <input value={lat} onChange={(e) => setLat(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>
//           <label>
//             Longitude
//             <input value={lon} onChange={(e) => setLon(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>
//           <label>
//             Radius (km)
//             <input type="number" min="1" value={radius} onChange={(e) => setRadius(Number(e.target.value))} style={{ width: "100%" }} />
//           </label>

//           <button onClick={useMyLocation} style={{ background: "#17a2b8", color: "white", padding: 8, borderRadius: 6 }}>
//             📍 Use My Location
//           </button>

//           <button onClick={fetchStations} disabled={loading} style={{ background: "#007bff", color: "white", padding: 8, borderRadius: 6 }}>
//             {loading ? "Loading..." : "🔍 Find Stations"}
//           </button>

//           <button
//             onClick={fetchRecommendations}
//             style={{ background: "#6f42c1", color: "white", padding: "8px 12px", borderRadius: 6, cursor: "pointer" }}
//           >
//             ⭐ Top 3 Recommendations
//           </button>

//           <button
//             onClick={() => setShowFilters(!showFilters)}
//             style={{ background: "#343a40", color: "white", padding: "8px 12px", borderRadius: 6, cursor: "pointer" }}
//           >
//             {showFilters ? "⬆ Hide Filters" : "⬇ Show Filters"}
//           </button>
//         </div>

//         {showFilters && (
//           <div style={{ background: "#f8f9fa", padding: 10, borderRadius: 8, marginBottom: 12 }}>
//             <h4>⚙ Preferences</h4>
//             {Object.keys(weights).map((key) => (
//               <div key={key} style={{ marginBottom: 8 }}>
//                 <label>
//                   {key} ({weights[key]})
//                   <input
//                     type="range"
//                     min="0"
//                     max="1"
//                     step="0.01"
//                     value={weights[key]}
//                     onChange={(e) => setWeights({ ...weights, [key]: parseFloat(e.target.value) })}
//                     style={{ width: "100%" }}
//                   />
//                 </label>
//               </div>
//             ))}
//           </div>
//         )}

//         <hr />

//         {/* Recommended Stations */}
//         {recommendations.length > 0 && (
//           <>
//             <h3>⭐ Recommended ({recommendations.length})</h3>
//             <div style={{ display: "grid", gap: 10, marginBottom: 20 }}>
//               {recommendations.map((s) => (
//                 <div key={s.id} style={{ padding: 10, border: "2px solid #6f42c1", borderRadius: 10, background: "#f8f5ff" }}>
//                   <div style={{ fontWeight: 600 }}>{s.name}</div>
//                   <div style={{ fontSize: 12, color: "#666" }}>{s.provider}</div>
//                   <div style={{ fontSize: 12, marginTop: 4 }}>
//                     {s.distance_km?.toFixed(2)} km · ₹{s.price_per_kwh}/kWh · {s.power_kw} kW · ⭐ {s.rating ?? "-"}
//                     <br />
//                     Queue: {s.queue_length ?? 0} · ETA: {s.eta_mins ?? "N/A"} mins
//                   </div>
//                   <div style={{ display: "flex", flexDirection: "column", gap: "8px", marginTop: "8px" }}>
//                     <button onClick={() => openBookingModal(s)} style={{ background: "#28a745", color: "white", padding: "6px 10px", borderRadius: "6px", border: "none" }}>
//                       ✅ Book Now
//                     </button>
//                     <button onClick={() => getDirections(s)} style={{ background: "#ff5722", color: "white", padding: "6px 10px", borderRadius: "6px", border: "none" }}>
//                       🛣 Get Directions
//                     </button>
//                   </div>
//                 </div>
//               ))}
//             </div>
//           </>
//         )}

//         {/* All Stations */}
//         <h3>📍 Stations ({stations.length})</h3>
//         <div style={{ display: "grid", gap: 10 }}>
//           {stations.map((s) => (
//             <div
//               key={s.id}
//               onClick={() => setSelected(s)}
//               style={{
//                 padding: 10,
//                 border: "1px solid #ddd",
//                 borderRadius: 10,
//                 cursor: "pointer",
//                 background: selected?.id === s.id ? "#f0f8ff" : "white"
//               }}
//             >
//               <div style={{ fontWeight: 600 }}>{s.name}</div>
//               <div style={{ fontSize: 12, color: "#666" }}>{s.provider}</div>
//               <div style={{ fontSize: 12, marginTop: 4 }}>
//                 {s.distance_km?.toFixed(2)} km · ₹{s.price_per_kwh}/kWh · {s.power_kw} kW · ⭐ {s.rating ?? "-"}
//                 <br />
//                 Queue: {s.queue_length ?? 0} · ETA: {s.eta_mins ?? "N/A"} mins
//               </div>
//               <div style={{ display: "flex", flexDirection: "column", gap: "8px", marginTop: "8px" }}>
//                 <button onClick={() => openBookingModal(s)} style={{ background: "#28a745", color: "white", padding: "6px 10px", borderRadius: "6px", border: "none" }}>
//                   ✅ Book Now
//                 </button>
//                 <button onClick={() => getDirections(s)} style={{ background: "#ff5722", color: "white", padding: "6px 10px", borderRadius: "6px", border: "none" }}>
//                   🛣 Get Directions
//                 </button>
//               </div>
//             </div>
//           ))}
//         </div>
//       </div>

//       {/* MAP */}
//       <div>
//         <MapContainer center={center} zoom={12} style={{ height: "100%", width: "100%" }}>
//           <TileLayer attribution='&copy; OpenStreetMap' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
//           <Marker position={center}>
//             <Popup>
//               <b>Your Location</b><br />({lat}, {lon})
//             </Popup>
//           </Marker>

//           {stations.map((s) => (
//             <Marker key={s.id} position={[s.latitude, s.longitude]}>
//               <Popup>
//                 <b>{s.name}</b><br />
//                 {s.provider}<br />
//                 Queue: {s.queue_length ?? 0}<br />
//                 Price: {s.price_per_kwh} /kWh<br />
//                 Power: {s.power_kw} kW<br />
//                 ⭐ {s.rating ?? "-"}<br />
//                 <button onClick={() => openBookingModal(s)}>Book Now</button>
//               </Popup>
//             </Marker>
//           ))}

//           {routeFrom && routeTo && <RoutingControl from={routeFrom} to={routeTo} />}
//         </MapContainer>
//       </div>

//       {/* Booking Modal */}
//       {bookingStation && (
//         <BookingModal
//           isOpen={showBookingModal}
//           onClose={() => setShowBookingModal(false)}
//           station={bookingStation}
//           onBook={handleBooking}
//         />
//       )}

//       {/* My Bookings Modal */}
//       <Modal
//         isOpen={showBookingsModal}
//         onRequestClose={() => setShowBookingsModal(false)}
//         contentLabel="My Bookings"
//         style={{
//           overlay: { backgroundColor: "rgba(0, 0, 0, 0.6)", zIndex: 10000 },
//           content: {
//             top: "50%",
//             left: "50%",
//             right: "auto",
//             bottom: "auto",
//             transform: "translate(-50%, -50%)",
//             width: "600px",
//             padding: "25px",
//             borderRadius: "12px",
//             background: "#f8f9fa"
//           }
//         }}
//       >
//         <h2 style={{ textAlign: "center", color: "#007bff", fontWeight: 700 }}>📋 My Bookings</h2>
//         <hr />

//         <h3 style={{ color: "green" }}>🔔 Upcoming</h3>
//         {upcomingBookings.length === 0 ? (
//           <p>No upcoming bookings found.</p>
//         ) : (
//           upcomingBookings.map((b) => (
//             <div key={b.booking_id} style={{
//               padding: "12px",
//               marginBottom: "8px",
//               background: "white",
//               borderRadius: "8px",
//               boxShadow: "0 4px 8px rgba(0,0,0,0.1)",
//               display: "grid",
//               gridTemplateColumns: "1fr 1fr 1fr"
//             }}>
//               <div><b>Station:</b> {b.station_name}</div>
//               <div><b>Start:</b> {new Date(b.start_time).toLocaleString()}</div>
//               <div><b>Status:</b> <span style={{ color: "#28a745" }}>{b.status}</span></div>
//             </div>
//           ))
//         )}

//         <h3 style={{ color: "#555", marginTop: "20px" }}>📚 Past</h3>
//         {pastBookings.length === 0 ? (
//           <p>No past bookings found.</p>
//         ) : (
//           pastBookings.map((b) => (
//             <div key={b.booking_id} style={{
//               padding: "12px",
//               marginBottom: "8px",
//               background: "white",
//               borderRadius: "8px",
//               boxShadow: "0 4px 8px rgba(0,0,0,0.1)",
//               display: "grid",
//               gridTemplateColumns: "1fr 1fr 1fr"
//             }}>
//               <div><b>Station:</b> {b.station_name}</div>
//               <div><b>Start:</b> {new Date(b.start_time).toLocaleString()}</div>
//               <div><b>Status:</b> <span style={{ color: "#555" }}>{b.status}</span></div>
//             </div>
//           ))
//         )}
//       </Modal>
//     </div>
//   );
// }
















//UI version 1 -same to previous but slightly better

import { useEffect, useMemo, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import { api } from "./api";
import BookingModal from "./Components/BookingModel";
import Modal from "react-modal";
import RoutingControl from "./RoutingControl";

function toStation(item) {
  const e = item.entity ?? item;
  const queue = item.queue_length ?? e.queue_length ?? item.criteria?.[3] ?? 0;
  const avgMins = e.avg_session_mins ?? 30;

  return {
    id: e.id,
    name: e.name,
    provider: e.provider,
    latitude: e.latitude,
    longitude: e.longitude,
    price_per_kwh: e.price_per_kwh ?? item.criteria?.[1],
    power_kw: e.power_kw ?? item.criteria?.[2],
    rating: e.rating ?? item.criteria?.[4],
    queue_length: queue,
    distance_km: item.distance_km ?? item.criteria?.[0],
    score: item.score,
    eta_mins: queue * avgMins,
    avg_session_mins: avgMins
  };
}

export default function App() {
  const [lat, setLat] = useState(18.5204);
  const [lon, setLon] = useState(73.8567);
  const [radius, setRadius] = useState(5);
  const [stations, setStations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState(null);
  const center = useMemo(() => [lat, lon], [lat, lon]);

  const [recommendations, setRecommendations] = useState([]);
  const [routeFrom, setRouteFrom] = useState(null);
  const [routeTo, setRouteTo] = useState(null);

  const [showBookingModal, setShowBookingModal] = useState(false);
  const [bookingStation, setBookingStation] = useState(null);

  const [showBookingsModal, setShowBookingsModal] = useState(false);
  const [myBookings, setMyBookings] = useState([]);

  const [showFilters, setShowFilters] = useState(false);
  const [weights, setWeights] = useState({
    distance: 0.4,
    price: 0.25,
    queue: 0.2,
    power: 0.1,
    wait: 0.03,
    rating: 0.02,
  });

  function getDirections(station) {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition((pos) => {
        setRouteFrom([pos.coords.latitude, pos.coords.longitude]);
        setRouteTo([station.latitude, station.longitude]);
      });
    } else {
      alert("Please enter your location manually.");
    }
  }

  async function fetchRecommendations() {
    if (!lat || !lon) {
      alert("Location not available yet!");
      return;
    }
    try {
      const query = new URLSearchParams({
        lat,
        lon,
        radius_km: 10,
        top_n: 3,
        w_distance: weights.distance,
        w_price: weights.price,
        w_queue: weights.queue,
        w_power: weights.power,
        w_wait: weights.wait,
        w_rating: weights.rating,
      });
      const res = await fetch(`http://localhost:8000/recommendations/mcdm?${query}`);
      const data = await res.json();
      setRecommendations(Array.isArray(data) ? data.map(toStation) : []);
    } catch (err) {
      console.error("Error fetching recommendations:", err);
    }
  }

  async function fetchStations() {
    setLoading(true);
    try {
      const { data } = await api.get("/stations/nearby", {
        params: { lat, lon, radius_km: radius },
      });
      setStations(Array.isArray(data) ? data.map(toStation) : []);
    } catch (err) {
      console.error(err);
      alert("Failed to fetch stations.");
    } finally {
      setLoading(false);
    }
  }

  function openBookingModal(station) {
    setBookingStation(station);
    setShowBookingModal(true);
  }

  async function handleBooking(payload) {
    try {
      await api.post("/bookings", payload);
      alert(`Booking successful!\nReport at: ${new Date(payload.start_time).toLocaleString()}`);
      fetchStations();
      setShowBookingModal(false);
    } catch (err) {
      console.error("Booking failed:", err.response || err);
      alert("Failed to book station. Check console.");
    }
  }

  async function fetchMyBookings(userId) {
    try {
      const { data } = await api.get(`/my-bookings/${userId}`);
      setMyBookings(data);
      setShowBookingsModal(true);
    } catch (err) {
      console.error(err);
      alert("Failed to fetch bookings.");
    }
  }

  function useMyLocation() {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition((pos) => {
        setLat(pos.coords.latitude);
        setLon(pos.coords.longitude);
      });
    }
  }

  useEffect(() => {
    if ("geolocation" in navigator) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          setLat(pos.coords.latitude);
          setLon(pos.coords.longitude);
        },
        (err) => console.error("Error getting location:", err)
      );
    }
  }, []);

  useEffect(() => {
    fetchStations();
  }, [lat, lon, radius]);

  const now = new Date();
  const upcomingBookings = myBookings
    .filter((b) => new Date(b.end_time) > now)
    .sort((a, b) => new Date(a.start_time) - new Date(b.start_time));

  const pastBookings = myBookings
    .filter((b) => new Date(b.end_time) <= now)
    .sort((a, b) => new Date(a.start_time) - new Date(b.start_time));

  return (
    <div className="grid grid-cols-[380px_1fr] h-screen overflow-hidden">
      {/* LEFT PANEL */}
      <div className="p-4 border-r border-gray-200 overflow-auto bg-gray-50">
        <h2 className="text-2xl font-bold mb-4 text-indigo-600">⚡ EV Station Finder</h2>

        <button
          onClick={() => fetchMyBookings("DemoUser")}
          className="w-full mb-4 py-2 px-3 bg-green-500 text-white font-semibold rounded-lg hover:bg-green-600 transition-colors"
        >
          📄 My Bookings
        </button>

        <div className="grid gap-3 mb-4">
          <label className="flex flex-col text-gray-700 font-medium">
            Latitude
            <input
              value={lat}
              onChange={(e) => setLat(Number(e.target.value))}
              className="mt-1 p-2 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
          </label>

          <label className="flex flex-col text-gray-700 font-medium">
            Longitude
            <input
              value={lon}
              onChange={(e) => setLon(Number(e.target.value))}
              className="mt-1 p-2 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
          </label>

          <label className="flex flex-col text-gray-700 font-medium">
            Radius (km)
            <input
              type="number"
              min="1"
              value={radius}
              onChange={(e) => setRadius(Number(e.target.value))}
              className="mt-1 p-2 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
          </label>

          <button
            onClick={useMyLocation}
            className="py-2 px-3 bg-teal-500 text-white rounded-lg hover:bg-teal-600 transition-colors"
          >
            📍 Use My Location
          </button>

          <button
            onClick={fetchStations}
            disabled={loading}
            className={`py-2 px-3 rounded-lg text-white font-semibold transition-colors ${loading ? "bg-gray-400 cursor-not-allowed" : "bg-blue-500 hover:bg-blue-600"}`}
          >
            {loading ? "Loading..." : "🔍 Find Stations"}
          </button>

          <button
            onClick={fetchRecommendations}
            className="py-2 px-3 rounded-lg bg-purple-600 hover:bg-purple-700 text-white font-semibold transition-colors"
          >
            ⭐ Top 3 Recommendations
          </button>

          <button
            onClick={() => setShowFilters(!showFilters)}
            className="py-2 px-3 rounded-lg bg-gray-800 hover:bg-gray-900 text-white font-semibold transition-colors"
          >
            {showFilters ? "⬆ Hide Filters" : "⬇ Show Filters"}
          </button>
        </div>

        {showFilters && (
          <div className="bg-white p-3 rounded-lg shadow-md mb-4">
            <h4 className="font-semibold mb-2 text-gray-800">⚙ Preferences</h4>
            {Object.keys(weights).map((key) => (
              <div key={key} className="mb-2">
                <label className="flex flex-col text-gray-700 font-medium">
                  {key} ({weights[key]})
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.01"
                    value={weights[key]}
                    onChange={(e) => setWeights({ ...weights, [key]: parseFloat(e.target.value) })}
                    className="mt-1 w-full accent-indigo-500"
                  />
                </label>
              </div>
            ))}
          </div>
        )}

        <hr className="my-4 border-gray-300" />

        {/* Recommended Stations */}
        {recommendations.length > 0 && (
          <>
            <h3 className="text-lg font-semibold text-indigo-600 mb-2">⭐ Recommended ({recommendations.length})</h3>
            <div className="grid gap-3 mb-4">
              {recommendations.map((s) => (
                <div
                  key={s.id}
                  className="p-3 rounded-xl bg-indigo-50 border-2 border-indigo-400 shadow hover:shadow-lg transition-shadow cursor-pointer"
                >
                  <div className="font-semibold">{s.name}</div>
                  <div className="text-sm text-gray-600">{s.provider}</div>
                  <div className="text-sm mt-2 text-gray-700">
                    {s.distance_km?.toFixed(2)} km · ₹{s.price_per_kwh}/kWh · {s.power_kw} kW · ⭐ {s.rating ?? "-"}
                    <br />
                    Queue: {s.queue_length ?? 0} · ETA: {s.eta_mins ?? "N/A"} mins
                  </div>
                  <div className="flex flex-col gap-2 mt-3">
                    <button
                      onClick={() => openBookingModal(s)}
                      className="py-1 px-3 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors font-semibold"
                    >
                      ✅ Book Now
                    </button>
                    <button
                      onClick={() => getDirections(s)}
                      className="py-1 px-3 bg-orange-500 text-white rounded-lg hover:bg-orange-600 transition-colors font-semibold"
                    >
                      🛣 Get Directions
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        {/* All Stations */}
        <h3 className="text-lg font-semibold text-gray-700 mb-2">📍 Stations ({stations.length})</h3>
        <div className="grid gap-3">
          {stations.map((s) => (
            <div
              key={s.id}
              onClick={() => setSelected(s)}
              className={`p-3 rounded-xl border cursor-pointer transition-shadow ${
                selected?.id === s.id
                  ? "bg-blue-50 border-blue-400 shadow-lg"
                  : "bg-white border-gray-200 hover:shadow-md"
              }`}
            >
              <div className="font-semibold">{s.name}</div>
              <div className="text-sm text-gray-600">{s.provider}</div>
              <div className="text-sm mt-2 text-gray-700">
                {s.distance_km?.toFixed(2)} km · ₹{s.price_per_kwh}/kWh · {s.power_kw} kW · ⭐ {s.rating ?? "-"}
                <br />
                Queue: {s.queue_length ?? 0} · ETA: {s.eta_mins ?? "N/A"} mins
              </div>
              <div className="flex flex-col gap-2 mt-3">
                <button
                  onClick={() => openBookingModal(s)}
                  className="py-1 px-3 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors font-semibold"
                >
                  ✅ Book Now
                </button>
                <button
                  onClick={() => getDirections(s)}
                  className="py-1 px-3 bg-orange-500 text-white rounded-lg hover:bg-orange-600 transition-colors font-semibold"
                >
                  🛣 Get Directions
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* MAP */}
      <div>
        <MapContainer center={center} zoom={12} style={{ height: "100%", width: "100%" }}>
          <TileLayer attribution='&copy; OpenStreetMap' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
          <Marker position={center}>
            <Popup>
              <b>Your Location</b>
              <br />
              ({lat}, {lon})
            </Popup>
          </Marker>

          {stations.map((s) => (
            <Marker key={s.id} position={[s.latitude, s.longitude]}>
              <Popup>
                <b>{s.name}</b>
                <br />
                {s.provider}
                <br />
                Queue: {s.queue_length ?? 0}
                <br />
                Price: {s.price_per_kwh} /kWh
                <br />
                Power: {s.power_kw} kW
                <br />
                ⭐ {s.rating ?? "-"}
                <br />
                <button onClick={() => openBookingModal(s)}>Book Now</button>
              </Popup>
            </Marker>
          ))}

          {routeFrom && routeTo && <RoutingControl from={routeFrom} to={routeTo} />}
        </MapContainer>
      </div>

      {/* Booking Modal */}
      {bookingStation && (
        <BookingModal
          isOpen={showBookingModal}
          onClose={() => setShowBookingModal(false)}
          station={bookingStation}
          onBook={handleBooking}
        />
      )}

      {/* My Bookings Modal */}
      <Modal
        isOpen={showBookingsModal}
        onRequestClose={() => setShowBookingsModal(false)}
        contentLabel="My Bookings"
        className="outline-none"
        overlayClassName="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-[9999]"
        style={{
          content: {
            position: "relative",
            inset: "auto",
            padding: "0",
            border: "none",
            borderRadius: "12px",
            width: "600px",
            background: "transparent",
          },
        }}
      >
        <div className="bg-gray-50 rounded-xl p-6 shadow-lg">
          <h2 className="text-center text-2xl font-bold text-blue-600 mb-4">📋 My Bookings</h2>
          <hr className="mb-4" />

          <h3 className="text-green-600 font-semibold mb-2">🔔 Upcoming</h3>
          {upcomingBookings.length === 0 ? (
            <p className="text-gray-700 mb-2">No upcoming bookings found.</p>
          ) : (
            upcomingBookings.map((b) => (
              <div
                key={b.booking_id}
                className="grid grid-cols-3 gap-2 bg-white p-3 rounded-lg shadow hover:shadow-md mb-2 transition-shadow"
              >
                <div>
                  <b>Station:</b> {b.station_name}
                </div>
                <div>
                  <b>Start:</b> {new Date(b.start_time).toLocaleString()}
                </div>
                <div>
                  <b>Status:</b>{" "}
                  <span className="text-green-500">{b.status}</span>
                </div>
              </div>
            ))
          )}

          <h3 className="text-gray-700 font-semibold mt-4 mb-2">📚 Past</h3>
          {pastBookings.length === 0 ? (
            <p className="text-gray-700 mb-2">No past bookings found.</p>
          ) : (
            pastBookings.map((b) => (
              <div
                key={b.booking_id}
                className="grid grid-cols-3 gap-2 bg-white p-3 rounded-lg shadow hover:shadow-md mb-2 transition-shadow"
              >
                <div>
                  <b>Station:</b> {b.station_name}
                </div>
                <div>
                  <b>Start:</b> {new Date(b.start_time).toLocaleString()}
                </div>
                <div>
                  <b>Status:</b> <span className="text-gray-500">{b.status}</span>
                </div>
              </div>
            ))
          )}
        </div>
      </Modal>
    </div>
  );
}







// electircPe

// import React, { useState, useEffect, useMemo } from 'react';
// import Header from './Components/Header.jsx';
// import Footer from './Components/Footer.jsx';
// import MapView from './Components/MapView.jsx';
// // import { api } from './api'; // Ensure you have this or replace with actual fetch
// import RoutingControl from './RoutingControl.jsx';
// import BookingModal from './Components/BookingModel.jsx'; // Create this component similarly
// import Modal from 'react-modal';

// function toStation(item) {
//   const e = item.entity ?? item;
//   const queue = item.queue_length ?? e.queue_length ?? item.criteria?.[3] ?? 0;
//   const avgMins = e.avg_session_mins ?? 30;
//   return {
//     id: e.id,
//     name: e.name,
//     provider: e.provider,
//     latitude: e.latitude,
//     longitude: e.longitude,
//     price_per_kwh: e.price_per_kwh ?? item.criteria?.[1],
//     power_kw: e.power_kw ?? item.criteria?.[2],
//     rating: e.rating ?? item.criteria?.[4],
//     queue_length: queue,
//     distance_km: item.distance_km ?? item.criteria?.[0],
//     score: item.score,
//     eta_mins: queue * avgMins,
//     avg_session_mins: avgMins,
//   };
// }

// export default function App() {
//   const [lat, setLat] = useState(18.5204);
//   const [lon, setLon] = useState(73.8567);
//   const [radius, setRadius] = useState(5);
//   const [stations, setStations] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [routeFrom, setRouteFrom] = useState(null);
//   const [routeTo, setRouteTo] = useState(null);
//   const [showBookingModal, setShowBookingModal] = useState(false);
//   const [bookingStation, setBookingStation] = useState(null);

//   const center = useMemo(() => [lat, lon], [lat, lon]);

//   useEffect(() => {
//     if ("geolocation" in navigator) {
//       navigator.geolocation.getCurrentPosition(
//         (pos) => {
//           setLat(pos.coords.latitude);
//           setLon(pos.coords.longitude);
//         },
//         (err) => console.error("Error getting location:", err)
//       );
//     }
//   }, []);

//   useEffect(() => {
//     fetchStations();
//   }, [lat, lon, radius]);

//   const fetchStations = async () => {
//     setLoading(true);
//     try {
//       const { data } = await api.get("/stations/nearby", {
//         params: { lat, lon, radius_km: radius },
//       });
//       setStations(Array.isArray(data) ? data.map(toStation) : []);
//     } catch (err) {
//       console.error(err);
//       alert("Failed to fetch stations.");
//     } finally {
//       setLoading(false);
//     }
//   };

//   const getDirections = (station) => {
//     if (navigator.geolocation) {
//       navigator.geolocation.getCurrentPosition((pos) => {
//         setRouteFrom([pos.coords.latitude, pos.coords.longitude]);
//         setRouteTo([station.latitude, station.longitude]);
//       });
//     } else {
//       alert("Please allow location access.");
//     }
//   };

//   const openBookingModal = (station) => {
//     setBookingStation(station);
//     setShowBookingModal(true);
//   };

//   return (
//     <div className="min-h-screen flex flex-col bg-gray-50">
//       <Header fetchStations={fetchStations} />
//       <MapView 
//         stations={stations} 
//         openBookingModal={openBookingModal} 
//         routeFrom={routeFrom} 
//         routeTo={routeTo} 
//         center={center}
//       />
//       <Footer getDirections={() => { if(stations.length) getDirections(stations[0]); }} />
      
//       {bookingStation && (
//         <BookingModal
//           isOpen={showBookingModal}
//           onClose={() => setShowBookingModal(false)}
//           station={bookingStation}
//         />
//       )}
//     </div>
//   );
// }
