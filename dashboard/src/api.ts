const API_BASE = import.meta.env.VITE_API_URL || "";
const API_KEY = import.meta.env.VITE_API_KEY || "dev-api-key-change-me";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": API_KEY,
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status}: ${text}`);
  }
  return res.json();
}

export interface Analysis {
  investment_score: number | null;
  condition_score: number | null;
  summary: string | null;
}

export interface Listing {
  id: string;
  title: string;
  url: string;
  city: string | null;
  price: string | null;
  currency: string | null;
  area_sqm: string | null;
  analysis_status: string;
  latest_analysis: Analysis | null;
}

export interface ListingList {
  items: Listing[];
  total: number;
  page: number;
  page_size: number;
}

export function fetchListings(params: Record<string, string>): Promise<ListingList> {
  const qs = new URLSearchParams(params).toString();
  return request(`/api/v1/listings?${qs}`);
}

export function semanticSearch(q: string, city?: string): Promise<{ results: { listing: Listing; similarity: number }[] }> {
  const qs = new URLSearchParams({ q, ...(city ? { city } : {}) }).toString();
  return request(`/api/v1/search/semantic?${qs}`);
}

export function agentChat(message: string): Promise<{ reply: string; listings: Listing[] }> {
  return request("/api/v1/agent/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}
