"use client";

import { useEffect, useState } from "react";
import { getAdminStats } from "@/lib/api";

export default function AdminPage() {
  const [stats, setStats] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    getAdminStats().then((s) => setStats(s as Record<string, unknown>)).catch(() => undefined);
  }, []);

  return (
    <div className="pt-6">
      <h1 className="text-2xl font-bold tracking-tight">Admin</h1>
      <div className="card mt-4 overflow-hidden">
        <table className="w-full text-sm">
          <tbody>
            {stats ? (
              Object.entries(stats).map(([k, v]) => (
                <tr key={k} className="border-t border-zinc-200 first:border-0 dark:border-white/10">
                  <td className="px-4 py-2 font-mono text-xs text-zinc-500">{k}</td>
                  <td className="px-4 py-2 font-mono text-xs">{JSON.stringify(v)}</td>
                </tr>
              ))
            ) : (
              <tr><td className="px-4 py-6 text-sm text-zinc-500">Loading… (is the API running?)</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
