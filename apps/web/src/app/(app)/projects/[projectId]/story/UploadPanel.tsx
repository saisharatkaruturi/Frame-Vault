"use client";

import { useId, useRef, useState, type DragEvent } from "react";
import { ErrorNotice } from "@/components/ui";
import { ApiError, type Upload } from "@/lib/api";
import { formatBytes } from "@/lib/format";
import { uploadStory, type UploadHandle } from "@/lib/upload";

export const ACCEPT = ".docx,.pdf,.txt,application/vnd.openxmlformats-officedocument.wordprocessingml.document,application/pdf,text/plain";

export function UploadPanel({ projectId, onUploaded }: { projectId: string; onUploaded: (u: Upload) => void }) {
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const handle = useRef<UploadHandle | null>(null);
  const [current, setCurrent] = useState<{ name: string; size: number; progress: number } | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);

  async function start(file: File) {
    setError(null);
    setMessage(null);
    setCurrent({ name: file.name, size: file.size, progress: 0 });
    const h = uploadStory(projectId, file, (p) => setCurrent((c) => (c ? { ...c, progress: p } : c)));
    handle.current = h;
    try {
      const res = await h.promise;
      setMessage(res.duplicate
        ? `“${file.name}” is identical to a file already in this project, so the existing copy is shown.`
        : `“${file.name}” uploaded. Text extraction has started.`);
      onUploaded(res);
    } catch (e) {
      if (e instanceof ApiError && e.code === "upload.cancelled") setMessage("Upload cancelled. Nothing was saved.");
      else setError(e);
    } finally {
      handle.current = null;
      setCurrent(null);
      if (input.current) input.current.value = "";
    }
  }

  function onDrop(e: DragEvent) {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file && !current) void start(file);
  }

  return (
    <section className="card" aria-labelledby={`${id}-h`}>
      <h2 id={`${id}-h`}>Upload your story</h2>
      {current ? (
        <div className="stack">
          <p style={{ margin: 0 }}>Uploading <strong>{current.name}</strong> ({formatBytes(current.size)})</p>
          <div className="progress" role="progressbar" aria-label="Upload progress" aria-valuemin={0}
            aria-valuemax={100} aria-valuenow={Math.round(current.progress * 100)}>
            <div style={{ width: `${Math.round(current.progress * 100)}%` }} />
          </div>
          <div className="row">
            <span className="small muted">{Math.round(current.progress * 100)}%</span>
            <button type="button" className="btn" onClick={() => handle.current?.cancel()}>Cancel upload</button>
          </div>
        </div>
      ) : (
        <div className={`dropzone${dragging ? " dragging" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)} onDrop={onDrop}>
          <p>Drag a file here, or</p>
          <input ref={input} id={`${id}-file`} className="sr-only file-input" type="file" accept={ACCEPT}
            aria-describedby={`${id}-hint`}
            onChange={(e) => { const f = e.target.files?.[0]; if (f) void start(f); }} />
          <label className="btn btn-primary" htmlFor={`${id}-file`}>Choose a file</label>
          <p className="small muted" id={`${id}-hint`} style={{ marginTop: 12, marginBottom: 0 }}>
            Word (.docx), PDF with selectable text, or plain text (.txt, UTF-8). Scanned PDFs cannot be read yet.
          </p>
        </div>
      )}
      <div aria-live="polite" style={{ marginTop: message || error ? 12 : 0 }}>
        {message && <div className="notice notice-success"><p>{message}</p></div>}
      </div>
      {error ? <div style={{ marginTop: 12 }}><ErrorNotice error={error} /></div> : null}
    </section>
  );
}
