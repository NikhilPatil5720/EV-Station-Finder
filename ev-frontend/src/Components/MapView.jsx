import React from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import RoutingControl from '../RoutingControl';
import StationPopup from '../Components/StationPopup';

const MapView = ({ stations, openBookingModal }) => {
  return (
    <div className="flex-1 relative">
      <MapContainer center={[51.505, -0.09]} zoom={13} className="h-full w-full rounded-lg shadow-md">
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution="&copy; OpenStreetMap contributors"
        />
        {stations.map((station, idx) => (
          <Marker key={idx} position={[station.lat, station.lng]}>
            <Popup>
              <StationPopup station={station} openBookingModal={openBookingModal} />
            </Popup>
          </Marker>
        ))}
        <RoutingControl />
      </MapContainer>
    </div>
  );
};

export default MapView;
