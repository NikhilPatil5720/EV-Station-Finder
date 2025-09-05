// RoutingControl.jsx
import L from "leaflet";
import "leaflet-routing-machine";
import { useMap } from "react-leaflet";
import { useEffect } from "react";

export default function RoutingControl({ from, to }) {
  const map = useMap();

  useEffect(() => {
    if (!from || !to) return;

    const control = L.Routing.control({
      waypoints: [
        L.latLng(from[0], from[1]),
        L.latLng(to[0], to[1])
      ],
      routeWhileDragging: true,
      showAlternatives: false,
      addWaypoints: false
    }).addTo(map);

    return () => map.removeControl(control);
  }, [from, to, map]);

  return null;
}
