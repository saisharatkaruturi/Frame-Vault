# FrameVault — Product Requirements

Status: **Draft v0.1 (Phase 0)** · Owner: Product owner (the repository owner) · Last updated: 2026-11-30

## 1. Problem and outcome

Filmmakers, especially in Telugu, Hindi and English-language Indian cinema, often have a story as prose: a treatment, short story or novel chapter. Turning it into a correctly formatted screenplay by hand is slow. General-purpose chat tools make it worse in specific ways:

- They invent plot events, change endings and drift character motivations.
- They lose continuity across a feature-length script.
- They produce text with no screenplay structure, which then needs reformatting.
- They give no account of where any line came from.

**Owner's stated goal (2026-11-30):** "When we upload the story we have written, it should be able to make it into a bound script based on the many scripts present in IMSDb."

How FrameVault reads this:
- **"Bound script"** means a complete, professionally formatted screenplay: title page, standard element layout, correct pagination with (MORE)/(CONT'D), and scene numbering. This comes from the deterministic formatting engine and does not depend on any corpus.
- **"Based on the IMSDb scripts"** means the draft should follow the craft and structure of professional screenplays: how scenes open and close, how action is written, how dialogue reads. The LLM already brings general screenplay craft knowledge. A reference corpus can add measured structural guidance through RAG and analytics. That corpus is built only from sources whose rights have been reviewed (see `CORPUS_AND_DATA_RIGHTS_POLICY.md` and D-013).

**Measurable outcomes (MVP):**

| Outcome | Metric | Target (to validate with users) |
|---|---|---|
| Faster first draft | Time from upload to first complete, exported draft | < 1 working day of user effort for a 30–60 page story |
| Story preservation | Share of material source events present in the draft, with no unapproved additions | ≥ 95% coverage, 0 unapproved major events |
| Usable output | Scenes accepted without regeneration | ≥ 60% |
| Trustworthy export | Exports that reopen and pass validation | 100% (a failed export is reported, never hidden) |

## 2. Primary persona

**Writer-director (owner of the story).** Has an original story in DOCX, often mixing English with Telugu or Hindi. Wants a draft they can edit, not a finished script. Cares a great deal about creative control and confidentiality of unpublished work. Is not technical.

Secondary personas (later phases): co-writer or reviewer (read and comment), corpus administrator (internal; manages reference sources and rights).

## 3. Primary user journey

1. Sign in, then create a project with a title, languages and a format profile.
2. Upload the original story (DOCX), then preview the extracted text and see any warnings.
3. Run story analysis to get a draft Story Bible: characters, relationships, locations, timeline, beats and existing dialogue. Each item links to the source passages that support it and is labelled either *fact* or *inference*.
4. Correct and approve the Story Bible. This creates a versioned, locked baseline.
5. Generate a scene breakdown, review the beat-to-scene mapping, edit, merge, split and reorder scenes, then approve.
6. Generate scenes one at a time or in sequence. Each scene is validated for story fidelity and continuity.
7. Edit, lock, regenerate one scene or element, and compare versions.
8. Run whole-draft checks: beat coverage, continuity, setup and payoff.
9. Export DOCX or PDF in the chosen convention and paper size. The export is reopened and validated before it is offered for download.

## 4. Scope

### MVP (accepted, D-014)
The MVP must demonstrate this whole journey:
1. Upload an original story.
2. Extract and understand the story.
3. Generate an editable Story Bible.
4. Generate and review a scene-by-scene screenplay blueprint.
5. Generate screenplay scenes with proper action and dialogue.
6. Validate story fidelity, character consistency and continuity.
7. Assemble a properly formatted, paginated, bound script.
8. Export DOCX and PDF.

Also in scope: single-user workspaces, a structured editor with locks and version history, the Hollywood profile plus a configurable Indian base profile (D-007), and English, Telugu and Hindi text throughout. The upload and extraction milestone is a *technical foundation*, not the MVP.

The MVP generates scenes from a prompt-only baseline. The architecture for reference intelligence (retrieval interface, provenance, rights model) is built in from the start (D-008).

### Reference intelligence (committed roadmap, after the baseline evaluation)
Reference intelligence is a core differentiator. It means generation informed by structural patterns and craft knowledge drawn from a large, governed collection of professional screenplays. It has two parts:
- **(C) A shared corpus** of licensed, public-domain, Creative Commons and directly permissioned scripts, with strict rights verification before any ingestion.
- **(B) Private, project-scoped reference scripts** the user is authorized to use.

There is no bulk scraping of IMSDb (D-013). The work includes rights-aware hybrid RAG and corpus analytics.

### Later
Calibrated Indian profiles from owner-supplied samples; collaboration roles; admin dashboards; PDF and OCR ingestion of stories.

### Explicit non-goals
- FrameVault is not a chat interface and not an autonomous screenwriter. The filmmaker approves material changes.
- FrameVault does not scrape or redistribute screenplays without documented rights.
- FrameVault does not train or fine-tune models on user stories, by default or at all, without separate, explicit consent.
- No universal "rules of filmmaking" are derived from corpus statistics.
- No real-time multi-user co-editing in the MVP.
- No camera directions unless the user asks for them.

## 5. Default behavior (owner-approved defaults, pending confirmation)

| Setting | Default |
|---|---|
| Story preservation mode | **Strict**: no added or removed material events, no changed ending, no changed motivations without approval |
| Ambiguity handling | Flag it and ask; never invent consequential facts |
| Original dialogue | Preserved verbatim and locked unless the user unlocks it |
| Privacy | Uploads are private to the workspace; never used for training |
| Format | Hollywood profile, US Letter; A4 available |
| Language | Project-level primary language plus a list of dialogue languages; scene-level override |

## 6. Failure states (user-facing)

| Failure | What the user sees | Recovery |
|---|---|---|
| Upload rejected (type, size, macro, encrypted, corrupt) | A specific reason, with no technical stack trace | Fix the file and upload again |
| Extraction partial | Warnings listed per block (for example, text boxes or footnotes ignored) | Continue anyway, or re-upload |
| AI provider down or rate limited | The job shows "waiting to retry" with the time of the next attempt | Automatic bounded retry, plus a manual retry |
| Generated output fails validation | The scene is marked "needs attention", with the reasons | Regenerate, or edit by hand |
| Export validation failed | The export is marked failed and is not offered as a successful download | Retry; the report is attached |
| Edit conflict | "This scene changed elsewhere", with a choice of which version to keep | No silent overwrite |

## 7. Acceptance criteria (product level)

The product is accepted when a filmmaker can complete the journey in §3 end to end on a real story. That means:

- The Story Bible links every item to evidence.
- No unapproved major plot changes appear (checked against the gold test stories).
- Locked scenes and dialogue never change automatically.
- Exports reopen and pass validation in all three scripts: Latin, Telugu and Devanagari.

Feature-level criteria are in the SRS and the test plan.

## 8. Telemetry (privacy-preserving)

We collect event counts and durations only: upload succeeded or failed, extraction duration, generation job status, regeneration count, export result. We never collect story text, character names or dialogue. See SRS NFR-PRIV.

## 9. Product review checklist (per release)

- [ ] Journey tested end to end by someone other than the implementer.
- [ ] Story-preservation evaluation ran on the gold stories; results recorded.
- [ ] No known critical defects, or a documented go/no-go exception.
- [ ] Rights status documented for every corpus source used.
- [ ] Known limitations published in the release notes.
