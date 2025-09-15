// // RoutingControl.jsx
// import L from "leaflet";
// import "leaflet-routing-machine";
// import { useMap } from "react-leaflet";
// import { useEffect } from "react";

// export default function RoutingControl({ from, to }) {
//   const map = useMap();

//   useEffect(() => {
//     if (!from || !to) return;

//     const control = L.Routing.control({
//       waypoints: [
//         L.latLng(from[0], from[1]),
//         L.latLng(to[0], to[1])
//       ],
//       routeWhileDragging: true,
//       show: false,
//       showAlternatives: false,
//       addWaypoints: false,
//     }).addTo(map);

//     return () => map.removeControl(control);
//   }, [from, to, map]);

//   return null;
// }



import { useEffect } from "react";
import { useMap } from "react-leaflet";
import L from "leaflet";
import "leaflet-routing-machine";

export default function RoutingControl({ from, to }) {
  const map = useMap();

  useEffect(() => {
    if (!from || !to) return;

    const routingControl = L.Routing.control({
      waypoints: [L.latLng(from[0], from[1]), L.latLng(to[0], to[1])],
      lineOptions: { styles: [{ color: "blue", weight: 4 }] },
      addWaypoints: false,
      routeWhileDragging: false,
      show: false,  // Prevents default transparent directions panel
      createMarker: (i, wp) => {
        return L.marker(wp.latLng, {
          icon: L.icon({
            iconUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png",
            iconSize: [25, 41],
            iconAnchor: [12, 41],
          }),
        });
      },
    }).addTo(map);

    return () => map.removeControl(routingControl);
  }, [from, to, map]);

  return null;
}



// import { useEffect } from "react";
// import { useMap } from "react-leaflet";
// import L from "leaflet";
// import "leaflet-routing-machine";

// export default function RoutingControl({ from, to, setDirections }) {
//   const map = useMap();

//   useEffect(() => {
//     if (!from || !to) return;

//     const routingControl = L.Routing.control({
//       waypoints: [L.latLng(from[0], from[1]), L.latLng(to[0], to[1])],
//       lineOptions: { styles: [{ color: "blue", weight: 4 }] },
//       addWaypoints: false,
//       routeWhileDragging: false,
//       createMarker: (i, wp) => {
//         return L.marker(wp.latLng, {
//           icon: L.icon({
//             iconUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png",
//             iconSize: [25, 41],
//             iconAnchor: [12, 41],
//           }),
//         });
//       },
//       containerClassName: 'hidden', // Custom class to hide the default panel
//     }).addTo(map);

//     routingControl.on('routesfound', function (e) {
//       const route = e.routes[0];
//       const steps = [];
//       route.instructions.forEach(instr => {
//         steps.push({
//           instruction: instr.text,  // clean text instruction
//           distance: { text: `${(instr.distance / 1000).toFixed(2)} km` }
//         });
//       });
//       setDirections(steps);  // Pass directions to custom panel
//     });

//     return () => map.removeControl(routingControl);
//   }, [from, to, map, setDirections]);

//   return null;
// }
