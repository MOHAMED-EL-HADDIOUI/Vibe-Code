"use client";

import { useEffect, useState } from "react";
import { getAdminStats } from "@/lib/api";

export default function DashboardPage() {
  const [stats, setStats] = useState<Record<string, number | object> | null>(null);

  useEffect(() => {
    getAdminStats()
      .then((s) => setStats(s as Record<string, number | object>))
      .catch(() => undefined);
  }, []);

  const cards: [string, string][] = [
    ["indexed_pages", "Indexed pages"],
    ["indexed_components", "Indexed components"],
    ["repositories", "Repositories"],
    ["search_volume", "Searches"],
    ["feedback_events", "Feedback events"],
    ["embedding_count", "Embeddings"],
  ];

  return (
    <div className="pt-6">
      <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
      <p className="mt-1 text-sm text-zinc-500">Index health and product metrics.</p>
      <div className="mt-4 grid grid-cols-2 gap-4 lg:grid-cols-3">
        {cards.map(([key, label]) => (
          <div key={key} className="card p-4">
            <div className="text-xs text-zinc-500">{label}</div>
            <div className="mt-1 font-mono text-2xl font-semibold">
              {stats ? Number(stats[key] ?? 0).toLocaleString() : "—"}
            </div>
          </div>
        ))}
      </div>
      <p className="mt-4 text-sm">
        <a href="/admin" className="text-violet-500 hover:underline">Open admin →</a>
      </p>
    </div>
  );
}
