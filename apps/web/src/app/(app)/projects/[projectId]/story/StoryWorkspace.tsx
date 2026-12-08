"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useProject } from "@/components/ProjectShell";
import { ErrorNotice, JobBadge, Skeleton } from "@/components/ui";
import { api, API, newIdempotencyKey, type Job, type StoredFile } from "@/lib/api";
import { FILE_TYPE_LABEL, formatBytes, formatDateTime } from "@/lib/format";
import { useSession } from "@/lib/session";
import { ACTIVE, useProjectFiles } from "@/lib/useProjectFiles";
import { ExtractionViewer } from "./ExtractionViewer";
import { UploadPanel } from "./UploadPanel";

export function StoryWorkspace() {
  const { project } = useProject();
  const router = useRouter();
  const pathname = usePathname();
  const params = useSearchParams();
  const { files, error, reload } = useProjectFiles(project.id);

  const requested = params.get("file");
  const selected = files?.find((f) => f.id === requested) ?? files?.[0] ?? null;
  const select = (fileId: string) => router.replace(`${pathname}?file=${fileId}`, { scroll: false });

  return (
    <>
      <div className="page-header">
        <div>
          <h1>Story</h1>
          <p className="muted">Upload the original story, then check that the extracted text is complete and in order.</p>
        </div>
      </div>
      <div className="stack">
        <UploadPanel projectId={project.id} onUploaded={async (u) => { await reload(); select(u.file.id); }} />
        {error ? <ErrorNotice error={error} onRetry={() => void reload()} /> : null}
        {!files && !error && <div className="card" aria-busy="true"><Skeleton lines={4} /></div>}
        {files && files.length === 0 && (
          <p className="muted">No story uploaded yet. Your original file is stored unchanged and is never edited.</p>
        )}
        {files && files.length > 0 && selected && (
          <div className="grid-2">
            <ExtractionViewer key={selected.id} file={selected} />
            <aside className="stack" aria-label="Files">
              <FilePanel file={selected} onChanged={reload} />
              {files.length > 1 && <FileList files={files} selectedId={selected.id} onSelect={select} />}
            </aside>
          </div>
        )}
      </div>
    </>
  );
}

function FileList({ files, selectedId, onSelect }: {
  files: StoredFile[]; selectedId: string; onSelect: (id: string) => void;
}) {
  return (
    <section className="card" aria-labelledby="uploads-h">
      <h2 id="uploads-h">All uploads</h2>
      <ul className="file-list">
        {files.map((f) => (
          <li key={f.id}>
            <button type="button" className="file-item" aria-current={f.id === selectedId ? "true" : undefined}
              onClick={() => onSelect(f.id)}>
              <span className="file-name">{f.original_filename}</span>
              <span className="row small muted">
                {FILE_TYPE_LABEL[f.detected_type] ?? f.detected_type} · {formatBytes(f.size_bytes)}
                {f.latest_job && <JobBadge status={f.latest_job.status} />}
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

function FilePanel({ file, onChanged }: { file: StoredFile; onChanged: () => Promise<void> }) {
  const { workspace } = useSession();
  const job = file.latest_job;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const canWrite = workspace.role === "owner" || workspace.role === "editor";

  async function act(path: string) {
    setBusy(true);
    setError(null);
    try {
      await api<Job>(path, { method: "POST", headers: { "Idempotency-Key": newIdempotencyKey() } });
      await onChanged();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }

  const status = job?.status;
  return (
    <section className="card" aria-labelledby="file-h">
      <h2 id="file-h" style={{ wordBreak: "break-word" }}>{file.original_filename}</h2>
      <div aria-live="polite" style={{ marginBottom: 12 }}>
        {job ? <JobBadge status={job.status} /> : <span className="badge">No extraction</span>}
        {status && ACTIVE.has(status) && <span className="sr-only"> Text extraction in progress.</span>}
        {(status === "failed" || status === "needs_attention") && (
          <div className={`notice ${status === "failed" ? "notice-danger" : "notice-warning"}`} style={{ marginTop: 12 }}>
            <p>{job?.error_detail ?? "The extraction did not finish."}</p>
            {job?.error_code && <p className="small muted">Code: <code>{job.error_code}</code></p>}
          </div>
        )}
      </div>
      <dl className="facts">
        <dt>Type</dt><dd>{FILE_TYPE_LABEL[file.detected_type] ?? file.detected_type}</dd>
        <dt>Size</dt><dd>{formatBytes(file.size_bytes)}</dd>
        <dt>Uploaded</dt><dd>{formatDateTime(file.created_at)}</dd>
        {job?.finished_at && <><dt>Extracted</dt><dd>{formatDateTime(job.finished_at)}</dd></>}
        <dt>SHA-256</dt><dd><code title={file.sha256}>{file.sha256.slice(0, 12)}…</code></dd>
      </dl>
      {error ? <div style={{ marginTop: 12 }}><ErrorNotice error={error} /></div> : null}
      <div className="row" style={{ marginTop: 16 }}>
        {/* Retry helps with transient failures only; "needs attention" means the file itself must change. */}
        {canWrite && job && status === "failed" && (
          <button type="button" className="btn btn-primary" disabled={busy} onClick={() => void act(`/jobs/${job.id}/retry`)}>
            Retry extraction
          </button>
        )}
        {canWrite && status === "succeeded" && (
          <button type="button" className="btn" disabled={busy} onClick={() => void act(`/files/${file.id}/extractions`)}>
            Extract again
          </button>
        )}
        <a className="btn" href={`${API}/files/${file.id}/content`} download>Download original</a>
      </div>
    </section>
  );
}
