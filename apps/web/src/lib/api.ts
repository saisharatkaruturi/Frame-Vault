// Thin client for the FrameVault API (same origin, proxied by next.config.ts).
// Types come from the backend's OpenAPI document: `npm run gen:api`.
import type { components } from "./api-schema";

type S = components["schemas"];
export type Me = S["MeOut"];
export type Project = S["ProjectOut"];
export type ProjectPage = S["ProjectPage"];
export type ProjectCreate = S["ProjectCreate"];
export type ProjectUpdate = S["ProjectUpdate"];
export type StoredFile = S["FileOut"];
export type Job = S["JobOut"];
export type Upload = S["UploadOut"];
export type ExtractionRun = S["ExtractionRunOut"];
export type Block = S["BlockOut"];
export type BlockPage = S["BlockPage"];

export const API = "/api/v1";
const UNSAFE = new Set(["POST", "PUT", "PATCH", "DELETE"]);

/** A problem+json error from the API (RFC 9457), or a network failure (status 0). */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    readonly title: string,
    readonly detail?: string,
    readonly requestId?: string,
    readonly fieldErrors: { loc: string[]; msg: string }[] = [],
  ) {
    super(detail ?? title);
  }
}

export function csrfToken(): string {
  const m = document.cookie.match(/(?:^|;\s*)fv_csrf=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : "";
}

export function apiHeaders(method: string, extra?: HeadersInit): Headers {
  const h = new Headers(extra);
  if (UNSAFE.has(method)) h.set("X-CSRF-Token", csrfToken());
  return h;
}

export function toApiError(status: number, body: unknown, requestId?: string | null): ApiError {
  const b = (body ?? {}) as Record<string, unknown>;
  if (typeof b.code === "string") {
    return new ApiError(status, b.code, String(b.title ?? "Request failed"),
      typeof b.detail === "string" ? b.detail : undefined,
      typeof b.request_id === "string" ? b.request_id : requestId ?? undefined,
      Array.isArray(b.errors) ? (b.errors as { loc: string[]; msg: string }[]) : []);
  }
  return new ApiError(status, "http_error", `The server answered ${status}.`, undefined, requestId ?? undefined);
}

export async function api<T>(path: string, init: { method?: string; json?: unknown; headers?: HeadersInit;
  signal?: AbortSignal } = {}): Promise<T> {
  const method = init.method ?? "GET";
  const headers = apiHeaders(method, init.headers);
  if (init.json !== undefined) headers.set("Content-Type", "application/json");
  let res: Response;
  try {
    res = await fetch(`${API}${path}`, {
      method, headers, credentials: "same-origin", cache: "no-store", signal: init.signal,
      body: init.json === undefined ? undefined : JSON.stringify(init.json),
    });
  } catch (e) {
    if ((e as Error).name === "AbortError") throw e;
    throw new ApiError(0, "network", "Cannot reach the FrameVault server.",
      "Check your connection. If you run FrameVault locally, make sure the API is running.");
  }
  if (res.status === 204) return undefined as T;
  const body = await res.json().catch(() => null);
  if (!res.ok) throw toApiError(res.status, body, res.headers.get("X-Request-ID"));
  return body as T;
}

/** Field-level messages from a 422 validation error, keyed by field name. */
export function fieldMessages(err: unknown): Record<string, string> {
  const out: Record<string, string> = {};
  if (err instanceof ApiError) {
    for (const e of err.fieldErrors) {
      const field = e.loc[e.loc.length - 1];
      if (field && !out[field]) out[field] = e.msg.replace(/^Value error, /, "");
    }
  }
  return out;
}

export function newIdempotencyKey(): string {
  return `web:${crypto.randomUUID()}`;
}
