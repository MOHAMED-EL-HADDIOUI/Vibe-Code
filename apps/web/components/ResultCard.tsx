import Link from "next/link";
import type { SearchResultItem } from "@/lib/types";
import { pct, scoreTone } from "@/lib/utils";

export function ResultCard({
  item,
  selected,
  onToggleCompare,
  onSave,
}: {
  item: SearchResultItem;
  selected?: boolean;
  onToggleCompare?: (id: string) => void;
  onSave?: (item: SearchResultItem) => void;
}) {
  return (
    <article className={`card group overflow-hidden transition ${selected ? "ring-2 ring-violet-500" : "hover:border-zinc-400 dark:hover:border-white/25"}`} aria-label={item.title}>
      <Link href={`/inspect/${item.id}`} className="block" aria-label={`Inspect ${item.title}`}>
        <div className="grid h-40 place-items-center overflow-hidden bg-zinc-100 dark:bg-ink-800" aria-hidden>
          <PreviewGlyph title={item.title} />
        </div>
      </Link>
      <div className="space-y-2 p-4">
        <div className="flex items-start justify-between gap-2">
          <Link href={`/inspect/${item.id}`} className="font-medium leading-tight hover:underline">
            {item.title}
          </Link>
          <span className={`shrink-0 font-mono text-sm font-semibold ${scoreTone(item.match_score)}`} title="Visual match">
            {pct(item.match_score)}
          </span>
        </div>
        <div className="text-xs text-zinc-500 dark:text-zinc-400">
          {item.framework} · {item.css} · {item.source}
          {item.stars > 0 && <> · ⭐ {item.stars.toLocaleString()}</>}
        </div>
        <div className="flex flex-wrap gap-1">
          <span className="chip">{item.license}</span>
          <span className="chip">{pct(item.visual_score)} visual</span>
        </div>
        <div className="flex gap-2 pt-1">
          <Link href={`/inspect/${item.id}`} className="btn-ghost !px-3 !py-1.5 !text-xs">
            Preview
          </Link>
          <Link href={`/inspect/${item.id}?tab=code`} className="btn-ghost !px-3 !py-1.5 !text-xs">
            Code
          </Link>
          {item.repository_url && (
            <a href={item.repository_url} target="_blank" rel="noreferrer" className="btn-ghost !px-3 !py-1.5 !text-xs">
              Source
            </a>
          )}
          <div className="ml-auto flex gap-1">
            {onToggleCompare && (
              <button type="button" onClick={() => onToggleCompare(item.id)} aria-pressed={!!selected} aria-label={selected ? `Remove ${item.title} from compare` : `Add ${item.title} to compare`} className="btn-ghost !px-2 !py-1.5 !text-xs">
                {selected ? "✓" : "+"}
              </button>
            )}
            {onSave && (
              <button type="button" onClick={() => onSave(item)} aria-label={`Save ${item.title}`} className="btn-ghost !px-2 !py-1.5 !text-xs">
                ♡
              </button>
            )}
          </div>
        </div>
      </div>
    </article>
  );
}

/** Deterministic abstract preview derived from the title (no external images). */
export function PreviewGlyph({ title }: { title: string }) {
  let h = 0;
  for (const c of title) h = (h * 31 + c.charCodeAt(0)) % 360;
  const dark = h % 3 !== 0;
  return (
    <svg width="100%" height="100%" viewBox="0 0 320 160" role="img" aria-label={`${title} preview`}>
      <rect width="320" height="160" fill={dark ? "#17171D" : "#F4F4F5"} />
      <rect x="0" y="0" width="52" height="160" fill={dark ? "#232329" : "#E4E4E7"} />
      <rect x="0" y="0" width="320" height="22" fill={dark ? "#0B0B0F" : "#FFFFFF"} />
      <circle cx="14" cy="11" r="3" fill={dark ? "#3F3F46" : "#D4D4D8"} />
      {[0, 1, 2, 3].map((i) => (
        <rect key={i} x={64 + i * 62} y={60} width={54} height={64} rx={6} fill={`hsl(${h}, 60%, ${dark ? 45 : 65}%)`} opacity={0.85 - i * 0.15} />
      ))}
      <rect x={64} y={32} width={120} height={10} rx={5} fill={dark ? "#FAFAFA" : "#18181B"} opacity={0.9} />
      <rect x={64} y={132} width={240} height={6} rx={3} fill={dark ? "#3F3F46" : "#D4D4D8"} />
    </svg>
  );
}
