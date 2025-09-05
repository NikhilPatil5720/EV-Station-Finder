import Modal from "react-modal";
import { useState } from "react";

Modal.setAppElement("#root");

function BookingModal({ isOpen, onClose, station, onBook }) {
  const [username, setUsername] = useState("");
  const [connector, setConnector] = useState("Type2");
  const [startTime, setStartTime] = useState("");
  const [endTime, setEndTime] = useState("");

  const handleBook = () => {
    onBook({
      user_id: username || "Anonymous",
      station_id: station.id,
      connector_type: connector,
      start_time: startTime,
      end_time: endTime,
      status: "reserved",
    });
    onClose();
  };

  return (
    <Modal
      isOpen={isOpen}
      onRequestClose={onClose}
      contentLabel="Book Station"
      style={{
        overlay: {
          backgroundColor: "rgba(0,0,0,0.6)",
          zIndex: 10000,
        },
        content: {
          top: "50%",
          left: "50%",
          right: "auto",
          bottom: "auto",
          transform: "translate(-50%, -50%)",
          width: "350px",
          padding: "25px",
          borderRadius: "12px",
          boxShadow: "0 8px 25px rgba(0,0,0,0.3)",
          border: "none",
          background: "linear-gradient(145deg, #ffffff, #f0f0f0)",
        },
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 15 }}>
        <h2 style={{ fontSize: 20, fontWeight: 600 }}>{station.name}</h2>
        <button onClick={onClose} style={{ border: "none", background: "transparent", fontSize: 18, cursor: "pointer" }}>✖</button>
      </div>

      <div style={{ display: "grid", gap: 10 }}>
        <input
          type="text"
          placeholder="Your Name"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          style={{ padding: 8, borderRadius: 8, border: "1px solid #ccc" }}
        />
        <select
          value={connector}
          onChange={(e) => setConnector(e.target.value)}
          style={{ padding: 8, borderRadius: 8, border: "1px solid #ccc" }}
        >
          <option>Type1</option>
          <option>Type2</option>
          <option>CCS</option>
          <option>CHAdeMO</option>
        </select>
        <input
          type="datetime-local"
          value={startTime}
          onChange={(e) => setStartTime(e.target.value)}
          style={{ padding: 8, borderRadius: 8, border: "1px solid #ccc" }}
        />
        <input
          type="datetime-local"
          value={endTime}
          onChange={(e) => setEndTime(e.target.value)}
          style={{ padding: 8, borderRadius: 8, border: "1px solid #ccc" }}
        />

        <button
          onClick={handleBook}
          style={{
            padding: "10px",
            borderRadius: "8px",
            border: "none",
            background: "linear-gradient(90deg, #28a745, #20c997)",
            color: "white",
            fontWeight: 600,
            cursor: "pointer",
            transition: "0.2s",
          }}
          onMouseEnter={(e) => e.currentTarget.style.filter = "brightness(1.1)"}
          onMouseLeave={(e) => e.currentTarget.style.filter = "brightness(1)"}
        >
          Book Now
        </button>
      </div>
    </Modal>
  );
}

export default BookingModal;





//version 2


// import React, { useState } from "react";
// import Modal from "react-modal";

// // Make modal appear on top of everything
// Modal.setAppElement("#root");

// export default function BookingModal({ isOpen, onClose, station, onBook }) {
//   const [form, setForm] = useState({
//     user_id: "",
//     connector_type: "Type2",
//     start_time: new Date().toISOString().slice(0, 16),
//     end_time: new Date(new Date().getTime() + 30 * 60000).toISOString().slice(0, 16),
//   });

//   function handleChange(e) {
//     setForm({ ...form, [e.target.name]: e.target.value });
//   }

//   function handleSubmit(e) {
//     e.preventDefault();
//     const payload = {
//       ...form,
//       station_id: station.id,
//       status: "reserved",
//     };
//     onBook(payload);
//   }

//   return (
//     <Modal
//       isOpen={isOpen}
//       onRequestClose={onClose}
//       style={{
//         overlay: {
//           backgroundColor: "rgba(0,0,0,0.5)",
//           zIndex: 1000,
//         },
//         content: {
//           top: "50%",
//           left: "50%",
//           right: "auto",
//           bottom: "auto",
//           marginRight: "-50%",
//           transform: "translate(-50%, -50%)",
//           padding: "30px",
//           borderRadius: "15px",
//           width: "400px",
//           boxShadow: "0 5px 20px rgba(0,0,0,0.3)",
//           backgroundColor: "#fdfdfd",
//           fontFamily: "Arial, sans-serif",
//         },
//       }}
//     >
//       <h2 style={{ marginBottom: 15, color: "#333" }}>🚗 Book Station</h2>
//       <p style={{ marginBottom: 20, color: "#555" }}>
//         {station.name} ({station.provider})<br />
//         Queue: {station.queue_length ?? 0} · Price: ₹{station.price_per_kwh}/kWh
//       </p>
//       <form onSubmit={handleSubmit} style={{ display: "grid", gap: "12px" }}>
//         <input
//           type="text"
//           name="user_id"
//           placeholder="Your Name"
//           value={form.user_id}
//           onChange={handleChange}
//           required
//           style={{ padding: 10, borderRadius: 8, border: "1px solid #ccc", width: "100%" }}
//         />
//         <select
//           name="connector_type"
//           value={form.connector_type}
//           onChange={handleChange}
//           style={{ padding: 10, borderRadius: 8, border: "1px solid #ccc", width: "100%" }}
//         >
//           <option value="Type2">Type2</option>
//           <option value="CCS">CCS</option>
//           <option value="CHAdeMO">CHAdeMO</option>
//         </select>
//         <label style={{ fontSize: 12, color: "#666" }}>Start Time</label>
//         <input
//           type="datetime-local"
//           name="start_time"
//           value={form.start_time}
//           onChange={handleChange}
//           required
//           style={{ padding: 10, borderRadius: 8, border: "1px solid #ccc", width: "100%" }}
//         />
//         <label style={{ fontSize: 12, color: "#666" }}>End Time</label>
//         <input
//           type="datetime-local"
//           name="end_time"
//           value={form.end_time}
//           onChange={handleChange}
//           required
//           style={{ padding: 10, borderRadius: 8, border: "1px solid #ccc", width: "100%" }}
//         />
//         <div style={{ display: "flex", justifyContent: "space-between", marginTop: 10 }}>
//           <button
//             type="button"
//             onClick={onClose}
//             style={{ padding: "10px 15px", borderRadius: 8, background: "#ccc", border: "none", cursor: "pointer" }}
//           >
//             Cancel
//           </button>
//           <button
//             type="submit"
//             style={{ padding: "10px 15px", borderRadius: 8, background: "#28a745", color: "white", border: "none", cursor: "pointer" }}
//           >
//             Book Now
//           </button>
//         </div>
//       </form>
//     </Modal>
//   );
// }
