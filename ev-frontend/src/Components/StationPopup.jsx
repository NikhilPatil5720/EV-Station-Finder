import React from 'react';

const StationPopup = ({ station, openBookingModal }) => {
  return (
    <div className="text-sm">
      <h3 className="font-semibold">{station.name}</h3>
      <p>{station.address}</p>
      <button 
        onClick={() => openBookingModal(station)} 
        className="mt-2 bg-green-500 text-white px-3 py-1 rounded hover:bg-green-600 transition"
      >
        Book Slot
      </button>
    </div>
  );
};

export default StationPopup;
