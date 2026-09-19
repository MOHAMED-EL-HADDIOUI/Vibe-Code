"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function ComponentPage() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<{ component: { component_type: string; semantic_description: string }; page?: { id: string; title: string } } | null>(null);

  useEffect(() => {
    fetch(`${BASE}/api/v1/component/${id}`)
      .then((r) => r.json())
      .then(setData)
      .catch(() => undefined);
  }, [id]);

  if (!data) return <div className="card mt-6 h-64 animate-pulse" aria-label="Loading" />;
  return (
    <div className="pt-6">
      <nav aria-label="Breadcrumb" className="text-xs text-zinc-500">
        <Link href="/search" className="hover:underline">Search</Link> / component / <span>{data.component.component_type}</span>
      </nav>
      <h1 className="mt-2 text-2xl font-bold capitalize">{data.component.component_type.replace(/_/g, " ")}</h1>
      <p className="mt-2 text-sm text-zinc-500">{data.component.semantic_description}</p>
      {data.page && (
        <Link href={`/inspect/${data.page.id}`} className="btn-ghost mt-4">
          Open parent page — {data.page.title}
        </Link>
      )}
    </div>
  );
}
