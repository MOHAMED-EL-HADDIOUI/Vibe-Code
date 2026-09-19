// Typed API client — single place that talks to the backend.
import type { SearchFilters, SearchResponse } from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const msg =
      (body as { error?: { message?: string } }).error?.message ||
      `Request failed (${res.status})`;
    throw new ApiError(msg, res.status);
  }
  return res.json() as Promise<T>;
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export async function searchText(query: string, filters: SearchFilters = {}, topK = 20, signal?: AbortSignal): Promise<SearchResponse> {
  const res = await fetch(`${BASE}/api/v1/search/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, filters: cleanFilters(filters), top_k: topK }),
    signal,
  });
  return handle<SearchResponse>(res);
}

export async function searchImage(file: File, text = "", topK = 20, signal?: AbortSignal): Promise<SearchResponse> {
  const form = new FormData();
  form.append("file", file);
  form.append("text", text);
  form.append("top_k", String(topK));
  const res = await fetch(`${BASE}/api/v1/search/image`, { method: "POST", body: form, signal });
  return handle<SearchResponse>(res);
}

export async function searchUrl(url: string, topK = 20): Promise<SearchResponse> {
  const res = await fetch(`${BASE}/api/v1/search/url`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, top_k: topK }),
  });
  return handle<SearchResponse>(res);
}

export async function searchHybrid(file: File | null, text: string, topK = 20): Promise<SearchResponse> {
  const form = new FormData();
  if (file) form.append("file", file);
  form.append("text", text);
  form.append("top_k", String(topK));
  const res = await fetch(`${BASE}/api/v1/search/hybrid`, { method: "POST", body: form });
  return handle<SearchResponse>(res);
}

export function cleanFilters(f: SearchFilters): SearchFilters {
  return Object.fromEntries(
    Object.entries(f).filter(([, v]) => v !== undefined && v !== "" && v !== null),
  ) as SearchFilters;
}

export async function getInspect(id: string) {
  return handle(await fetch(`${BASE}/api/v1/inspect/${encodeURIComponent(id)}`));
}

export async function getResults(queryId: string): Promise<SearchResponse> {
  return handle<SearchResponse>(
    await fetch(`${BASE}/api/v1/results/${encodeURIComponent(queryId)}`),
  );
}

export async function getCode(id: string) {
  return handle(await fetch(`${BASE}/api/v1/code/${encodeURIComponent(id)}`));
}

export async function postFeedback(queryId: string, candidateId: string, patch: Record<string, unknown>) {
  return handle(
    await fetch(`${BASE}/api/v1/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query_id: queryId, candidate_id: candidateId, ...patch }),
    }),
  );
}

export async function postGenerate(analysis: unknown, framework = "nextjs") {
  return handle(
    await fetch(`${BASE}/api/v1/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ analysis, framework }),
    }),
  );
}

export async function getAdminStats() {
  return handle(await fetch(`${BASE}/api/v1/admin/stats`));
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${BASE}/healthz`, { cache: "no-store" });
    return res.ok;
  } catch {
    return false;
  }
}
