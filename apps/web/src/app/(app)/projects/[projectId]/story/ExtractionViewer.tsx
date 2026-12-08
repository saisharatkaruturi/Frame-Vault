"use client";

import { useCallback, useEffect, useId, useState } from "react";
import { ErrorNotice, Skeleton } from "@/components/ui";
import { api, type Block, type BlockPage, type ExtractionRun, type StoredFile } from "@/lib/api";
import { formatDateTime, SCRIPT_NAMES } from "@/lib/format";

const PAGE_SIZE = 200;
const KIND_LABEL: Record<string, string> = { heading: "Heading", list_item: "List item", table_cell: "Table cell" };
const RUN_STATUS: Record<string, string> = {
  succeeded: "Succeeded", failed: "Failed", needs_attention: "Needs attention",
};

/** Extracted blocks of one file, in reading order, with location, kind and script tags. */
export function ExtractionViewer({ file }: { file: StoredFile }) {
  const id = useId();
  const job = file.latest_job;
  const [runs, setRuns] = useState<ExtractionRun[] | null>(null);
  const [runId, setRunId] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);

  const fetchRuns = useCallback(() => api<{ items: ExtractionRun[] }>(`/files/${file.id}/extractions`), [file.id]);
  const showRuns = useCallback((items: ExtractionRun[]) => {
    setRuns(items);
    setRunId(items[0]?.id ?? null);
    setError(null);
  }, []);
  const loadRuns = async () => {
    try { showRuns((await fetchRuns()).items); } catch (e) { setError(e); }
  };

  // Reload whenever the newest job for this file changes state.
  const jobKey = job ? `${job.id}:${job.status}` : "none";
  useEffect(() => {
    let live = true;
    fetchRuns().then((r) => { if (live) showRuns(r.items); }, (e: unknown) => { if (live) setError(e); });
    return () => { live = false; };
  }, [fetchRuns, showRuns, jobKey]);

  const run = runs?.find((r) => r.id === runId) ?? null;

  if (error) return <ErrorNotice error={error} onRetry={() => void loadRuns()} />;
  if (!runs) return <div className="card" aria-busy="true"><Skeleton lines={6} /></div>;
  if (!run) {
    return (
      <div className="card">
        <h2>Extracted text</h2>
        <p className="muted">No extraction has finished for this file yet.</p>
      </div>
    );
  }

  const pages = run.provenance === "page";
  return (
    <section className="card" aria-labelledby={`${id}-h`}>
      <div className="page-header" style={{ marginBottom: 12 }}>
        <h2 id={`${id}-h`} style={{ margin: 0 }}>Extracted text</h2>
        {runs.length > 1 && (
          <label className="small row">
            Extraction
            <select value={run.id} onChange={(e) => setRunId(e.target.value)} style={{ width: "auto" }}>
              {runs.map((r, i) => (
                <option key={r.id} value={r.id}>
                  {i === 0 ? "Latest" : `#${runs.length - i}`} · {formatDateTime(r.finished_at)} · {RUN_STATUS[r.status] ?? r.status}
                </option>
              ))}
            </select>
          </label>
        )}
      </div>
      <p className="small muted">
        {pages
          ? "Locations are PDF page numbers."
          : "Word and text files have no fixed pages, so locations are paragraph numbers."}
        {" "}{String(run.stats.blocks ?? 0)} blocks · {String(run.stats.characters ?? 0)} characters
      </p>
      {run.warnings.length > 0 && <Warnings warnings={run.warnings} />}
      {run.status === "failed" && <div className="notice notice-danger"><p>This extraction failed ({run.error_code}).</p></div>}
      <BlockList key={run.id} runId={run.id} pages={pages} />
    </section>
  );
}

function Warnings({ warnings }: { warnings: ExtractionRun["warnings"] }) {
  return (
    <div className="notice notice-warning" style={{ marginBottom: 16 }}>
      <p><strong>Some content was not extracted</strong></p>
      <ul style={{ margin: 0, paddingLeft: 20 }}>
        {warnings.map((w, i) => (
          <li key={i}>
            {String(w.message ?? w.code)}
            {typeof w.count === "number" && w.count > 1 ? ` (${w.count})` : ""}
            {Array.isArray(w.pages) ? ` Pages: ${(w.pages as number[]).join(", ")}.` : ""}
          </li>
        ))}
      </ul>
    </div>
  );
}

function BlockList({ runId, pages }: { runId: string; pages: boolean }) {
  const [blocks, setBlocks] = useState<Block[] | null>(null);
  const [cursor, setCursor] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(false);

  const fetchPage = useCallback((after: string | null) => api<BlockPage>(
    `/extractions/${runId}/blocks?limit=${PAGE_SIZE}${after ? `&cursor=${encodeURIComponent(after)}` : ""}`), [runId]);
  const show = useCallback((page: BlockPage, after: string | null) => {
    setBlocks((prev) => (after && prev ? [...prev, ...page.items] : page.items));
    setCursor(page.next_cursor);
    setError(null);
  }, []);
  const load = async (after: string | null) => {
    setLoading(true);
    try { show(await fetchPage(after), after); } catch (e) { setError(e); } finally { setLoading(false); }
  };

  useEffect(() => {
    let live = true;
    fetchPage(null).then((p) => { if (live) show(p, null); }, (e: unknown) => { if (live) setError(e); });
    return () => { live = false; };
  }, [fetchPage, show]);

  if (error && !blocks) return <ErrorNotice error={error} onRetry={() => void load(null)} />;
  if (!blocks) return <Skeleton lines={6} />;
  if (blocks.length === 0) return <p className="muted">No text was found.</p>;

  return (
    <>
      <ol className="blocks" aria-label="Extracted blocks">
        {blocks.map((b) => {
          const where = pages && b.page_number != null ? `p. ${b.page_number}` : `¶ ${b.paragraph_index + 1}`;
          const whereLong = pages && b.page_number != null ? `Page ${b.page_number}` : `Paragraph ${b.paragraph_index + 1}`;
          return (
            <li key={b.id} className={`block block-${b.kind}`}>
              <span className="block-loc" title={whereLong}>
                <span aria-hidden="true">{where}</span><span className="sr-only">{whereLong}</span>
              </span>
              <div>
                <p className="block-text" lang={b.language_guess ?? undefined}>{b.text}</p>
                <div className="block-tags">
                  {KIND_LABEL[b.kind] && <span className="badge">{KIND_LABEL[b.kind]}</span>}
                  {b.style_name && b.kind === "paragraph" && b.style_name !== "Normal" &&
                    <span className="badge">{b.style_name}</span>}
                  {/* Script tags matter for Indic and mixed text; plain Latin needs no tag. */}
                  {b.scripts.join() !== "Latn" && b.scripts.filter((s) => s !== "Zyyy").map((s) => (
                    <span key={s} className="badge">{SCRIPT_NAMES[s] ?? s}</span>
                  ))}
                  {b.original_text != null && (
                    <span className="badge" title="Unicode characters were normalised (NFC). The original is kept.">
                      Normalised
                    </span>
                  )}
                </div>
              </div>
            </li>
          );
        })}
      </ol>
      {error ? <ErrorNotice error={error} /> : null}
      {cursor && (
        <p style={{ marginTop: 16 }}>
          <button type="button" className="btn" disabled={loading} onClick={() => void load(cursor)}>
            {loading ? "Loading…" : "Show more"}
          </button>
        </p>
      )}
    </>
  );
}
