"use client";

import { useState } from "react";
import { ApiError } from "@/lib/api";

/** What happened, what to do, and the request ID for support (UI_UX §4). */
export function ErrorNotice({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const e = error instanceof ApiError ? error : new ApiError(0, "unknown", "Something went wrong.");
  const [copied, setCopied] = useState(false);
  return (
    <div className="notice notice-danger" role="alert">
      <p><strong>{e.title}</strong></p>
      {e.detail && <p>{e.detail}</p>}
      <div className="row small">
        {onRetry && <button type="button" className="btn" onClick={onRetry}>Try again</button>}
        {e.requestId && (
          <span className="muted">
            Request ID <code>{e.requestId}</code>{" "}
            <button type="button" className="btn-link btn" onClick={() => {
              void navigator.clipboard?.writeText(e.requestId ?? "").then(() => setCopied(true));
            }}>{copied ? "Copied" : "Copy"}</button>
          </span>
        )}
      </div>
    </div>
  );
}

const JOB_LABELS: Record<string, { label: string; tone: string }> = {
  queued: { label: "Queued", tone: "" },
  running: { label: "Extracting", tone: "badge-accent" },
  succeeded: { label: "Extracted", tone: "badge-success" },
  needs_attention: { label: "Needs attention", tone: "badge-warning" },
  failed: { label: "Failed", tone: "badge-danger" },
};

export function JobBadge({ status }: { status: string }) {
  const s = JOB_LABELS[status] ?? { label: status, tone: "" };
  const busy = status === "queued" || status === "running";
  return (
    <span className={`badge ${s.tone}`}>
      {busy ? <span className="spinner" aria-hidden="true" /> : <span className="dot" aria-hidden="true" />}
      {s.label}
    </span>
  );
}

export function Skeleton({ lines = 3 }: { lines?: number }) {
  return (
    <div className="stack" aria-hidden="true">
      {Array.from({ length: lines }, (_, i) => (
        <div key={i} className="skeleton" style={{ height: 18, width: `${90 - i * 12}%` }} />
      ))}
    </div>
  );
}

export function PageSkeleton() {
  return (
    <div className="page" aria-busy="true">
      <p className="sr-only" role="status">Loading…</p>
      <div className="skeleton" style={{ height: 32, width: 240, marginBottom: 24 }} />
      <Skeleton lines={4} />
    </div>
  );
}
