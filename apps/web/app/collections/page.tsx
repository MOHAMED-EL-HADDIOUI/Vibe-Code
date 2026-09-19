"use client";

import { useEffect, useState } from "react";
import { loadCollections } from "@/lib/utils";

export default function CollectionsPage() {
  const [cols, setCols] = useState<{ id: string; name: string; items: { refId: string; title: string }[] }[]>([]);

  useEffect(() => {
    setCols(loadCollections());
  }, []);

  return (
    <div className="pt-6">
      <h1 className="text-2xl font-bold tracking-tight">Collections</h1>
      <p className="mt-1 text-sm text-zinc-500">Save interfaces, components, repositories, and searches. Press ♡ on any result to add it here.</p>
      {cols.length === 0 ? (
        <div role="status" className="card mt-4 grid place-items-center p-12 text-center">
          <div>
            <h3 className="font-medium">No collections yet</h3>
            <p className="mt-1 text-sm text-zinc-500">Example: “My SaaS inspiration”, “Dashboard ideas”, “Landing pages”.</p>
          </div>
        </div>
      ) : (
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {cols.map((c) => (
            <section key={c.id} className="card p-4" aria-label={c.name}>
              <h2 className="font-medium">{c.name}</h2>
              <ul className="mt-2 space-y-1 text-sm">
                {c.items.map((i) => (
                  <li key={i.refId}>
                    <a href={`/inspect/${i.refId}`} className="hover:underline">{i.title}</a>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
