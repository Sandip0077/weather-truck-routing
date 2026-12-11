export type Level = 0 | 1 | 2 | 3 | 4;
export type Place = { label: string; longitude: number; latitude: number };
export type Checkpoint = {
  mile: number;
  coordinates: [number, number];
  eta: string;
  wind_mph: number;
  wind_gust_mph: number;
  rain_in_hr: number;
  snow_in_hr: number;
  level: Level;
  factor: string;
  load_escalated: boolean;
};
export type Route = {
  id: string;
  geometry: [number, number][];
  distance_mi: number;
  duration_seconds: number;
  arrival_eta: string;
  checkpoints: Checkpoint[];
  metrics: {
    miles_by_level: Record<
      "low" | "moderate" | "high" | "severe" | "no_travel",
      number
    >;
    no_travel_miles: number;
    severe_miles: number;
    high_miles: number;
    avg_risk: number;
  };
};
export type Analysis = {
  routes: Route[];
  recommended_route_id: string | null;
  reasons: string[];
  all_routes_blocked: boolean;
  heatmap: GeoJSON.FeatureCollection;
};
