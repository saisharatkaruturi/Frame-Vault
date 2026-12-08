"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ProjectForm } from "@/components/ProjectForm";
import { api, type Project } from "@/lib/api";

export function NewProject() {
  const router = useRouter();
  return (
    <main className="page" id="main" style={{ maxWidth: 720 }}>
      <p className="small"><Link href="/projects">← All projects</Link></p>
      <h1>New project</h1>
      <p className="muted">You can change these settings later.</p>
      <ProjectForm submitLabel="Create project" busyLabel="Creating…" onSubmit={async (v) => {
        const p = await api<Project>("/projects", { method: "POST", json: { ...v, logline: v.logline || null } });
        router.push(`/projects/${p.id}/story`);
      }} />
    </main>
  );
}
