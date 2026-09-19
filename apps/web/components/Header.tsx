"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

export function Header() {
  const [dark, setDark] = useState(true);

  useEffect(() => {
    try {
      setDark(localStorage.getItem("vs-theme") !== "light");
    } catch {
      /* noop */
    }
  }, []);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    try {
      localStorage.setItem("vs-theme", dark ? "dark" : "light");
    } catch {
      /* noop */
    }
  }, [dark]);

  return (
    <header className="sticky top-0 z-40 border-b border-zinc-200 bg-white/80 backdrop-blur dark:border-white/10 dark:bg-ink-950/80">
      <div className="mx-auto flex h-14 w-full max-w-7xl items-center gap-4 px-4 sm:px-6">
        <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight" aria-label="VibeSearch home">
          <span aria-hidden className="grid h-7 w-7 place-items-center rounded-lg bg-violet-600 text-sm font-bold text-white">
            V
          </span>
          VibeSearch
        </Link>
        <nav className="ml-4 hidden items-center gap-1 text-sm md:flex" aria-label="Primary">
          {[
            ["Search", "/search"],
            ["Generate", "/generate"],
            ["Collections", "/collections"],
            ["Dashboard", "/dashboard"],
          ].map(([label, href]) => (
            <Link key={href} href={href} className="rounded-md px-3 py-1.5 text-zinc-600 hover:bg-zinc-100 hover:text-zinc-900 dark:text-zinc-300 dark:hover:bg-white/5 dark:hover:text-white">
              {label}
            </Link>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-2">
          <button
            type="button"
            className="btn-ghost !px-2.5"
            aria-label="Open command palette (Ctrl+K)"
            onClick={() => window.dispatchEvent(new CustomEvent("vs:palette"))}
          >
            <kbd className="rounded border border-zinc-300 px-1.5 font-mono text-xs dark:border-white/15">⌘K</kbd>
          </button>
          <button
            type="button"
            onClick={() => setDark((d) => !d)}
            className="btn-ghost !px-2.5"
            aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
          >
            {dark ? "☾" : "☀"}
          </button>
          <Link href="/settings" className="btn-ghost !px-2.5" aria-label="Settings">
            ⚙
          </Link>
        </div>
      </div>
    </header>
  );
}
