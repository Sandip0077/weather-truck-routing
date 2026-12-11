import type { Analysis, Place } from "./types";

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");

const request = async <T>(path: string, options?: RequestInit): Promise<T> => {
  let response: Response;
  try {
    response = await fetch(`${apiBaseUrl}${path}`, options);
  } catch {
    throw new Error(
      "Cannot reach the routing API. Check the deployed API URL and CORS settings.",
    );
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error?.message ?? "Request failed");
  return body as T;
};
export const geocode = (q: string, signal?: AbortSignal) =>
  request<{ results: Place[] }>(`/api/geocode?q=${encodeURIComponent(q)}`, {
    signal,
  });
export const analyze = (payload: object, signal?: AbortSignal) =>
  request<Analysis>("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    signal,
  });
