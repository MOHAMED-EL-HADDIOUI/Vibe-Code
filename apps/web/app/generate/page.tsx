"use client";

import { useState } from "react";
import { CodeViewer, type CodeFile } from "@/components/CodeViewer";
import { UploadDropzone } from "@/components/UploadDropzone";
import { postGenerate } from "@/lib/api";

export default function GeneratePage() {
  const [file, setFile] = useState<File | null>(null);
  const [framework, setFramework] = useState("nextjs");
  const [files, setFiles] = useState<CodeFile[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    try {
      // Analyze first via hybrid search to get structured analysis, then generate.
      const { searchHybrid } = await import("@/lib/api");
      const analysis = file ? (await searchHybrid(file, "")).analysis : null;
      const res = (await postGenerate(analysis, framework)) as { files: CodeFile[]; notice?: string };
      setFiles(res.files);
    } catch {
      setError("Generation failed. Is the API running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl pt-6">
      <h1 className="text-2xl font-bold tracking-tight">Recreate this UI</h1>
      <p className="mt-1 text-sm text-zinc-500">Screenshot → React + Tailwind reconstruction with visual validation.</p>
      <div className="card mt-4 space-y-3 p-4">
        <UploadDropzone file={file} onFile={setFile} />
        <label className="flex items-center gap-2 text-sm">
          Target
          <select value={framework} onChange={(e) => setFramework(e.target.value)} className="input !w-44">
            <option value="nextjs">Next.js + Tailwind</option>
            <option value="react">React + Tailwind</option>
          </select>
        </label>
        <button type="button" onClick={run} disabled={loading || !file} className="btn-primary w-full">
          {loading ? "Generating…" : "Generate React code"}
        </button>
        {error && <p role="alert" className="text-sm text-red-500">{error}</p>}
      </div>
      {files && (
        <div className="mt-4">
          <CodeViewer files={files} />
          <p className="mt-2 text-xs text-zinc-500">Generated reconstruction based on visual analysis. Verify source licenses before reusing third-party implementations.</p>
        </div>
      )}
    </div>
  );
}
