import type { Route } from "../types";

const RISK_LEVELS = ["Low", "Moderate", "High", "Severe", "No travel"];

export function RouteDrawer({
  route,
  onClose,
}: {
  route: Route;
  onClose: () => void;
}) {
  return (
    <aside className="drawer" aria-label="Selected route checkpoints">
      <div className="drawer-head">
        <div>
          <span className="eyebrow">Route weather detail</span>
          <h2>Checkpoint outlook</h2>
        </div>
        <button className="close-button" onClick={onClose}>
          Close
        </button>
      </div>
      <div className="drawer-route-summary">
        <span>{Math.round(route.distance_mi)} mi route</span>
        <span>{Math.round(route.duration_seconds / 60)} min drive</span>
      </div>
      {route.checkpoints.map((checkpoint, index) => (
        <div key={index} className="checkpoint">
          <div className={`checkpoint-pin l${checkpoint.level}`}>
            {checkpoint.mile}
          </div>
          <div>
            <b className={`level l${checkpoint.level}`}>
              {RISK_LEVELS[checkpoint.level]}
            </b>
            <span className="checkpoint-time">
              {new Date(checkpoint.eta).toLocaleString([], {
                weekday: "short",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
            <p>
              Wind {checkpoint.wind_mph.toFixed(0)} mph · gusts{" "}
              {checkpoint.wind_gust_mph.toFixed(0)} · rain{" "}
              {checkpoint.rain_in_hr.toFixed(2)} · snow{" "}
              {checkpoint.snow_in_hr.toFixed(2)}
            </p>
            {checkpoint.load_escalated && (
              <small className="load-callout">Escalated by load</small>
            )}
          </div>
          <span className="driver-factor">{checkpoint.factor}</span>
        </div>
      ))}
    </aside>
  );
}
