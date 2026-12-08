# FrameVault — Corpus and Data Rights Policy

Status: Draft v0.1 · Last updated: 2026-11-30 · **This is an engineering policy, not legal advice. Every source requires review by a qualified person before ingestion.**

## 1. Rules
1. **No source is used until it is registered and its permissions are reviewed.** The default for every permission is `unknown`, which code treats as denied.
2. Permissions are recorded one at a time, because a source can allow one use and forbid another:

| Permission | Gates |
|---|---|
| `download` | fetching or receiving the material |
| `store_raw` | keeping the original file |
| `extract_index` | text extraction and keyword indexing |
| `embed` | creating vector embeddings |
| `statistical_analysis` | aggregate analytics |
| `train` | training or fine-tuning any model |
| `excerpt` | showing any verbatim text to users or in prompts |
| `redistribute` | including the material in exports or downloads |

3. Each permission record has: status (`allowed | denied | unknown | conditional`), conditions, an evidence link or a hash of a terms snapshot, the reviewer, the review date and the next review date.
4. No access controls, paywalls, CAPTCHAs, robots.txt rules or rate limits are bypassed, ever.
5. Private user uploads are private to their workspace, are never part of the corpus, and are never used for training.

## 2. Candidate sources: initial assessment

| Source | Initial status | Notes |
|---|---|---|
| **IMSDb** | **No bulk scraping (D-013). Individual titles may be added only via per-title rights clearance** | IMSDb hosts scripts whose copyright belongs to studios and writers. Hosting them does not grant FrameVault any rights. Its terms and the underlying rights would both need review, and they likely cannot be cleared at scale. Excluded by default. |
| Other script-hosting sites (Script Slug, Simply Scripts, Daily Script, etc.) | Not approved | Same issue as IMSDb. |
| Studio "For Your Consideration" PDFs | Not approved | Promotional distribution; copyrighted; no grant to index or train. |
| Cornell Movie-Dialogs Corpus and similar research datasets | Needs review | Research-oriented; derived from copyrighted scripts; licensing is unclear for commercial use. |
| Creative Commons scripts (for example, Blender Foundation open-movie scripts) | Candidate | Check the specific license (CC-BY allows broad use with attribution). The pool is small. |
| Public-domain screenplays | Candidate | Public-domain status must be verified per work and per jurisdiction (US, India). |
| Scripts licensed directly from writers or producers | Candidate | Best route for Telugu and Hindi coverage. Needs a written license that covers each permission above. |
| **Self-authored fixtures** (written for FrameVault) | **Approved** | Used for tests, evaluation and the Phase 1–4 development corpus. |
| User-uploaded private references | Project-scoped only | The user asserts their rights at upload. The file is used only within that project and is never added to the shared corpus. |

## 3. Provenance
Every corpus document stores: `source_id`, the original URL or the means of receipt, the date retrieved, the SHA-256 checksum, draft or version labels, `doc_type` (shooting script, draft, transcript, unknown), completeness, and its rights snapshot at ingestion time. Every chunk and embedding stores its document and element range.

## 4. Takedown and deletion propagation
When a takedown request or a permission revocation arrives, the source (or document) is immediately set to `disabled`. Retrieval queries exclude disabled sources at once through the query-time join. A background job then deletes, in order: embeddings, chunks, parsed elements, extracted text, raw files and analytics caches. Aggregates computed from the source are recomputed or marked stale. Every step is audited, and completion is verified by a count query that must return 0. Target: excluded from retrieval in under 1 minute; physically deleted within 30 days, including backup rotation.

## 5. Review cadence
Each approved source is re-reviewed at least every 12 months, and immediately whenever its terms change. Terms snapshots are stored and hashed so that a change can be detected.
