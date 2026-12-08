"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ErrorNotice, Skeleton } from "@/components/ui";
import { api, type Project, type ProjectPage } from "@/lib/api";
import { formatDateTime, languageName } from "@/lib/format";
import { useSession } from "@/lib/session";

export function ProjectList() {
  const { me } = useSession();
  const [items, setItems] = useState<Project[] | null>(null);
  const [cursor, setCursor] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loadingMore, setLoadingMore] = useState(false);

  const fetchPage = (after: string | null) =>
    api<ProjectPage>(`/projects?limit=24${after ? `&cursor=${encodeURIComponent(after)}` : ""}`);

  const show = useCallback((page: ProjectPage, after: string | null) => {
    setItems((prev) => (after && prev ? [...prev, ...page.items] : page.items));
    setCursor(page.next_cursor);
    setError(null);
  }, []);

  const load = useCallback(async (after: string | null) => {
    try { show(await fetchPage(after), after); } catch (e) { setError(e); }
  }, [show]);

  useEffect(() => {
    let live = true;
    fetchPage(null).then((p) => { if (live) show(p, null); }, (e: unknown) => { if (live) setError(e); });
    return () => { live = false; };
  }, [show]);

  return (
    <main className="page" id="main">
      <div className="page-header">
        <div>
          <h1>Your projects</h1>
          <p className="muted">Hello, {me.display_name}. Each project holds one story and the screenplay made from it.</p>
        </div>
        <Link className="btn btn-primary" href="/projects/new">New project</Link>
      </div>

      {error ? <ErrorNotice error={error} onRetry={() => void load(null)} /> : null}

      {items === null && !error && <div className="card" aria-busy="true"><Skeleton lines={3} /></div>}

      {items && items.length === 0 && (
        <div className="card" style={{ textAlign: "center", padding: 48 }}>
          <h2>Create your first project</h2>
          <p className="muted">Start a project, upload your story as Word, PDF or plain text, and review the extracted text.</p>
          <Link className="btn btn-primary" href="/projects/new">Create your first project</Link>
        </div>
      )}

      {items && items.length > 0 && (
        <ul className="list" aria-label="Projects">
          {items.map((p) => (
            <li key={p.id}>
              <Link className="card project-card" href={`/projects/${p.id}`}>
                <h2>{p.title}</h2>
                {p.logline && <p className="muted">{p.logline}</p>}
                <div className="meta">
                  <span>{languageName(p.primary_language)}</span>
                  <span>{p.format_profile === "indian_base" ? "Indian format" : "Hollywood format"}</span>
                  <span>Updated {formatDateTime(p.updated_at)}</span>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}

      {cursor && (
        <p style={{ marginTop: 16 }}>
          <button className="btn" disabled={loadingMore} onClick={async () => {
            setLoadingMore(true); await load(cursor); setLoadingMore(false);
          }}>{loadingMore ? "Loading…" : "Show more projects"}</button>
        </p>
      )}
    </main>
  );
}
