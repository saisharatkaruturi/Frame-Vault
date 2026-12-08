"use client";

import { useCallback, useEffect, useState } from "react";
import { api, type StoredFile } from "./api";

export const ACTIVE = new Set(["queued", "running"]);
const POLL_MS = 1500;

type State = { files: StoredFile[] | null; error: unknown };

/** The project's uploaded files, refreshed every 1.5 s while any extraction is queued or running. */
export function useProjectFiles(projectId: string) {
  const [state, setState] = useState<State>({ files: null, error: null });

  const fetchFiles = useCallback(
    () => api<{ items: StoredFile[] }>(`/projects/${encodeURIComponent(projectId)}/files`).then(
      (res): State => ({ files: res.items, error: null }),
      (error: unknown) => ({ files: null, error })),
    [projectId]);

  const apply = useCallback((next: State) => {
    // Keep showing the last good list if a refresh fails.
    setState((prev) => (next.error && prev.files ? { files: prev.files, error: next.error } : next));
  }, []);

  const reload = useCallback(async () => { apply(await fetchFiles()); }, [apply, fetchFiles]);

  useEffect(() => {
    let live = true;
    void fetchFiles().then((s) => { if (live) apply(s); });
    return () => { live = false; };
  }, [fetchFiles, apply]);

  const busy = !!state.files?.some((f) => f.latest_job && ACTIVE.has(f.latest_job.status));
  useEffect(() => {
    if (!busy) return;
    let live = true;
    let timer: ReturnType<typeof setTimeout>;
    const tick = () => {
      timer = setTimeout(async () => {
        const s = await fetchFiles();
        if (live) { apply(s); tick(); }
      }, POLL_MS);
    };
    tick();
    return () => { live = false; clearTimeout(timer); };
  }, [busy, fetchFiles, apply]);

  return { files: state.files, error: state.error, reload, busy };
}
