import type { Analysis, Place } from "./types";
const request = <T>(url: string, options?: RequestInit): Promise<T> =>
  fetch(url, options).then(async (r) => {
    const body = await r.json();
    if (!r.ok) throw new Error(body.error?.message ?? "Request failed");
    return body;
  });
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
