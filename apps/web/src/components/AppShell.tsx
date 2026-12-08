"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { PageSkeleton } from "@/components/ui";
import { RequireSession, useSession } from "@/lib/session";

function TopBar() {
  const { me, workspace, signOut } = useSession();
  return (
    <header className="topbar">
      <Link href="/projects" className="brand">Frame<span>Vault</span></Link>
      <span className="muted small" title="Workspace">{workspace.name}</span>
      <span className="spacer" />
      <span className="small">{me.display_name}</span>
      <button type="button" className="btn" onClick={() => void signOut()}>Sign out</button>
    </header>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <RequireSession fallback={<PageSkeleton />}>
      <a className="skip-link" href="#main">Skip to content</a>
      <TopBar />
      {children}
    </RequireSession>
  );
}
