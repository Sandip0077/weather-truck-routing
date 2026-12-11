import type { Map as MapLibreMap } from "maplibre-gl";

const RISK_COLORS = ["#2E9E6B", "#E3B023", "#EE8A1F", "#D63B3B", "#4A1230"];

export function addRouteLayers(map: MapLibreMap) {
  map.addLayer({
    id: "heatmap",
    type: "heatmap",
    source: "heat",
    paint: {
      "heatmap-weight": ["get", "r0"],
      "heatmap-intensity": 0.95,
      "heatmap-radius": 34,
      "heatmap-opacity": 0.55,
      "heatmap-color": [
        "interpolate",
        ["linear"],
        ["heatmap-density"],
        0,
        "rgba(0,0,0,0)",
        0.2,
        "#2E9E6B",
        0.44,
        "#E3B023",
        0.7,
        "#EE8A1F",
        1,
        "#D63B3B",
      ],
    },
  });
  map.addLayer({
    id: "route-glow",
    type: "line",
    source: "routes",
    filter: ["==", ["get", "routeId"], ""],
    paint: {
      "line-color": "#0E8C7F",
      "line-width": 18,
      "line-opacity": 0.25,
      "line-blur": 8,
    },
  });
  map.addLayer({
    id: "route-lines",
    type: "line",
    source: "routes",
    paint: {
      "line-color": [
        "match",
        ["get", "level"],
        0,
        RISK_COLORS[0],
        1,
        RISK_COLORS[1],
        2,
        RISK_COLORS[2],
        3,
        RISK_COLORS[3],
        RISK_COLORS[4],
      ],
      "line-width": 4,
      "line-opacity": 0.95,
    },
  });
  map.addLayer({
    id: "checkpoints-halo",
    type: "circle",
    source: "checkpoints",
    paint: {
      "circle-radius": 7,
      "circle-color": "#ffffff",
      "circle-opacity": 0.9,
    },
  });
  map.addLayer({
    id: "checkpoints",
    type: "circle",
    source: "checkpoints",
    paint: {
      "circle-radius": 4,
      "circle-color": [
        "match",
        ["get", "level"],
        0,
        RISK_COLORS[0],
        1,
        RISK_COLORS[1],
        2,
        RISK_COLORS[2],
        3,
        RISK_COLORS[3],
        RISK_COLORS[4],
      ],
      "circle-stroke-color": "#14213D",
      "circle-stroke-width": 1,
    },
  });
  map.addLayer({
    id: "route-label-dot",
    type: "circle",
    source: "route-labels",
    paint: {
      "circle-radius": 15,
      "circle-color": "#14213D",
      "circle-stroke-color": "#ffffff",
      "circle-stroke-width": 2,
    },
  });
  map.addLayer({
    id: "route-labels",
    type: "symbol",
    source: "route-labels",
    layout: {
      "text-field": ["get", "label"],
      "text-size": 12,
      "text-font": ["Open Sans Bold"],
      "text-allow-overlap": true,
    },
    paint: { "text-color": "#ffffff" },
  });
  map.addLayer({
    id: "terminals",
    type: "circle",
    source: "terminals",
    paint: {
      "circle-radius": 8,
      "circle-color": "#0F5FD7",
      "circle-stroke-color": "#ffffff",
      "circle-stroke-width": 3,
    },
  });
}
