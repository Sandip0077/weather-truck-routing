import { useId, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { geocode } from "../api";
import type { Place } from "../types";

type PlaceInputProps = {
  label: string;
  value: Place | null;
  onChange: (place: Place) => void;
};

export function PlaceInput({ label, value, onChange }: PlaceInputProps) {
  const [query, setQuery] = useState(value?.label ?? "");
  const [isOpen, setIsOpen] = useState(false);
  const inputId = useId();
  const geocoding = useQuery({
    queryKey: ["geocode", query],
    queryFn: ({ signal }) => geocode(query, signal),
    enabled: query.length >= 2,
    staleTime: 60_000,
  });

  return (
    <div className="field place-field">
      <label htmlFor={inputId}>{label}</label>
      <input
        id={inputId}
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          setIsOpen(true);
        }}
        onFocus={() => setIsOpen(true)}
        placeholder="Search a US city or address"
        autoComplete="off"
      />
      {isOpen && geocoding.isError && (
        <p className="location-error" role="alert">
          {geocoding.error.message}
        </p>
      )}
      {isOpen && geocoding.data && (
        <div className="suggestions" role="listbox">
          {geocoding.data.results.map((place) => (
            <button
              type="button"
              key={place.label}
              role="option"
              onClick={() => {
                onChange(place);
                setQuery(place.label);
                setIsOpen(false);
              }}
            >
              {place.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
