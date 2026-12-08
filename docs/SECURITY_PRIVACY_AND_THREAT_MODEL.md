# FrameVault — Security, Privacy and Threat Model

Status: Draft v0.1 · Last updated: 2026-11-30

## 1. Assets
| Asset | Sensitivity |
|---|---|
| Unpublished stories, Story Bibles, screenplays | **Critical**: core confidentiality promise |
| User credentials and sessions | Critical |
| LLM and embedding provider API keys | Critical (financial abuse) |
| Corpus documents and rights records | High (legal) |
| Audit logs | High (integrity) |

## 2. Trust boundaries
1. Browser ↔ web/API (untrusted client).
2. API ↔ worker ↔ database / object storage (internal).
3. Worker ↔ external AI providers (story content leaves our boundary; covered by provider terms).
4. Uploaded files and retrieved corpus text are **untrusted content** that flows into parsers and prompts.

## 3. Threats and mitigations (STRIDE-style)

| # | Threat | Mitigation | Phase |
|---|---|---|---|
| T1 | Cross-tenant data access (IDOR) | Every repository call scoped by `workspace_id`; a foreign workspace returns 404; authorization tests for every endpoint; RLS later | 1 |
| T2 | Credential stuffing / brute force | Argon2id; per-IP and per-account rate limits; generic errors | 1 |
| T3 | Session theft | HttpOnly, Secure, SameSite=Lax cookies; only the token hash is stored; rotated at login; expiry; revocation | 1 |
| T4 | CSRF | SameSite plus a double-submit token on state-changing requests; Origin header check | 1 |
| T5 | Malicious DOCX (zip bomb, XXE, macros, external refs) | Signature sniffing; ZIP limits checked before decompressing; reject `vbaProject.bin`; lxml with `resolve_entities=False`; never fetch external relationships; parse in a worker with memory and time limits | 1 |
| T6 | Path traversal via filenames | The storage key is a server-generated UUID; the filename is kept only as metadata and sanitized in `Content-Disposition` | 1 |
| T7 | Prompt injection in a story or corpus | Delimited data sections; the system prompt declares data untrusted; structured output only; the model has no tools that act; all output validated; locks enforced in code | 3 |
| T8 | Story content leaking through logs or telemetry | A redaction filter; content fields never logged; error trackers scrub request bodies | 1 |
| T9 | Provider key leak | Server-side only; never in the browser bundle; `.env` gitignored; secret scanning; per-environment keys | 1 |
| T10 | Runaway model spend | Per-workspace budgets; capped retries; idempotency keys stop duplicate paid calls; alerts | 3 |
| T11 | Corpus rights violation | Permission gates in code; rights filter at retrieval time; takedown propagation | 5 |
| T12 | XSS via story text in the UI | React escaping; no `dangerouslySetInnerHTML`; strict CSP | 1 |
| T13 | Insider or admin over-access | Admin reads of private documents are audited; least-privilege roles | 5 |
| T14 | Audit log tampering | Append-only table; the app role has no UPDATE or DELETE grant on it | 1 |

## 4. Privacy
- Stories are never used for training, ours or a provider's. Use provider settings with zero or minimal retention where offered, and document each provider's retention terms (T-1971).
- Data export: a user can download all of their project data (originals, bible, screenplay, exports) as a ZIP. (Phase 4)
- Deletion: deleting a project purges blobs, rows and derived data within 30 days, and audits the purge.
- Telemetry contains no content: counts, durations and error codes only.

## 5. Incident response (outline)
Detect (alerts on auth anomalies, error spikes, spend spikes) → contain (revoke keys or sessions, disable the feature) → assess scope through the audit logs → notify affected users within legal timelines (India DPDP Act 2023, GDPR if applicable) → write a postmortem.
