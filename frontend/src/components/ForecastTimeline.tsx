import { useCallback, useEffect, useRef, useState } from "react";

type ForecastTimelineProps = {
  departure: string;
  onHourChange: (hour: number) => void;
  onHeatmapVisibilityChange: (visible: boolean) => void;
};

export function ForecastTimeline({
  departure,
  onHourChange,
  onHeatmapVisibilityChange,
}: ForecastTimelineProps) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [isHeatmapVisible, setIsHeatmapVisible] = useState(true);
  const slider = useRef<HTMLInputElement>(null);
  const timeLabel = useRef<HTMLOutputElement>(null);
  const hourLabel = useRef<HTMLOutputElement>(null);

  const setForecastHour = useCallback(
    (hour: number) => {
      const date = new Date(new Date(departure).getTime() + hour * 3_600_000);
      if (timeLabel.current)
        timeLabel.current.value = date.toLocaleString([], {
          weekday: "short",
          hour: "2-digit",
          minute: "2-digit",
        });
      if (hourLabel.current) hourLabel.current.value = `+${hour}h`;
      onHourChange(hour);
    },
    [departure, onHourChange],
  );

  useEffect(() => {
    if (!isPlaying) return;
    const timer = window.setInterval(() => {
      const nextHour = (Number(slider.current?.value ?? 0) + 1) % 49;
      if (slider.current) slider.current.value = String(nextHour);
      setForecastHour(nextHour);
    }, 900);
    return () => window.clearInterval(timer);
  }, [isPlaying, setForecastHour]);

  return (
    <section className="forecast-panel" aria-label="Corridor forecast controls">
      <div className="forecast-copy">
        <span className="eyebrow">Corridor weather forecast</span>
        <strong>Preview risk conditions around the route</strong>
        <small>
          Changes the heatmap only — route departure and checkpoint ETAs stay
          fixed.
        </small>
      </div>
      <div className="forecast-controls">
        <button
          className="play-button"
          type="button"
          onClick={() => setIsPlaying(!isPlaying)}
        >
          {isPlaying ? "Pause" : "Play"}
        </button>
        <div className="forecast-slider">
          <div>
            <output ref={timeLabel}>Now</output>
            <output ref={hourLabel} className="mono">
              +0h
            </output>
          </div>
          <input
            ref={slider}
            type="range"
            min="0"
            max="48"
            defaultValue="0"
            aria-label="Forecast hour from 0 to 48"
            onInput={(event) =>
              setForecastHour(Number(event.currentTarget.value))
            }
          />
        </div>
        <button
          className={`heat-toggle ${isHeatmapVisible ? "on" : ""}`}
          type="button"
          aria-pressed={isHeatmapVisible}
          onClick={() => {
            const visible = !isHeatmapVisible;
            setIsHeatmapVisible(visible);
            onHeatmapVisibilityChange(visible);
          }}
        >
          <i />
          Heatmap
        </button>
      </div>
    </section>
  );
}
