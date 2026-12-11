import { AnimatePresence } from "framer-motion";
import { useCallback, useRef, useState } from "react";
import { useMutation } from "@tanstack/react-query";

import { analyze } from "./api";
import { ForecastTimeline } from "./components/ForecastTimeline";
import { PlaceInput } from "./components/PlaceInput";
import { RouteCard } from "./components/RouteCard";
import { RouteDrawer } from "./components/RouteDrawer";
import MapCanvas from "./MapCanvas";
import type { Analysis, Place, Route } from "./types";

type MapControls = {
  fit: (route: Route) => void;
  setHeatVisible: (visible: boolean) => void;
  setHour: (hour: number) => void;
};

function localDateTime() {
  const offset = new Date().getTimezoneOffset() * 60_000;
  return new Date(Date.now() - offset).toISOString().slice(0, 16);
}

export default function App() {
  const [origin, setOrigin] = useState<Place | null>(null);
  const [destination, setDestination] = useState<Place | null>(null);
  const [departure, setDeparture] = useState(localDateTime);
  const [loadWeight, setLoadWeight] = useState("30000");
  const [intervalMiles, setIntervalMiles] = useState("25");
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [selectedRouteId, setSelectedRouteId] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [locationError, setLocationError] = useState(false);
  const mapControls = useRef<MapControls>();
  const analysisRequest = useRef<AbortController>();
  const routeAnalysis = useMutation({
    mutationFn: ({
      payload,
      signal,
    }: {
      payload: object;
      signal: AbortSignal;
    }) => analyze(payload, signal),
    onSuccess: (routeAnalysisResult) => {
      setAnalysis(routeAnalysisResult);
      setSelectedRouteId(
        routeAnalysisResult.recommended_route_id ??
          routeAnalysisResult.routes[0]?.id ??
          null,
      );
    },
  });
  const selectRoute = useCallback(
    (routeId: string) => {
      setSelectedRouteId(routeId);
      const route = analysis?.routes.find((item) => item.id === routeId);
      if (route) mapControls.current?.fit(route);
    },
    [analysis],
  );

  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    if (!origin || !destination) {
      setLocationError(true);
      return;
    }
    setLocationError(false);
    analysisRequest.current?.abort();
    const controller = new AbortController();
    analysisRequest.current = controller;
    routeAnalysis.mutate({
      signal: controller.signal,
      payload: {
        origin,
        destination,
        departure_iso: new Date(departure).toISOString(),
        load_lb: Number(loadWeight),
        interval_mi: Number(intervalMiles),
      },
    });
  };

  const selectedRoute = analysis?.routes.find(
    (route) => route.id === selectedRouteId,
  );

  return (
    <main className="app">
      <MapCanvas
        analysis={analysis}
        selectedId={selectedRouteId}
        onSelect={selectRoute}
        bindControls={useCallback((controls) => {
          mapControls.current = controls;
        }, [])}
      />
      <div className="map-title">
        <span className="map-title-mark">WT</span>
        <span>
          <b>Weather routing</b>
          <small>Dispatch workspace</small>
        </span>
      </div>
      <section className="panel">
        <div className="panel-heading">
          <div>
            <span className="eyebrow">Plan a dispatch</span>
            <h1>Find the safest way through weather</h1>
          </div>
          <span className="live-chip">
            <i />
            Live forecast
          </span>
        </div>
        <form className="form-grid" onSubmit={submit}>
          <div className="trip-section">
            <span className="section-label">Trip</span>
            <PlaceInput label="Origin" value={origin} onChange={setOrigin} />
            <PlaceInput
              label="Destination"
              value={destination}
              onChange={setDestination}
            />
          </div>
          <div className="trip-section">
            <span className="section-label">Truck & timing</span>
            <div className="split">
              <label className="field">
                <span>Departure</span>
                <input
                  type="datetime-local"
                  value={departure}
                  onChange={(event) => setDeparture(event.target.value)}
                  required
                />
              </label>
              <label className="field">
                <span>Load weight</span>
                <div className="input-suffix">
                  <input
                    type="number"
                    min="0"
                    max="120000"
                    value={loadWeight}
                    onChange={(event) => setLoadWeight(event.target.value)}
                    required
                  />
                  <b>lb</b>
                </div>
              </label>
            </div>
            <label className="field">
              <span>Weather sampling</span>
              <select
                value={intervalMiles}
                onChange={(event) => setIntervalMiles(event.target.value)}
              >
                <option value="10">Every 10 miles</option>
                <option value="25">Every 25 miles</option>
                <option value="50">Every 50 miles</option>
              </select>
            </label>
          </div>
          <button className="analyze" disabled={routeAnalysis.isPending}>
            {routeAnalysis.isPending
              ? "Checking route conditions…"
              : "Compare safe routes"}
          </button>
        </form>
        {locationError && (
          <p className="state error">
            Choose an origin and destination from the location results.
          </p>
        )}
        {!analysis && !routeAnalysis.isPending && (
          <div className="empty-state">
            <b>Three routes. One clear recommendation.</b>
            <span>
              Weather is sampled at your truck’s ETA for every checkpoint.
            </span>
          </div>
        )}
        {routeAnalysis.isPending && (
          <div className="loading-state">
            <i />
            <span>Routing, timing checkpoints, and reading the forecast…</span>
          </div>
        )}
        {routeAnalysis.isError && (
          <p className="state error">{routeAnalysis.error.message}</p>
        )}
        <AnimatePresence>
          {analysis && (
            <div className="cards">
              <div className="results-heading">
                <span className="section-label">Route comparison</span>
                <button type="button" onClick={() => setIsDrawerOpen(true)}>
                  View checkpoints
                </button>
              </div>
              {analysis.all_routes_blocked && (
                <p className="blocked-message">
                  No safe route is available for this departure. Consider
                  delaying.
                </p>
              )}
              {analysis.routes.map((route, index) => (
                <RouteCard
                  key={route.id}
                  route={route}
                  index={index}
                  isSelected={selectedRouteId === route.id}
                  isRecommended={route.id === analysis.recommended_route_id}
                  reason={analysis.reasons[0]}
                  onSelect={() => selectRoute(route.id)}
                />
              ))}
            </div>
          )}
        </AnimatePresence>
      </section>
      {analysis && (
        <ForecastTimeline
          departure={departure}
          onHourChange={(hour) => mapControls.current?.setHour(hour)}
          onHeatmapVisibilityChange={(visible) =>
            mapControls.current?.setHeatVisible(visible)
          }
        />
      )}
      {selectedRoute && (
        <button className="detail-fab" onClick={() => setIsDrawerOpen(true)}>
          Route detail
        </button>
      )}
      {selectedRoute && isDrawerOpen && (
        <RouteDrawer
          route={selectedRoute}
          onClose={() => setIsDrawerOpen(false)}
        />
      )}
    </main>
  );
}
