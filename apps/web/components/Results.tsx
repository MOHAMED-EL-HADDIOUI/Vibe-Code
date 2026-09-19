"use client";

import type { SearchFilters, SearchResultItem, ViewMode } from "@/lib/types";
import { ResultCard } from "./ResultCard";

export function ResultGrid({
  results,
  view,
  compare,
  onToggleCompare,
  onSave,
}: {
  results: SearchResultItem[];
  view: ViewMode;
  compare: string[];
  onToggleCompare: (id: string) => void;
  onSave: (item: SearchResultItem) => void;
}) {
  if (results.length === 0) {
    return (
      <div role="status" className="card grid place-items-center p-12 text-center">
        <div>
          <h3 className="font-medium">No visually similar results</h3>
          <p className="mt-1 text-sm text-zinc-500">Try a different screenshot, loosen the filters, or describe the UI another way.</p>
        </div>
      </div>
    );
  }
  if (view === "list") {
    return (
      <ul className="space-y-3" role="list">
        {results.map((r) => (
          <li key={r.id}>
            <ResultCard item={r} selected={compare.includes(r.id)} onToggleCompare={onToggleCompare} onSave={onSave} />
          </li>
        ))}
      </ul>
    );
  }
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3" role="list">
      {results.map((r) => (
        <div key={r.id} role="listitem">
          <ResultCard item={r} selected={compare.includes(r.id)} onToggleCompare={onToggleCompare} onSave={onSave} />
        </div>
      ))}
    </div>
  );
}

const FRAMEWORKS = ["", "React", "Next.js", "Vue", "Svelte", "HTML"];
const CSS = ["", "Tailwind", "shadcn", "CSS", "MUI", "Chakra", "Bootstrap"];
const LICENSES = ["", "MIT", "Apache-2.0", "GPL-3.0", "BSD-3-Clause", "Unknown"];

export function Filters({
  filters,
  onChange,
}: {
  filters: SearchFilters;
  onChange: (f: SearchFilters) => void;
}) {
  const set = (k: keyof SearchFilters, v: string) =>
    onChange({ ...filters, [k]: v === "" ? undefined : v });
  return (
    <fieldset className="card flex flex-wrap items-end gap-3 p-4" aria-label="Search filters">
      <label className="text-xs">
        <span className="mb-1 block text-zinc-500">Framework</span>
        <select value={filters.framework || ""} onChange={(e) => set("framework", e.target.value)} className="input !w-32">
          {FRAMEWORKS.map((f) => (
            <option key={f} value={f}>{f || "Any"}</option>
          ))}
        </select>
      </label>
      <label className="text-xs">
        <span className="mb-1 block text-zinc-500">CSS</span>
        <select value={filters.css || ""} onChange={(e) => set("css", e.target.value)} className="input !w-32">
          {CSS.map((f) => (
            <option key={f} value={f}>{f || "Any"}</option>
          ))}
        </select>
      </label>
      <label className="text-xs">
        <span className="mb-1 block text-zinc-500">Component</span>
        <input value={filters.component || ""} onChange={(e) => set("component", e.target.value)} placeholder="sidebar" className="input !w-32" list="vs-components" />
      </label>
      <label className="text-xs">
        <span className="mb-1 block text-zinc-500">Style</span>
        <input value={filters.style || ""} onChange={(e) => set("style", e.target.value)} placeholder="minimal" className="input !w-32" list="vs-styles" />
      </label>
      <label className="text-xs">
        <span className="mb-1 block text-zinc-500">License</span>
        <select value={filters.license || ""} onChange={(e) => set("license", e.target.value)} className="input !w-36">
          {LICENSES.map((f) => (
            <option key={f} value={f}>{f || "Any"}</option>
          ))}
        </select>
      </label>
      <datalist id="vs-components">
        {["navbar","sidebar","hero","card","pricing_card","table","chart","login","modal","command_palette"].map((c) => (
          <option key={c} value={c} />
        ))}
      </datalist>
      <datalist id="vs-styles">
        {["minimal","glassmorphism","brutalist","dark","fintech","futuristic","editorial","enterprise"].map((c) => (
          <option key={c} value={c} />
        ))}
      </datalist>
    </fieldset>
  );
}

export function EmptyState({ title, hint }: { title: string; hint: string }) {
  return (
    <div role="status" className="card grid place-items-center p-12 text-center">
      <div>
        <h3 className="font-medium">{title}</h3>
        <p className="mt-1 text-sm text-zinc-500">{hint}</p>
      </div>
    </div>
  );
}
