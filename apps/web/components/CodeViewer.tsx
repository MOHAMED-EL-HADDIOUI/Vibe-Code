"use client";

import { useState } from "react";

export interface CodeFile {
  path: string;
  language: string;
  code: string;
  dependencies?: string[];
}

export function CodeViewer({ files }: { files: CodeFile[] }) {
  const [active, setActive] = useState(0);
  const [copied, setCopied] = useState(false);
  if (files.length === 0) {
    return <p className="text-sm text-zinc-500">No source files extracted for this result yet.</p>;
  }
  const file = files[Math.min(active, files.length - 1)];
  return (
    <div className="card overflow-hidden" aria-label="Code viewer">
      <div className="flex items-center gap-1 overflow-x-auto border-b border-zinc-200 p-2 dark:border-white/10" role="tablist" aria-label="Files">
        {files.map((f, i) => (
          <button
            key={f.path}
            role="tab"
            aria-selected={i === active}
            onClick={() => setActive(i)}
            className={`shrink-0 rounded-md px-3 py-1.5 font-mono text-xs ${i === active ? "bg-zinc-200 dark:bg-white/10" : "text-zinc-500 hover:bg-zinc-100 dark:hover:bg-white/5"}`}
          >
            {f.path}
          </button>
        ))}
        <button
          type="button"
          className="btn-ghost ml-auto !px-2 !py-1 !text-xs"
          onClick={async () => {
            await navigator.clipboard.writeText(file.code).catch(() => undefined);
            setCopied(true);
            setTimeout(() => setCopied(false), 1500);
          }}
        >
          {copied ? "Copied ✓" : "Copy"}
        </button>
      </div>
      <pre className="overflow-x-auto p-4 font-mono text-xs leading-relaxed" aria-label={`Code for ${file.path}`}>
        <code>{numbered(file.code)}</code>
      </pre>
      {file.dependencies && file.dependencies.length > 0 && (
        <p className="border-t border-zinc-200 px-4 py-2 font-mono text-[11px] text-zinc-500 dark:border-white/10">
          deps: {file.dependencies.join(", ")}
        </p>
      )}
    </div>
  );
}

function numbered(code: string): string {
  return code
    .split("\n")
    .map((line, i) => `${String(i + 1).padStart(3, " ")}  ${line}`)
    .join("\n");
}

export function VisualDiff({ aLabel = "Target", bLabel = "Candidate" }: { aLabel?: string; bLabel?: string }) {
  const [mode, setMode] = useState<"side" | "slider" | "overlay">("side");
  const [pos, setPos] = useState(50);
  return (
    <div className="card p-4" aria-label="Visual diff viewer">
      <div className="flex items-center gap-2" role="tablist" aria-label="Diff mode">
        {(["side", "slider", "overlay"] as const).map((m) => (
          <button key={m} role="tab" aria-selected={mode === m} onClick={() => setMode(m)} className={`rounded-md px-3 py-1 text-xs ${mode === m ? "bg-zinc-200 dark:bg-white/10" : "text-zinc-500"}`}>
            {m === "side" ? "Side-by-side" : m === "slider" ? "50/50 slider" : "Overlay"}
          </button>
        ))}
      </div>
      {mode === "slider" ? (
        <div>
          <input type="range" min={0} max={100} value={pos} onChange={(e) => setPos(Number(e.target.value))} aria-label="Comparison slider" className="mt-4 w-full" />
          <p className="mt-1 font-mono text-xs text-zinc-500">{aLabel} {pos}% / {bLabel} {100 - pos}%</p>
        </div>
      ) : (
        <div className={`mt-4 grid gap-2 ${mode === "side" ? "grid-cols-2" : "grid-cols-1"}`}>
          {[aLabel, bLabel].map((l) => (
            <div key={l} className="grid h-32 place-items-center rounded-lg bg-zinc-100 text-xs text-zinc-500 dark:bg-white/5">
              {l}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
