"use client";

import { useRouter } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, type Me } from "./api";

interface SessionValue {
  me: Me;
  workspace: Me["workspaces"][number];
  signOut: () => Promise<void>;
}

const SessionContext = createContext<SessionValue | null>(null);

export function useSession(): SessionValue {
  const v = useContext(SessionContext);
  if (!v) throw new Error("useSession must be used inside <RequireSession>");
  return v;
}

/** Loads the signed-in user, or sends the visitor to /login and brings them back afterwards. */
export function RequireSession({ children, fallback }: { children: ReactNode; fallback: ReactNode }) {
  const router = useRouter();
  const [me, setMe] = useState<Me | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    let live = true;
    api<Me>("/auth/me").then((m) => { if (live) setMe(m); }).catch((e: unknown) => {
      if (!live) return;
      if (e instanceof ApiError && e.status === 401) {
        const next = window.location.pathname + window.location.search;
        router.replace(`/login?next=${encodeURIComponent(next)}`);
      } else {
        setError(e instanceof ApiError ? e : new ApiError(0, "unknown", "Something went wrong."));
      }
    });
    return () => { live = false; };
  }, [router]);

  const signOut = useCallback(async () => {
    try { await api("/auth/logout", { method: "POST" }); } finally { router.replace("/login"); }
  }, [router]);

  if (error) {
    return (
      <main className="centered">
        <div className="notice notice-danger" role="alert">
          <p><strong>{error.title}</strong></p>
          {error.detail && <p>{error.detail}</p>}
          <button className="btn" onClick={() => window.location.reload()}>Try again</button>
        </div>
      </main>
    );
  }
  if (!me) return fallback;
  if (me.workspaces.length === 0) {
    return <main className="centered"><p role="alert">Your account is not a member of any workspace.</p></main>;
  }
  return (
    <SessionContext.Provider value={{ me, workspace: me.workspaces[0], signOut }}>{children}</SessionContext.Provider>
  );
}

/** Only allow same-app relative paths as post-login destinations (no open redirects). */
export function safeNext(raw: string | null): string {
  if (!raw || !raw.startsWith("/") || raw.startsWith("//") || raw.startsWith("/\\")) return "/projects";
  return raw;
}
