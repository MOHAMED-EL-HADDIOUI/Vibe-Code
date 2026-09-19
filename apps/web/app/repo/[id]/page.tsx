"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function RepoPage() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<{ repository: { owner: string; name: string; stars: number; license: string; url: string }; files: { path: string }[] } | null>(null);

  useEffect(() => {
    fetch(`${BASE}/api/v1/repo/${id}`)
      .then((r) => r.json())
      .then(setData)
      .catch(() => undefined);
  }, [id]);

  if (!data) return <div className="card mt-6 h-64 animate-pulse" aria-label="Loading" />;
  const repo = data.repository;
  return (
    <div className="pt-6">
      <h1 className="font-mono text-2xl font-bold">{repo.owner}/{repo.name}</h1>
      <p className="mt-2 text-sm text-zinc-500">⭐ {repo.stars.toLocaleString()} · {repo.license}</p>
      <a href={repo.url} target="_blank" rel="noreferrer" className="btn-ghost mt-4">Open on GitHub</a>
      <h2 className="mt-6 text-sm font-medium">Matched files</h2>
      <ul className="card mt-2 divide-y divide-zinc-200 font-mono text-xs dark:divide-white/10">
        {data.files.map((f) => (
          <li key={f.path} className="px-4 py-2">{f.path}</li>
        ))}
        {data.files.length === 0 && <li className="px-4 py-2 text-zinc-500">No extracted files yet.</li>}
      </ul>
    </div>
  );
}
