import { describe, expect, it } from "vitest";
import { buildSearchUrl, pct, scoreTone } from "../utils";

describe("utils", () => {
  it("formats percentages", () => {
    expect(pct(0.947)).toBe("95%");
    expect(pct(0)).toBe("0%");
  });

  it("builds search urls", () => {
    expect(buildSearchUrl({ q: "dark dashboard" })).toBe("/search?q=dark+dashboard");
    expect(buildSearchUrl({})).toBe("/search");
  });

  it("picks score tones", () => {
    expect(scoreTone(0.95)).toContain("emerald");
    expect(scoreTone(0.2)).toContain("zinc");
  });
});
