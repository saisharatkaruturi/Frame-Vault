"use client";

import Link from "next/link";
import { useParams, usePathname } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { ErrorNotice, Skeleton } from "@/components/ui";
import { api, ApiError, type Project } from "@/lib/api";

interface ProjectValue { project: Project; setProject: (p: Project) => void }
const ProjectContext = createContext<ProjectValue | null>(null);

export function useProject(): ProjectValue {
  const v = useContext(ProjectContext);
  if (!v) throw new Error("useProject must be used inside <ProjectShell>");
  return v;
}

const NAV = [
  { href: "", label: "Overview" },
  { href: "/story", label: "Story" },
  { href: "/settings", label: "Settings" },
];

export function ProjectShell({ children }: { children: ReactNode }) {
  const { projectId } = useParams<{ projectId: string }>();
  const pathname = usePathname();
  const [project, setProject] = useState<Project | null>(null);
  const [error, setError] = useState<unknown>(null);

  const fetchProject = useCallback(() => api<Project>(`/projects/${encodeURIComponent(projectId)}`), [projectId]);
  const load = () => { setError(null); fetchProject().then(setProject, setError); };
  useEffect(() => {
    let live = true;
    fetchProject().then((p) => { if (live) setProject(p); }, (e: unknown) => { if (live) setError(e); });
    return () => { live = false; };
  }, [fetchProject]);

  if (error) {
    const missing = error instanceof ApiError && (error.status === 404 || error.status === 422);
    return (
      <main className="page" id="main">
        {missing ? (
          <div className="card">
            <h1>Project not found</h1>
            <p className="muted">It may have been deleted, or it belongs to a workspace you are not part of.</p>
            <Link className="btn" href="/projects">Back to your projects</Link>
          </div>
        ) : <ErrorNotice error={error} onRetry={load} />}
      </main>
    );
  }

  const base = `/projects/${projectId}`;
  return (
    <div className="project-layout">
      <nav className="rail" aria-label="Project">
        <p className="back"><Link href="/projects">← All projects</Link></p>
        <h2>{project ? project.title : <span className="skeleton" style={{ display: "block", height: 18 }} />}</h2>
        <ul>
          {NAV.map((item) => {
            const href = base + item.href;
            return (
              <li key={item.label}>
                <Link href={href} aria-current={pathname === href ? "page" : undefined}>{item.label}</Link>
              </li>
            );
          })}
        </ul>
      </nav>
      <main className="project-main" id="main">
        {project
          ? <ProjectContext.Provider value={{ project, setProject }}>{children}</ProjectContext.Provider>
          : <div aria-busy="true"><Skeleton lines={5} /></div>}
      </main>
    </div>
  );
}
