"use client";

import Link from "next/link";
import { useProject } from "@/components/ProjectShell";
import { ErrorNotice, JobBadge, Skeleton } from "@/components/ui";
import { formatDateTime, languageName } from "@/lib/format";
import { ACTIVE, useProjectFiles } from "@/lib/useProjectFiles";

// Only the Upload step exists today. Later steps are listed so the road ahead is visible,
// and each says plainly that it is not available yet.
const LATER = ["Story Bible", "Scenes", "Draft", "Checks", "Export"];

export function Overview() {
  const { project } = useProject();
  const { files, error, reload } = useProjectFiles(project.id);
  const base = `/projects/${project.id}`;

  const latest = files?.[0];
  const status = latest?.latest_job?.status;
  let upload: { label: string; tone: string };
  if (!files) upload = { label: "Loading…", tone: "" };
  else if (!latest) upload = { label: "Not started", tone: "" };
  else if (status && ACTIVE.has(status)) upload = { label: "In progress", tone: "badge-accent" };
  else if (status === "succeeded") upload = { label: "Done", tone: "badge-success" };
  else upload = { label: "Needs attention", tone: "badge-warning" };

  return (
    <>
      <div className="page-header">
        <div>
          <h1>{project.title}</h1>
          {project.logline && <p className="muted">{project.logline}</p>}
        </div>
      </div>

      <h2 className="sr-only">Pipeline</h2>
      <ol className="pipeline" aria-label="Pipeline">
        <li>
          <span className="step-name">1. Upload</span>
          <span className={`badge ${upload.tone}`}>{upload.label}</span>
        </li>
        {LATER.map((name, i) => (
          <li key={name}>
            <span className="step-name">{i + 2}. {name}</span>
            <span className="badge">Not available yet</span>
          </li>
        ))}
      </ol>

      {error ? <ErrorNotice error={error} onRetry={() => void reload()} /> : null}

      <div className="grid-2">
        <section className="card" aria-labelledby="next-step">
          <h2 id="next-step">Next step</h2>
          {!files && <Skeleton lines={2} />}
          {files && !latest && (
            <>
              <p>Upload your story as a Word document (.docx), a PDF with selectable text, or a plain-text file (.txt).</p>
              <Link className="btn btn-primary" href={`${base}/story`}>Upload your story</Link>
            </>
          )}
          {latest && (
            <>
              <p>
                Latest upload: <strong>{latest.original_filename}</strong>{" "}
                {latest.latest_job && <JobBadge status={latest.latest_job.status} />}
              </p>
              {status === "succeeded" && <p className="muted">Check that the extracted text matches your story.</p>}
              {status && ACTIVE.has(status) && <p className="muted">Text extraction is running. This page updates on its own.</p>}
              {(status === "failed" || status === "needs_attention") && (
                <p className="muted">{latest.latest_job?.error_detail ?? "The extraction did not finish."}</p>
              )}
              <Link className="btn btn-primary" href={`${base}/story?file=${latest.id}`}>
                {status === "succeeded" ? "Review extracted text" : "Open the story"}
              </Link>
            </>
          )}
        </section>
        <section className="card" aria-labelledby="facts">
          <h2 id="facts">Project</h2>
          <dl className="facts">
            <dt>Story language</dt><dd>{languageName(project.primary_language)}</dd>
            <dt>Dialogue</dt>
            <dd>{project.dialogue_languages.length ? project.dialogue_languages.map(languageName).join(", ") : "Not set"}</dd>
            <dt>Format</dt><dd>{project.format_profile === "indian_base" ? "Indian (base)" : "Hollywood"}</dd>
            <dt>Paper</dt><dd>{project.paper_size === "a4" ? "A4" : "US Letter"}</dd>
            <dt>Preservation</dt><dd>{project.preservation_mode === "strict" ? "Strict" : "Flexible"}</dd>
            <dt>Created</dt><dd>{formatDateTime(project.created_at)}</dd>
          </dl>
          <p className="small" style={{ marginTop: 16, marginBottom: 0 }}><Link href={`${base}/settings`}>Edit settings</Link></p>
        </section>
      </div>
    </>
  );
}
