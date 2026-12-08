"use client";

import { useRouter } from "next/navigation";
import { useId, useState, type FormEvent } from "react";
import { ProjectForm } from "@/components/ProjectForm";
import { useProject } from "@/components/ProjectShell";
import { ErrorNotice } from "@/components/ui";
import { api, ApiError, type Project } from "@/lib/api";

export function ProjectSettings() {
  const { project, setProject } = useProject();
  const [saved, setSaved] = useState(false);
  return (
    <div style={{ maxWidth: 720 }}>
      <h1>Settings</h1>
      <div aria-live="polite">
        {saved && <div className="notice notice-success" style={{ marginBottom: 16 }}><p>Settings saved.</p></div>}
      </div>
      <ProjectForm key={project.row_version} initial={project} submitLabel="Save changes" busyLabel="Saving…"
        onSubmit={async (v) => {
          setSaved(false);
          try {
            const p = await api<Project>(`/projects/${project.id}`, {
              method: "PATCH", json: { ...v, logline: v.logline || null, row_version: project.row_version },
            });
            setProject(p);
            setSaved(true);
          } catch (e) {
            if (e instanceof ApiError && e.code === "project.version_conflict") {
              throw new ApiError(409, e.code, "This project was changed somewhere else.",
                "Reload the page to see the latest settings, then make your change again.", e.requestId);
            }
            throw e;
          }
        }} />
      <DeleteProject project={project} />
    </div>
  );
}

function DeleteProject({ project }: { project: Project }) {
  const id = useId();
  const router = useRouter();
  const [typed, setTyped] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const matches = typed === project.title;

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!matches) return;
    setBusy(true);
    setError(null);
    try {
      await api(`/projects/${project.id}`, { method: "DELETE", json: { confirm_title: typed } });
      router.replace("/projects");
    } catch (err) {
      setError(err);
      setBusy(false);
    }
  }

  return (
    <section className="card" style={{ marginTop: 32, borderColor: "var(--danger)" }} aria-labelledby={`${id}-h`}>
      <h2 id={`${id}-h`}>Delete project</h2>
      <p className="muted">The project, its uploaded story and its extracted text will no longer be available.</p>
      {error ? <div style={{ marginBottom: 16 }}><ErrorNotice error={error} /></div> : null}
      <form onSubmit={submit}>
        <div className="field">
          <label htmlFor={`${id}-confirm`}>Type the project title to confirm: <strong>{project.title}</strong></label>
          <input id={`${id}-confirm`} type="text" value={typed} onChange={(e) => setTyped(e.target.value)} autoComplete="off" />
        </div>
        <button className="btn btn-danger" type="submit" disabled={!matches || busy}>
          {busy ? "Deleting…" : "Delete project"}
        </button>
      </form>
    </section>
  );
}
