export function pct(score: number): string {
  return `${Math.round(score * 100)}%`;
}

export function timeAgo(iso: string): string {
  return iso;
}

export function buildSearchUrl(params: {
  q?: string;
  mode?: string;
  framework?: string;
  css?: string;
  component?: string;
  style?: string;
  license?: string;
}): string {
  const sp = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v) sp.set(k, v);
  }
  const s = sp.toString();
  return s ? `/search?${s}` : "/search";
}

export function scoreTone(score: number): string {
  if (score >= 0.9) return "text-emerald-500";
  if (score >= 0.75) return "text-teal-400";
  if (score >= 0.55) return "text-amber-400";
  return "text-zinc-400";
}

/** localStorage-backed collections (synced with backend when available). */
export interface SavedItem {
  id: string;
  refId: string;
  title: string;
  kind: string;
}

const KEY = "vibesearch:collections";

export function loadCollections(): { id: string; name: string; items: SavedItem[] }[] {
  if (typeof window === "undefined") return [];
  try {
    return JSON.parse(localStorage.getItem(KEY) || "[]");
  } catch {
    return [];
  }
}

export function saveToCollection(collectionName: string, item: SavedItem): void {
  const cols = loadCollections();
  let col = cols.find((c) => c.name === collectionName);
  if (!col) {
    col = { id: `col_${Date.now()}`, name: collectionName, items: [] };
    cols.push(col);
  }
  if (!col.items.some((i) => i.refId === item.refId)) col.items.push(item);
  localStorage.setItem(KEY, JSON.stringify(cols));
}
