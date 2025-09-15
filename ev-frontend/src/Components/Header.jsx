import React from 'react';

const Header = ({ fetchStations }) => {
  return (
    <header className="bg-white shadow p-4 flex justify-between items-center">
      <h1 className="text-xl font-bold text-gray-800">Electric Charging</h1>
      <button 
        onClick={fetchStations}
        className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
      >
        Refresh Stations
      </button>
    </header>
  );
};

export default Header;
