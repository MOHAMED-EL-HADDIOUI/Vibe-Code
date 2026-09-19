import Link from "next/link";
import type { SearchResultItem } from "@/lib/types";
import { pct } from "@/lib/utils";

export function ScoreBreakdown({ item }: { item: SearchResultItem }) {
  const rows: [string, number][] = [
    ["Visual", item.visual_score],
    ["Layout", item.layout_score],
    ["Components", item.component_score],
    ["Semantic", item.semantic_score],
    ["Style", item.style_score],
    ["Code", item.code_score],
  ];
  return (
    <div className="card p-4" aria-label="Similarity breakdown">
      <h3 className="text-sm font-medium">Similarity</h3>
      <ul className="mt-3 space-y-2">
        {rows.map(([label, v]) => (
          <li key={label} className="flex items-center gap-3 text-sm">
            <span className="w-24 shrink-0 text-zinc-500">{label}</span>
            <span className="h-1.5 flex-1 overflow-hidden rounded bg-zinc-200 dark:bg-white/10" role="img" aria-label={`${label} ${pct(v)}`}>
              <span className="block h-full rounded bg-violet-500" style={{ width: `${Math.round(v * 100)}%` }} />
            </span>
            <span className="w-10 text-right font-mono text-xs">{pct(v)}</span>
          </li>
        ))}
      </ul>
      {item.why.length > 0 && (
        <div className="mt-4 border-t border-zinc-200 pt-3 dark:border-white/10">
          <h4 className="text-xs font-medium uppercase tracking-wide text-zinc-500">Why this matched</h4>
          <ul className="mt-2 space-y-1 text-sm">
            {item.why.map((w) => (
              <li key={w} className="flex gap-2">
                <span aria-hidden className="text-emerald-500">✓</span> {w}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export function CompareTray({
  items,
  onRemove,
  onClear,
}: {
  items: SearchResultItem[];
  onRemove: (id: string) => void;
  onClear: () => void;
}) {
  if (items.length === 0) return null;
  return (
    <section className="card sticky bottom-4 z-30 mt-6 p-4" aria-label={`Compare ${items.length} results`}>
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium">Compare {items.length} result{items.length > 1 ? "s" : ""}</h3>
        <button type="button" onClick={onClear} className="text-xs text-zinc-500 hover:underline">
          Clear
        </button>
      </div>
      <div className="mt-3 overflow-x-auto">
        <table className="w-full min-w-[560px] text-sm">
          <thead>
            <tr className="text-left text-xs text-zinc-500">
              <th className="p-2">Metric</th>
              {items.map((i) => (
                <th key={i.id} className="max-w-40 truncate p-2">
                  <Link href={`/inspect/${i.id}`} className="hover:underline">{i.title}</Link>
                  <button type="button" onClick={() => onRemove(i.id)} aria-label={`Remove ${i.title}`} className="ml-1 text-zinc-400 hover:text-red-500">×</button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(
              [
                ["Match", (i: SearchResultItem) => pct(i.match_score)],
                ["Layout", (i: SearchResultItem) => pct(i.layout_score)],
                ["Framework", (i: SearchResultItem) => i.framework],
                ["CSS", (i: SearchResultItem) => i.css],
                ["License", (i: SearchResultItem) => i.license],
                ["Stars", (i: SearchResultItem) => i.stars.toLocaleString()],
              ] as [string, (i: SearchResultItem) => string][]
            ).map(([label, fn]) => (
              <tr key={label} className="border-t border-zinc-200 dark:border-white/10">
                <td className="p-2 text-zinc-500">{label}</td>
                {items.map((i) => (
                  <td key={i.id} className="p-2 font-mono text-xs">{fn(i)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
