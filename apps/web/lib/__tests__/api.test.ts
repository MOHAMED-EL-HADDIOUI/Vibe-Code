import { afterEach, describe, expect, it, vi } from "vitest";
import {
  ApiError,
  checkHealth,
  cleanFilters,
  getCode,
  getInspect,
  getResults,
  postFeedback,
  searchImage,
  searchText,
} from "../api";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function jsonResponse(body: unknown, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

type FetchMock = ReturnType<typeof vi.fn>;

function firstCall(fetch: FetchMock): [string, RequestInit] {
  return fetch.mock.calls[0] as unknown as [string, RequestInit];
}

describe("cleanFilters", () => {
  it("drops empty values, keeps meaningful ones", () => {
    expect(
      cleanFilters({ framework: "Next.js", css: "", minStars: 0, component: undefined }),
    ).toEqual({ framework: "Next.js", minStars: 0 });
  });
});

describe("searchText", () => {
  it("posts query + cleaned filters and returns the response", async () => {
    const payload = { query_id: "q1", mode: "text", results: [] };
    const fetch = vi.fn(async () => jsonResponse(payload));
    vi.stubGlobal("fetch", fetch);
    const out = await searchText("dark dashboard", { framework: "Next.js", css: "" }, 5);
    expect(out).toEqual(payload);
    expect(fetch).toHaveBeenCalledOnce();
    const [url, init] = firstCall(fetch);
    expect(url).toBe(`${BASE}/api/v1/search/text`);
    expect(JSON.parse(init.body as string)).toEqual({
      query: "dark dashboard",
      filters: { framework: "Next.js" },
      top_k: 5,
    });
  });

  it("throws ApiError with the backend message on failure", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => jsonResponse({ error: { message: "bad query" } }, 422)),
    );
    const err = await searchText("x").catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect((err as ApiError).message).toBe("bad query");
    expect((err as ApiError).status).toBe(422);
  });

  it("falls back to a generic message when the body has none", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => jsonResponse({}, 500)));
    const err = await searchText("x").catch((e) => e);
    expect((err as ApiError).message).toBe("Request failed (500)");
  });
});

describe("searchImage", () => {
  it("sends multipart form with file, text and top_k", async () => {
    const fetch = vi.fn(async () => jsonResponse({ results: [] }));
    vi.stubGlobal("fetch", fetch);
    const file = new File(["bytes"], "shot.png", { type: "image/png" });
    await searchImage(file, "dashboard", 7);
    const [url, init] = firstCall(fetch);
    expect(url).toBe(`${BASE}/api/v1/search/image`);
    const form = init.body as FormData;
    expect(form.get("text")).toBe("dashboard");
    expect(form.get("top_k")).toBe("7");
    expect((form.get("file") as File).name).toBe("shot.png");
  });
});

describe("resource helpers", () => {
  it("encodes inspect/code ids", async () => {
    const fetch = vi.fn(async () => jsonResponse({}));
    vi.stubGlobal("fetch", fetch);
    await getInspect("ui/ 1");
    await getCode("ui/ 1");
    expect(firstCall(fetch)[0]).toBe(`${BASE}/api/v1/inspect/ui%2F%201`);
    expect((fetch.mock.calls[1] as unknown as [string])[0]).toBe(`${BASE}/api/v1/code/ui%2F%201`);
  });

  it("merges feedback patch into the body", async () => {
    const fetch = vi.fn(async () => jsonResponse({ ok: true }));
    vi.stubGlobal("fetch", fetch);
    await postFeedback("q1", "ui_1", { clicked: true });
    const [, init] = firstCall(fetch);
    expect(JSON.parse(init.body as string)).toEqual({
      query_id: "q1",
      candidate_id: "ui_1",
      clicked: true,
    });
  });

  it("fetches cached extension results by query id", async () => {
    const payload = { query_id: "q9", mode: "image", results: [] };
    const fetch = vi.fn(async () => jsonResponse(payload));
    vi.stubGlobal("fetch", fetch);
    await expect(getResults("q 9")).resolves.toEqual(payload);
    expect(firstCall(fetch)[0]).toBe(`${BASE}/api/v1/results/q%209`);
  });
});

describe("checkHealth", () => {
  it("returns res.ok and never throws", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true }) as Response));
    await expect(checkHealth()).resolves.toBe(true);
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false }) as Response));
    await expect(checkHealth()).resolves.toBe(false);
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => {
        throw new Error("down");
      }),
    );
    await expect(checkHealth()).resolves.toBe(false);
  });
});
