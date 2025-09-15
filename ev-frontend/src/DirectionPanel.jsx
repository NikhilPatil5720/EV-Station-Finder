import React from "react";

export default function DirectionsPanel({ directions }) {
  if (!directions || directions.length === 0) return null;

  return (
    <div style={{
      position: "absolute",
      top: "20px",
      right: "20px",
      width: "300px",
      maxHeight: "80vh",
      overflowY: "auto",
      background: "white",
      borderRadius: "8px",
      boxShadow: "0 4px 12px rgba(0,0,0,0.15)",
      padding: "16px",
      zIndex: 10000
    }}>
      <h3 style={{ marginBottom: "10px", fontWeight: "bold", textAlign: "center" }}>🛣️ Directions</h3>
      <ol style={{ paddingLeft: "20px" }}>
        {directions.map((step, index) => (
          <li key={index} style={{ marginBottom: "12px" }}>
            <div dangerouslySetInnerHTML={{ __html: step.instruction }}></div>
            <small>Distance: {step.distance.text}</small>
          </li>
        ))}
      </ol>
    </div>
  );
}
