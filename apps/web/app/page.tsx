"use client";

import { motion, useReducedMotion } from "framer-motion";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useState } from "react";
import { UploadDropzone } from "@/components/UploadDropzone";
import { searchHybrid, searchImage, searchText, searchUrl, ApiError } from "@/lib/api";
import type { SearchResponse } from "@/lib/types";

const EXAMPLES = [
  "dark analytics dashboard with glass cards",
  "minimal AI landing page with large typography",
  "dashboard sidebar like Linear",
  "glassmorphism pricing table",
  "modern developer documentation",
  "3D futuristic SaaS hero",
];

const STEPS = ["UPLOAD SCREENSHOT", "ANALYZING UI…", "DETECTING COMPONENTS…", "SEARCHING 2.4M INTERFACES…", "MATCH FOUND"];

function HeroAnimation() {
  const reduce = useReducedMotion();
  const [step, setStep] = useState(0);
  return (
    <button
      type="button"
      aria-label="Replay search animation"
      onClick={() => setStep((s) => (s + 1) % STEPS.length)}
      className="card w-full p-4 text-left font-mono text-xs"
    >
      <motion.div
        key={step}
        initial={reduce ? false : { opacity: 0, y: 4 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-2"
      >
        <span aria-hidden className="h-2 w-2 animate-pulse rounded-full bg-emerald-500" />
        {STEPS[step]}
      </motion.div>
      <div className="mt-2 h-1 overflow-hidden rounded bg-zinc-200 dark:bg-white/10" aria-hidden>
        <motion.div
          className="h-full bg-violet-500"
          animate={{ width: `${((step + 1) / STEPS.length) * 100}%` }}
          transition={reduce ? { duration: 0 } : { duration: 0.4 }}
        />
      </div>
    </button>
  );
}

function HomeInner() {
  const router = useRouter();
  const params = useSearchParams();
  const [tab, setTab] = useState<"image" | "text" | "url">(
    (params.get("tab") as "image" | "text" | "url") || "image",
  );
  const [file, setFile] = useState<File | null>(null);
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const go = useCallback(
    async (override?: { kind: "example"; q: string }) => {
      setLoading(true);
      setError(null);
      try {
        let res: SearchResponse;
        if (override) {
          res = await searchText(override.q);
          router.push(`/search?q=${encodeURIComponent(override.q)}&mode=text`);
          sessionStorage.setItem("vs:last", JSON.stringify(res));
        } else if (tab === "image" && file) {
          res = await (text ? searchHybrid(file, text) : searchImage(file));
          sessionStorage.setItem("vs:last", JSON.stringify(res));
          router.push(`/search?mode=${text ? "hybrid" : "image"}`);
        } else if (tab === "text" && text.trim()) {
          res = await searchText(text.trim());
          sessionStorage.setItem("vs:last", JSON.stringify(res));
          router.push(`/search?q=${encodeURIComponent(text.trim())}&mode=text`);
        } else if (tab === "url" && url.trim()) {
          res = await searchUrl(url.trim());
          sessionStorage.setItem("vs:last", JSON.stringify(res));
          router.push(`/search?url=${encodeURIComponent(url.trim())}&mode=url`);
        } else {
          setError("Add an image, a description, or a URL first.");
          setLoading(false);
          return;
        }
      } catch (e) {
        setError(e instanceof ApiError ? e.message : "Search failed. Is the API running at :8000?");
      } finally {
        setLoading(false);
      }
    },
    [file, router, tab, text, url],
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        go();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [go]);

  return (
    <div className="pt-12 sm:pt-20">
      <div className="mx-auto max-w-3xl text-center">
        <p className="chip mx-auto w-fit">Search the web by interface</p>
        <h1 className="mt-4 text-4xl font-bold tracking-tight sm:text-6xl">
          Find the interface
          <br />
          you&apos;re looking for.
        </h1>
        <p className="mt-4 text-zinc-500 dark:text-zinc-400">
          Search the web by screenshot, vibe, component, or code.
        </p>
      </div>

      <div className="card mx-auto mt-8 max-w-3xl p-4 sm:p-6" aria-label="Search">
        <div className="flex gap-1 text-sm" role="tablist" aria-label="Search input type">
          {(["image", "text", "url"] as const).map((t) => (
            <button
              key={t}
              role="tab"
              aria-selected={tab === t}
              onClick={() => setTab(t)}
              className={`rounded-lg px-4 py-2 font-medium ${tab === t ? "bg-zinc-200 dark:bg-white/10" : "text-zinc-500 hover:text-inherit"}`}
            >
              {t === "image" ? "Upload screenshot" : t === "text" ? "Describe UI" : "Paste URL"}
            </button>
          ))}
        </div>

        <div className="mt-4">
          {tab === "image" && (
            <div className="space-y-3">
              <UploadDropzone file={file} onFile={setFile} />
              <input
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder='Optional vibe — e.g. "like this but using Tailwind"'
                className="input"
                aria-label="Optional vibe refinement"
              />
            </div>
          )}
          {tab === "text" && (
            <input
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") go();
              }}
              placeholder="dark modern developer dashboard with left sidebar and command palette"
              className="input !py-3 !text-base"
              aria-label="Describe the interface"
            />
          )}
          {tab === "url" && (
            <input
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") go();
              }}
              placeholder="https://example.com"
              inputMode="url"
              className="input !py-3"
              aria-label="Website URL"
            />
          )}
        </div>

        {error && (
          <p role="alert" className="mt-3 text-sm text-red-500">
            {error}
          </p>
        )}

        <div className="mt-4 flex items-center gap-3">
          <button type="button" onClick={() => go()} disabled={loading} className="btn-primary flex-1 !py-3">
            {loading ? "Searching…" : "Search interfaces"}
          </button>
        </div>
        <p className="mt-2 text-center text-xs text-zinc-500">
          or press <kbd className="rounded border px-1 font-mono dark:border-white/15">Ctrl+Enter</kbd> to search
        </p>
      </div>

      <div className="mx-auto mt-6 grid max-w-3xl gap-3 sm:grid-cols-2">
        <HeroAnimation />
        <div className="card p-4 text-xs text-zinc-500">
          <span className="font-medium text-inherit">Tip — </span>
          crop a single button, card, or navbar and search in{" "}
          <span className="font-medium text-inherit">component mode</span> on the results page.
        </div>
      </div>

      <section aria-label="Example searches" className="mx-auto mt-12 max-w-5xl">
        <h2 className="text-sm font-medium uppercase tracking-wide text-zinc-500">Try an example</h2>
        <ul className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {EXAMPLES.map((q) => (
            <li key={q}>
              <button
                type="button"
                onClick={() => go({ kind: "example", q })}
                className="card w-full p-4 text-left text-sm transition hover:border-zinc-400 dark:hover:border-white/25"
              >
                <span aria-hidden className="mb-2 block font-mono text-xs text-violet-500">⌕</span>
                “{q}”
              </button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

export default function Home() {
  return (
    <Suspense>
      <HomeInner />
    </Suspense>
  );
}
