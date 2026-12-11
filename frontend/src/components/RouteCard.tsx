import { motion } from "framer-motion";

import type { Checkpoint, Route } from "../types";

const ROUTE_LETTERS = ["A", "B", "C"];
const RISK_COLORS = ["#2E9E6B", "#E3B023", "#EE8A1F", "#D63B3B", "#4A1230"];
const RISK_LEVELS = ["Low", "Moderate", "High", "Severe", "No travel"];

type RouteCardProps = {
  route: Route;
  index: number;
  isRecommended: boolean;
  isSelected: boolean;
  reason: string;
  onSelect: () => void;
};

function worstCheckpoint(route: Route): Checkpoint {
  return route.checkpoints.reduce(
    (worst, checkpoint) =>
      checkpoint.level > worst.level ? checkpoint : worst,
    route.checkpoints[0],
  );
}

function RiskBar({ route }: { route: Route }) {
  const values = Object.values(route.metrics.miles_by_level);
  const totalMiles = values.reduce((sum, miles) => sum + miles, 0) || 1;

  return (
    <div className="risk-wrap">
      <div className="riskbar" aria-label="Mileage by weather risk level">
        {values.map((miles, index) => (
          <i
            key={index}
            style={{
              width: `${(miles / totalMiles) * 100}%`,
              background: RISK_COLORS[index],
            }}
          />
        ))}
      </div>
      <div className="risk-key">
        <span>
          <i style={{ background: RISK_COLORS[0] }} />
          Low
        </span>
        <span>
          <i style={{ background: RISK_COLORS[2] }} />
          High
        </span>
        <span>
          <i style={{ background: RISK_COLORS[3] }} />
          Severe
        </span>
      </div>
    </div>
  );
}

export function RouteCard({
  route,
  index,
  isRecommended,
  isSelected,
  reason,
  onSelect,
}: RouteCardProps) {
  const worst = worstCheckpoint(route);
  const isBlocked = route.metrics.no_travel_miles > 0;
  const label = ROUTE_LETTERS[index];

  return (
    <motion.button
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.08 }}
      className={`route-card ${isSelected ? "selected" : ""} ${isRecommended ? "recommended" : ""}`}
      onMouseEnter={onSelect}
      onFocus={onSelect}
      onClick={onSelect}
    >
      <div className="route-head">
        <span className="route-name">
          <b>{label}</b> Route {label}
        </span>
        {isRecommended ? (
          <span className="recommended-tag">Recommended</span>
        ) : isBlocked ? (
          <span className="blocked-tag">Blocked</span>
        ) : (
          <span className="quiet-tag">Alternative</span>
        )}
      </div>
      <div className="route-metrics">
        <div>
          <span>Drive time</span>
          <strong>{Math.round(route.duration_seconds / 60)} min</strong>
        </div>
        <div>
          <span>Distance</span>
          <strong>{Math.round(route.distance_mi)} mi</strong>
        </div>
        <div>
          <span>Arrival</span>
          <strong>
            {new Date(route.arrival_eta).toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </strong>
        </div>
      </div>
      <RiskBar route={route} />
      <div className="weather-signal">
        <span className={`risk-dot l${worst.level}`} aria-hidden="true" />
        <div>
          <small>Worst checkpoint · {worst.mile} mi</small>
          <strong>
            {RISK_LEVELS[worst.level]} — wind {worst.wind_mph.toFixed(0)} mph,
            rain {worst.rain_in_hr.toFixed(2)} in/hr
          </strong>
        </div>
      </div>
      <p className="reason">
        {isRecommended
          ? reason
          : `${route.metrics.severe_miles} severe mi · ${route.metrics.high_miles} high-risk mi · Avg. risk ${route.metrics.avg_risk}`}
      </p>
    </motion.button>
  );
}
