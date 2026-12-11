import { useEffect, useRef } from "react";
import type { GeoJSONSource, Map as MapLibreMap } from "maplibre-gl";
import { addRouteLayers } from "./mapLayers";
import type { Analysis, Route } from "./types";

type Props = {
  analysis: Analysis | null;
  selectedId: string | null;
  onSelect: (id: string) => void;
  bindControls: (controls: {
    setHour: (hour: number) => void;
    fit: (route: Route) => void;
    setHeatVisible: (visible: boolean) => void;
  }) => void;
};
const colors = ["#2E9E6B", "#E3B023", "#EE8A1F", "#D63B3B", "#4A1230"];
const simplify = (line: [number, number][]) =>
  line.length > 5000
    ? line.filter((_, index) => index % Math.ceil(line.length / 5000) === 0)
    : line;
const empty = { type: "FeatureCollection" as const, features: [] };
const routeFeatures = (routes: Route[]) => ({
  type: "FeatureCollection" as const,
  features: routes.flatMap((route) =>
    route.checkpoints.slice(1).map((point, index) => ({
      type: "Feature" as const,
      geometry: {
        type: "LineString" as const,
        coordinates: [route.checkpoints[index].coordinates, point.coordinates],
      },
      properties: {
        routeId: route.id,
        level: route.checkpoints[index].level,
      },
    })),
  ),
});
const checkpointFeatures = (routes: Route[]) => ({
  type: "FeatureCollection" as const,
  features: routes.flatMap((route) =>
    route.checkpoints.map((point) => ({
      type: "Feature" as const,
      geometry: { type: "Point" as const, coordinates: point.coordinates },
      properties: {
        routeId: route.id,
        level: point.level,
        eta: new Date(point.eta).toLocaleString(),
        weather: `Wind ${point.wind_mph.toFixed(0)} mph · gusts ${point.wind_gust_mph.toFixed(0)} mph<br>Rain ${point.rain_in_hr.toFixed(2)} in/hr · Snow ${point.snow_in_hr.toFixed(2)} in/hr`,
      },
    })),
  ),
});
const routeLabels = (routes: Route[]) => ({
  type: "FeatureCollection" as const,
  features: routes.map((route, index) => ({
    type: "Feature" as const,
    geometry: {
      type: "Point" as const,
      coordinates: route.geometry[Math.floor(route.geometry.length / 2)],
    },
    properties: { routeId: route.id, label: String.fromCharCode(65 + index) },
  })),
});
const terminals = (routes: Route[]) =>
  !routes[0]
    ? empty
    : {
        type: "FeatureCollection" as const,
        features: [
          {
            type: "Feature" as const,
            geometry: {
              type: "Point" as const,
              coordinates: routes[0].geometry[0],
            },
            properties: { label: "Origin" },
          },
          {
            type: "Feature" as const,
            geometry: {
              type: "Point" as const,
              coordinates: routes[0].geometry[routes[0].geometry.length - 1],
            },
            properties: { label: "Destination" },
          },
        ],
      };

export default function MapCanvas({
  analysis,
  selectedId,
  onSelect,
  bindControls,
}: Props) {
  const node = useRef<HTMLDivElement>(null);
  const map = useRef<MapLibreMap>();
  const frame = useRef<number>();
  const loaded = useRef(false);
  const selectRef = useRef(onSelect);
  const analysisRef = useRef(analysis);
  const selectedRef = useRef(selectedId);
  selectRef.current = onSelect;
  analysisRef.current = analysis;
  selectedRef.current = selectedId;
  const sync = (
    instance: MapLibreMap,
    result: Analysis,
    routeId: string | null,
  ) => {
    (instance.getSource("routes") as GeoJSONSource).setData(
      routeFeatures(result.routes),
    );
    (instance.getSource("checkpoints") as GeoJSONSource).setData(
      checkpointFeatures(result.routes),
    );
    (instance.getSource("heat") as GeoJSONSource).setData(result.heatmap);
    (instance.getSource("route-labels") as GeoJSONSource).setData(
      routeLabels(result.routes),
    );
    (instance.getSource("terminals") as GeoJSONSource).setData(
      terminals(result.routes),
    );
    instance.setFilter("route-glow", [
      "==",
      ["get", "routeId"],
      result.recommended_route_id ?? "",
    ]);
    instance.setPaintProperty("route-lines", "line-width", [
      "case",
      ["==", ["get", "routeId"], routeId],
      7,
      3.5,
    ]);
  };
  useEffect(() => {
    let disposed = false;
    import("maplibre-gl").then(({ default: ML }) => {
      if (disposed || !node.current) return;
      const instance = new ML.Map({
        container: node.current,
        style: "https://basemaps.cartocdn.com/gl/voyager-gl-style/style.json",
        center: [-98, 39],
        zoom: 3.45,
        attributionControl: false,
        maxPitch: 55,
      });
      map.current = instance;
      instance.addControl(
        new ML.NavigationControl({ visualizePitch: true }),
        "bottom-right",
      );
      instance.addControl(new ML.FullscreenControl(), "bottom-right");
      instance.on("load", () => {
        loaded.current = true;
        for (const source of [
          "routes",
          "checkpoints",
          "heat",
          "route-labels",
          "terminals",
        ])
          instance.addSource(source, { type: "geojson", data: empty });
        addRouteLayers(instance);
        instance.on("click", "route-lines", (event) => {
          const id = event.features?.[0]?.properties?.routeId as
            string | undefined;
          if (id) selectRef.current(id);
        });
        instance.on("click", "checkpoints", (event) => {
          const point = event.features?.[0]?.properties;
          if (point && event.lngLat)
            new ML.Popup({ closeButton: false, offset: 10 })
              .setLngLat(event.lngLat)
              .setHTML(
                `<div class="weather-popup"><b>${point.eta}</b><br>${point.weather}</div>`,
              )
              .addTo(instance);
        });
        bindControls({
          setHour: (hour) => {
            cancelAnimationFrame(frame.current!);
            frame.current = requestAnimationFrame(() =>
              instance.setPaintProperty("heatmap", "heatmap-weight", [
                "get",
                `r${hour}`,
              ]),
            );
          },
          setHeatVisible: (visible) =>
            instance.setLayoutProperty(
              "heatmap",
              "visibility",
              visible ? "visible" : "none",
            ),
          fit: (route) => {
            const coordinates = simplify(route.geometry);
            const bounds = coordinates.reduce(
              (value, point) => value.extend(point),
              new ML.LngLatBounds(coordinates[0], coordinates[0]),
            );
            instance.fitBounds(bounds, {
              padding: { left: 500, right: 120, top: 120, bottom: 180 },
              duration: 850,
              maxZoom: 8,
            });
          },
        });
        if (analysisRef.current)
          sync(instance, analysisRef.current, selectedRef.current);
      });
    });
    return () => {
      disposed = true;
      map.current?.remove();
      cancelAnimationFrame(frame.current!);
    };
  }, [bindControls]);
  useEffect(() => {
    if (loaded.current && map.current && analysis)
      sync(map.current, analysis, selectedId);
  }, [analysis, selectedId]);
  return (
    <div
      ref={node}
      className="map"
      aria-label="Interactive route and weather map"
    />
  );
}
