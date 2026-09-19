"use client";

import { useCallback, useRef, useState } from "react";

const ACCEPT = ["image/png", "image/jpeg", "image/webp"];
const MAX_MB = 10;

export function UploadDropzone({
  file,
  onFile,
  compact = false,
}: {
  file: File | null;
  onFile: (f: File | null) => void;
  compact?: boolean;
}) {
  const [drag, setDrag] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const [preview, setPreview] = useState<string | null>(null);

  const accept = useCallback(
    (f: File | undefined | null) => {
      setError(null);
      if (!f) return;
      if (!ACCEPT.includes(f.type)) {
        setError("Unsupported image. Use PNG, JPG, or WEBP.");
        return;
      }
      if (f.size > MAX_MB * 1024 * 1024) {
        setError(`Image too large (max ${MAX_MB} MB).`);
        return;
      }
      onFile(f);
      const url = URL.createObjectURL(f);
      setPreview(url);
    },
    [onFile],
  );

  // Clipboard paste anywhere on the page.
  useCallback(() => undefined, []);

  return (
    <div>
      <div
        role="button"
        tabIndex={0}
        aria-label="Drop an image here or click to browse"
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
        }}
        onPaste={(e) => {
          const item = Array.from(e.clipboardData.files)[0];
          if (item) accept(item);
        }}
        onDragOver={(e) => {
          e.preventDefault();
          setDrag(true);
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDrag(false);
          accept(e.dataTransfer.files[0]);
        }}
        className={`grid place-items-center rounded-xl border border-dashed transition ${
          compact ? "min-h-28 p-4" : "min-h-44 p-8"
        } ${
          drag
            ? "border-violet-500 bg-violet-500/10"
            : "border-zinc-300 hover:border-zinc-400 dark:border-white/15 dark:hover:border-white/25"
        }`}
      >
        {preview && file ? (
          <div className="flex items-center gap-4">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={preview} alt="Uploaded preview" className="h-20 w-auto rounded-lg border border-zinc-200 dark:border-white/10" />
            <div className="text-sm">
              <div className="font-medium">{file.name}</div>
              <div className="text-zinc-500">{(file.size / 1024).toFixed(0)} KB</div>
              <button
                type="button"
                className="mt-1 text-xs text-red-500 hover:underline"
                onClick={(e) => {
                  e.stopPropagation();
                  onFile(null);
                  setPreview(null);
                }}
              >
                Remove
              </button>
            </div>
          </div>
        ) : (
          <div className="text-center text-sm">
            <div className="font-medium">Drop an image here</div>
            <div className="mt-1 text-zinc-500">or click to browse · paste from clipboard · PNG/JPG/WEBP ≤ 10 MB</div>
          </div>
        )}
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPT.join(",")}
          className="hidden"
          aria-label="Choose image file"
          onChange={(e) => accept(e.target.files?.[0])}
        />
      </div>
      {error && (
        <p role="alert" className="mt-2 text-sm text-red-500">
          {error}
        </p>
      )}
    </div>
  );
}
