# FrameVault — UI/UX Specification

Status: Draft v0.1 · Last updated: 2026-11-30

## 1. Principles
- A professional workspace for filmmakers, not a chat window. Every AI action is a named, reviewable step with a visible status.
- The writing canvas comes first. Screenplay elements are shown as formatted text, never as markup.
- Progressive disclosure: evidence, provenance and confidence are one click away, not always visible.
- Honest status: every long operation has queued, running, succeeded, failed and needs-attention states, plus a retry action.
- The filmmaker stays in control: nothing material changes without an explicit approval action.

## 2. Sitemap

```
/login
/projects                         project list (empty state → "Create your first project")
/projects/new
/projects/:id/overview            pipeline progress, next action, warnings
/projects/:id/story               uploads, extraction preview, Story Bible (tabs: Characters, Relationships,
                                  Locations, Timeline, Beats, Dialogue, Issues)
/projects/:id/references          (Phase 5) private references + corpus browser
/projects/:id/scenes              scene breakdown board/list, beat mapping
/projects/:id/screenplay          editor
/projects/:id/continuity          issue list with evidence
/projects/:id/versions            history, compare, restore
/projects/:id/exports             export settings, history, validation reports
/projects/:id/settings            languages, format profile, preservation mode, delete project
/admin/sources | /admin/jobs | /admin/corpus | /admin/models   (role-gated, Phase 5+)
```

The project navigation is a persistent left rail with these items: Overview · Story · References · Scenes · Screenplay · Continuity · Versions · Exports. Each item shows a status dot: not started, in progress, needs attention, or done.

## 3. Key screens (wireframe descriptions)

**Overview.** A horizontal pipeline across the top: Upload → Bible → Scenes → Draft → Checks → Export. Below it is a "Next step" card with one primary button. Under that, recent activity and open warnings.

**Story → Upload and preview.** A drop zone (accepts .docx) with a progress bar and a Cancel button. After upload, a two-pane view. The left pane shows the extracted blocks in order, each with its paragraph number and style tag. The right pane shows the file facts (name, size, SHA-256 short form, extracted time) and the warnings. Primary action: "Analyze story" (Phase 2).

**Story Bible.** Tabs by entity type. Each item card shows the name or summary, a badge (`Fact` / `Inference`), confidence, and an "Evidence (3)" control that expands to the quoted source passages with jump-to-source. There are inline edit, merge and delete actions. A sticky footer shows "Draft v3 · 4 unresolved issues · Approve bible", and the Approve button is disabled while blocking issues remain.

**Scenes.** A list (default) or board grouped by act or sequence. Each row shows the scene number, the heading preview, its purpose, beats as chips, and a status. The side panel shows the full blueprint, editable. Unmapped beats are pinned at the top as warnings.

**Screenplay editor.** The center canvas uses screenplay layout (Courier Prime, profile margins). The left side has a scene navigator with lock icons. The right panel is contextual: scene blueprint, generation provenance, continuity issues for this scene. Keyboard: `Tab` / `Enter` cycle element types as in standard screenplay software; `Ctrl+L` locks a scene; `Ctrl+Z` / `Ctrl+Shift+Z` undo and redo. Locked elements show a lock glyph, and editing them asks you to unlock first.

**Exports.** Choose format, profile, paper size and language options. The history table shows each export's validation status. A failed export opens its report, and the Download button appears only after validation succeeds.

## 4. States checklist (every screen)
Loading (skeletons, never blank) · Empty (explains the next action) · Success · Error (says what happened and what to do, with the request ID available to copy) · Offline / reconnecting · Permission denied.

## 5. Design tokens (initial)

| Token | Light | Dark |
|---|---|---|
| `--bg` | #FAFAF9 | #121212 |
| `--surface` | #FFFFFF | #1C1C1C |
| `--text` | #1C1917 | #E7E5E4 |
| `--text-muted` | #57534E | #A8A29E |
| `--border` | #E7E5E4 | #2E2E2E |
| `--accent` | #9A3412 (warm rust, "film") | #FB923C |
| `--success / --warning / --danger` | #15803D / #B45309 / #B91C1C | #4ADE80 / #FBBF24 / #F87171 |

Type: UI uses Inter (or system-ui); the screenplay canvas uses Courier Prime, then Noto Sans Telugu and Noto Sans Devanagari as fallbacks. Spacing scale is 4 px. Radius is 6 px. All text and background pairs meet a 4.5:1 contrast ratio.

## 6. Accessibility
WCAG 2.2 AA. Visible `:focus-visible` rings. Every control has an accessible name. Status changes are announced through `aria-live="polite"`. Destructive dialogs trap focus and return it afterwards. Nothing depends on color alone: badges carry text. Respect `prefers-reduced-motion`. `lang` attributes are set per element when the content language differs from the UI, so Telugu and Hindi are pronounced correctly.

## 7. Responsive
Supported widths: ≥ 1280 (full), 1024–1279 (right panel collapses into a drawer), 768–1023 (left rail becomes icons only). Below 768 the app is read-only and review-only, and editing shows a "use a larger screen" note.

## 8. Destructive actions and autosave
Deleting a project requires typing its title. Unlocking a scene, deleting a scene and restoring a version all need a confirmation that describes the consequence. Autosave runs 800 ms after typing stops. The status pill reads Saved, Saving…, Offline (queued), or Conflict, which opens a resolution dialog. A `beforeunload` guard fires while unsaved changes exist.

## 9. Terminology (contextual help)
Story Bible · Beat · Scene blueprint · Lock · Strict mode · Evidence · Fact vs Inference · Format profile. Each has a tooltip with a one-sentence definition.
