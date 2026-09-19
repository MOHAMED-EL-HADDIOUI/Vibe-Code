export default function SettingsPage() {
  return (
    <div className="mx-auto max-w-2xl pt-6">
      <h1 className="text-2xl font-bold tracking-tight">Settings</h1>
      <section className="card mt-4 p-4 text-sm" aria-label="Appearance">
        <h2 className="font-medium">Appearance</h2>
        <p className="mt-1 text-zinc-500">Toggle dark/light mode from the header. Your choice is stored locally.</p>
      </section>
      <section id="shortcuts" className="card mt-4 p-4 text-sm" aria-label="Keyboard shortcuts">
        <h2 className="font-medium">Keyboard shortcuts</h2>
        <ul className="mt-2 space-y-1 font-mono text-xs">
          <li><kbd className="rounded border px-1 dark:border-white/15">Ctrl/⌘ + K</kbd> — command palette</li>
          <li><kbd className="rounded border px-1 dark:border-white/15">Ctrl/⌘ + Enter</kbd> — execute search</li>
          <li><kbd className="rounded border px-1 dark:border-white/15">Esc</kbd> — close dialogs</li>
        </ul>
      </section>
      <section className="card mt-4 p-4 text-sm" aria-label="API">
        <h2 className="font-medium">Backend</h2>
        <p className="mt-1 font-mono text-xs text-zinc-500">
          {process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}
        </p>
      </section>
    </div>
  );
}
