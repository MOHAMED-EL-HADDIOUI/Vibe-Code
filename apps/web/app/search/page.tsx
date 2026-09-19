"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useMemo, useState } from "react";
import { CompareTray } from "@/components/Scores";
import { EmptyState, Filters, ResultGrid } from "@/components/Results";
import { UploadDropzone } from "@/components/UploadDropzone";
import { ApiError, cleanFilters, getResults, searchHybrid, searchImage, searchText, searchUrl } from "@/lib/api";
import type { SearchFilters, SearchResponse, SearchResultItem, SearchTab, ViewMode } from "@/lib/types";
import { saveToCollection } from "@/lib/utils";

const TABS: { id: SearchTab; label: string }[] = [
  { id: "visual", label: "Visual" },
  { id: "code", label: "Code" },
  { id: "components", label: "Components" },
  { id: "websites", label: "Websites" },
  { id: "repositories", label: "Repositories" },
];

function SearchInner() {
  const params = useSearchParams();
  const router = useRouter();
  const [tab, setTab] = useState<SearchTab>("visual");
  const [q, setQ] = useState(params.get("q") || "");
  const [url, setUrl] = useState(params.get("url") || "");
  const [file, setFile] = useState<File | null>(null);
  const [filters, setFilters] = useState<SearchFilters>({});
  const [view, setView] = useState<ViewMode>("grid");
  const [sort, setSort] = useState("visual");
  const [data, setData] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [compare, setCompare] = useState<string[]>([]);

  const run = useCallback(
    async (next?: { q?: string; url?: string }) => {
      const query = next?.q ?? q;
      const u = next?.url ?? url;
      setLoading(true);
      setError(null);
      try {
        let res: SearchResponse;
        if (file) {
          res = query ? await searchHybrid(file, query) : await searchImage(file);
        } else if (u && !query) {
          res = await searchUrl(u);
        } else if (query) {
          res = await searchText(query, cleanFilters(filters));
        } else {
          setError("Type a query, upload a screenshot, or paste a URL.");
          setLoading(false);
          return;
        }
        setData(res);
      } catch (e) {
        setError(e instanceof ApiError ? e.message : "Search failed.");
      } finally {
        setLoading(false);
      }
    },
    [file, filters, q, url],
  );

  // Restore last homepage search; auto-run ?q= links and ?queryId= (extension) links.
  useEffect(() => {
    try {
      const last = sessionStorage.getItem("vs:last");
      if (last && !data) setData(JSON.parse(last) as SearchResponse);
    } catch {
      /* noop */
    }
    const initial = params.get("q");
    const cachedId = params.get("queryId");
    if (cachedId && !data && !loading) {
      setLoading(true);
      getResults(cachedId)
        .then((res) => setData(res))
        .catch((e) => setError(e instanceof ApiError ? e.message : "Search failed."))
        .finally(() => setLoading(false));
    } else if (initial && !data && !loading) run({ q: initial });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const results = useMemo(() => {
    let list = [...(data?.results || [])];
    if (sort === "popular") list.sort((a, b) => b.stars - a.stars);
    else if (sort === "code") list.sort((a, b) => b.code_score - a.code_score);
    else if (sort === "oss") list = list.filter((r) => ["MIT", "Apache-2.0", "BSD-3-Clause"].includes(r.license));
    if (filters.framework) list = list.filter((r) => r.framework === filters.framework);
    if (filters.css) list = list.filter((r) => r.css === filters.css);
    if (filters.license) list = list.filter((r) => r.license === filters.license);
    if (tab === "repositories") list = list.filter((r) => r.repository_url);
    if (tab === "code") list = list.filter((r) => r.code_score > 0);
    return list;
  }, [data, filters, sort, tab]);

  const toggleCompare = (id: string) =>
    setCompare((c) => (c.includes(id) ? c.filter((x) => x !== id) : [...c.slice(-2), id].slice(-3)));

  const onSave = (item: SearchResultItem) => {
    saveToCollection("My SaaS inspiration", { id: item.id, refId: item.id, title: item.title, kind: "interface" });
    router.refresh();
  };

  return (
    <div className="pt-6">
      <div className="card p-4" aria-label="Search controls">
        <div className="flex flex-wrap gap-1 text-sm" role="tablist" aria-label="Search modes">
          {TABS.map((t) => (
            <button key={t.id} role="tab" aria-selected={tab === t.id} onClick={() => setTab(t.id)} className={`rounded-lg px-3 py-1.5 ${tab === t.id ? "bg-zinc-200 dark:bg-white/10" : "text-zinc-500"}`}>
              {t.label}
            </button>
          ))}
        </div>
        <div className="mt-3 grid gap-3 lg:grid-cols-[1fr_220px]">
          <div className="flex gap-2">
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") run();
              }}
              placeholder="dark analytics dashboard with glass cards"
              className="input"
              aria-label="Search query"
            />
            <input
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") run();
              }}
              placeholder="https://…"
              inputMode="url"
              className="input !w-52"
              aria-label="Optional URL"
            />
            <button type="button" onClick={() => run()} disabled={loading} className="btn-primary shrink-0">
              {loading ? "…" : "Search"}
            </button>
          </div>
          <UploadDropzone file={file} onFile={setFile} compact />
        </div>
      </div>

      <div className="mt-4">
        <Filters filters={filters} onChange={setFilters} />
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-2 text-sm">
        <div role="tablist" aria-label="Result view" className="flex gap-1">
          {(["grid", "list", "compare"] as ViewMode[]).map((v) => (
            <button key={v} role="tab" aria-selected={view === v} onClick={() => setView(v)} className={`rounded-md px-3 py-1 capitalize ${view === v ? "bg-zinc-200 dark:bg-white/10" : "text-zinc-500"}`}>
              {v}
            </button>
          ))}
        </div>
        <label className="ml-auto flex items-center gap-2 text-xs text-zinc-500">
          Rank by
          <select value={sort} onChange={(e) => setSort(e.target.value)} className="input !w-44 !py-1">
            <option value="visual">Most visually similar</option>
            <option value="code">Best code match</option>
            <option value="popular">Most popular</option>
            <option value="oss">Best open-source</option>
          </select>
        </label>
      </div>

      {data?.analysis && (
        <p className="mt-3 text-xs text-zinc-500" role="status">
          Detected: {data.analysis.page_type} · {data.analysis.layout.structure} ·{" "}
          {data.analysis.components.slice(0, 4).map((c) => c.type).join(", ")}
          {typeof data.debug === "object" && data.debug && "latency_ms" in (data.debug as object)
            ? ` · ${(data.debug as { latency_ms: number }).latency_ms} ms`
            : ""}
        </p>
      )}

      <div className="mt-4">
        {error ? (
          <EmptyState title="Search failed" hint={error} />
        ) : loading ? (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3" aria-busy="true" aria-label="Loading results">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="card h-64 animate-pulse" />
            ))}
          </div>
        ) : !data ? (
          <EmptyState title="Search interfaces" hint="Describe a UI above, or run an example from the homepage." />
        ) : view === "compare" ? (
          <CompareTray items={results.filter((r) => compare.includes(r.id))} onRemove={toggleCompare} onClear={() => setCompare([])} />
        ) : (
          <>
            <ResultGrid results={results} view={view} compare={compare} onToggleCompare={toggleCompare} onSave={onSave} />
            <CompareTray items={results.filter((r) => compare.includes(r.id))} onRemove={toggleCompare} onClear={() => setCompare([])} />
          </>
        )}
      </div>
    </div>
  );
}

export default function SearchPage() {
  return (
    <Suspense>
      <SearchInner />
    </Suspense>
  );
}
