"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

const COMMANDS = [
  { id: "screenshot", label: "Search screenshot", hint: "Upload an image", href: "/?tab=image" },
  { id: "text", label: "Search text", hint: "Describe a UI", href: "/?tab=text" },
  { id: "url", label: "Search URL", hint: "Inspect a website", href: "/?tab=url" },
  { id: "collections", label: "Open collections", href: "/collections" },
  { id: "theme", label: "Toggle theme", action: "theme" },
  { id: "settings", label: "Open settings", href: "/settings" },
  { id: "shortcuts", label: "Keyboard shortcuts", href: "/settings#shortcuts" },
];

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((o) => !o);
      }
      if (e.key === "Escape") setOpen(false);
    };
    const onOpen = () => setOpen(true);
    window.addEventListener("keydown", onKey);
    window.addEventListener("vs:palette", onOpen);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("vs:palette", onOpen);
    };
  }, []);

  useEffect(() => {
    if (open) {
      setQ("");
      setTimeout(() => inputRef.current?.focus(), 30);
    }
  }, [open ]);

  const run = useCallback(
    (cmd: (typeof COMMANDS)[number]) => {
      setOpen(false);
      if (cmd.action === "theme") {
        const isDark = document.documentElement.classList.contains("dark");
        document.documentElement.classList.toggle("dark", !isDark);
        try {
          localStorage.setItem("vs-theme", isDark ? "light" : "dark");
        } catch {
          /* noop */
        }
        return;
      }
      if (cmd.href) router.push(cmd.href);
    },
    [router],
  );

  if (!open) return null;
  const filtered = COMMANDS.filter((c) => c.label.toLowerCase().includes(q.toLowerCase()));

  return (
    <div className="fixed inset-0 z-50 grid place-items-start justify-center bg-black/50 p-4 pt-[15vh]" role="dialog" aria-modal="true" aria-label="Command palette" onClick={() => setOpen(false)}>
      <div className="card w-full max-w-lg overflow-hidden !p-0" onClick={(e) => e.stopPropagation()}>
        <input
          ref={inputRef}
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && filtered[0]) run(filtered[0]);
          }}
          placeholder="Type a command…"
          className="w-full border-0 bg-transparent px-4 py-3 text-sm outline-none"
          aria-label="Command input"
        />
        <ul className="max-h-64 overflow-auto border-t border-zinc-200 py-1 dark:border-white/10" role="listbox">
          {filtered.map((c) => (
            <li key={c.id}>
              <button type="button" role="option" aria-selected="false" onClick={() => run(c)} className="flex w-full items-center justify-between px-4 py-2 text-left text-sm hover:bg-zinc-100 dark:hover:bg-white/5">
                <span>{c.label}</span>
                {c.hint && <span className="text-xs text-zinc-500">{c.hint}</span>}
              </button>
            </li>
          ))}
          {filtered.length === 0 && <li className="px-4 py-3 text-sm text-zinc-500">No commands</li>}
        </ul>
      </div>
    </div>
  );
}
