import React from 'react';

const Footer = ({ getDirections }) => {
  return (
    <footer className="bg-white p-4 flex justify-around items-center border-t border-gray-200">
      <button 
        onClick={getDirections}
        className="flex items-center space-x-2 bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700 transition"
      >
        <span>Get Directions</span>
      </button>
      <button 
        onClick={() => alert('Open Filters')}
        className="flex items-center space-x-2 bg-gray-200 px-4 py-2 rounded hover:bg-gray-300 transition"
      >
        <span>Filter</span>
      </button>
    </footer>
  );
};

export default Footer;
