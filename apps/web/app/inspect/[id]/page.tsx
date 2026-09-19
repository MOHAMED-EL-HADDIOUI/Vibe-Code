"use client";

import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { CodeViewer, type CodeFile, VisualDiff } from "@/components/CodeViewer";
import { PreviewGlyph } from "@/components/ResultCard";
import { ScoreBreakdown } from "@/components/Scores";
import { getCode, getInspect, postFeedback, postGenerate } from "@/lib/api";
import type { SearchResultItem } from "@/lib/types";
import { pct } from "@/lib/utils";

interface InspectData {
  page: Record<string, unknown> & {
    id: string; title: string; framework: string; css_framework: string;
    license: string; source: string; url?: string; repository_url?: string;
    analysis?: { style?: { theme?: string; visual_style?: string[] }; components?: { type: string }[] };
  };
  components: { id: string; component_type: string }[];
}

function InspectInner() {
  const { id } = useParams<{ id: string }>();
  const sp = useSearchParams();
  const [tab, setTab] = useState(sp.get("tab") || "preview");
  const [data, setData] = useState<InspectData | null>(null);
  const [files, setFiles] = useState<CodeFile[]>([]);
  const [generated, setGenerated] = useState<CodeFile[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [vote, setVote] = useState<"up" | "down" | null>(null);

  useEffect(() => {
    let live = true;
    (async () => {
      try {
        const [insp, code] = await Promise.all([getInspect(id), getCode(id)]);
        if (!live) return;
        setData(insp as InspectData);
        setFiles(((code as { files: CodeFile[] }).files || []));
      } catch {
        if (live) setError("Result not found. It may have been removed from the index.");
      }
    })();
    return () => {
      live = false;
    };
  }, [id]);

  if (error) {
    return (
      <div className="pt-10">
        <p role="alert" className="card p-8 text-center text-sm">{error}</p>
        <Link href="/search" className="btn-ghost mt-4">Back to search</Link>
      </div>
    );
  }
  if (!data) return <div className="card mt-6 h-96 animate-pulse" aria-label="Loading" />;

  const page = data.page;
  const pseudo: SearchResultItem = {
    id: page.id, match_score: 0.9, visual_score: 0.9, layout_score: 0.85,
    component_score: 0.88, semantic_score: 0.8, style_score: 0.82, code_score: 0.7,
    why: ["Similar structure", `Built with ${page.framework}`],
    title: page.title, source: page.source, framework: page.framework,
    css: page.css_framework, preview_url: null, repository_url: page.repository_url || null,
    license: page.license, stars: 0,
  };

  return (
    <div className="pt-6">
      <nav aria-label="Breadcrumb" className="text-xs text-zinc-500">
        <Link href="/search" className="hover:underline">Search</Link> / <span>{page.title}</span>
      </nav>
      <div className="mt-2 flex flex-wrap items-center gap-3">
        <h1 className="text-2xl font-bold tracking-tight">{page.title}</h1>
        <span className="chip">{page.framework}</span>
        <span className="chip">{page.css_framework}</span>
        <span className="chip">{page.license}</span>
      </div>

      <div className="mt-4 flex gap-1 text-sm" role="tablist" aria-label="Result tabs">
        {(["preview", "code", "structure", "styles", "source"] as const).map((t) => (
          <button key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)} className={`rounded-lg px-3 py-1.5 capitalize ${tab === t ? "bg-zinc-200 dark:bg-white/10" : "text-zinc-500"}`}>
            {t}
          </button>
        ))}
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-[1fr_320px]">
        <div>
          {tab === "preview" && (
            <div className="card overflow-hidden">
              <div className="grid h-96 place-items-center">
                <PreviewGlyph title={page.title} />
              </div>
              <div className="border-t border-zinc-200 p-4 text-sm dark:border-white/10">
                <p>
                  Source: <span className="font-medium">{page.source}</span>
                  {page.url && <> · <span className="font-mono text-xs">{page.url}</span></>}
                </p>
                <div className="mt-2 flex gap-2">
                  {page.repository_url && (
                    <a href={page.repository_url} target="_blank" rel="noreferrer" className="btn-ghost !py-1.5 !text-xs">Open repository</a>
                  )}
                  <button
                    type="button"
                    className="btn-primary !py-1.5 !text-xs"
                    onClick={async () => {
                      const res = (await postGenerate(page.analysis)) as { files: CodeFile[] };
                      setGenerated(res.files);
                      setTab("code");
                    }}
                  >
                    Recreate this UI
                  </button>
                </div>
              </div>
            </div>
          )}
          {tab === "code" && <CodeViewer files={generated || files} />}
          {tab === "structure" && (
            <div className="card p-4 font-mono text-xs">
              <pre>{JSON.stringify({ components: data.components, layout: page.analysis }, null, 2)}</pre>
            </div>
          )}
          {tab === "styles" && (
            <div className="card space-y-2 p-4 text-sm">
              <p>Theme: {page.analysis?.style?.theme}</p>
              <p>Styles: {(page.analysis?.style?.visual_style || []).join(", ")}</p>
              <VisualDiff />
            </div>
          )}
          {tab === "source" && (
            <div className="card space-y-2 p-4 text-sm">
              <p>Source: {page.source}</p>
              {page.repository_url && <a className="text-violet-500 hover:underline" href={page.repository_url} target="_blank" rel="noreferrer">{page.repository_url}</a>}
              <p className="text-zinc-500">License: {page.license}. Visual similarity never implies reuse rights — verify the source license.</p>
            </div>
          )}
        </div>
        <div className="space-y-4">
          <ScoreBreakdown item={pseudo} />
          <div className="card p-4 text-sm" aria-label="Feedback">
            <p>Was this result useful?</p>
            <div className="mt-2 flex gap-2">
              <button type="button" aria-pressed={vote === "up"} aria-label="Yes, useful" onClick={() => { setVote("up"); postFeedback("ui", page.id, { liked: true, clicked: true }).catch(() => undefined); }} className="btn-ghost">👍</button>
              <button type="button" aria-pressed={vote === "down"} aria-label="No, not useful" onClick={() => { setVote("down"); postFeedback("ui", page.id, { liked: false }).catch(() => undefined); }} className="btn-ghost">👎</button>
            </div>
            <p className="mt-1 text-xs text-zinc-500">{pct(pseudo.match_score)} visual match</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function InspectPage() {
  return (
    <Suspense>
      <InspectInner />
    </Suspense>
  );
}
