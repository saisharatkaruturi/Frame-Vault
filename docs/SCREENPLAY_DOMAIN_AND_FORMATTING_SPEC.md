# FrameVault — Screenplay Domain and Formatting Specification

Status: Draft v0.1 · Last updated: 2026-11-30

## 1. Element model (semantic, independent of layout)

```
Screenplay ─┬─ TitlePage {title, credit, author, source_material, contact, draft_date}
            └─ Scene* {id(uuid), number?, heading, elements[], locked, language_override?}
                 heading: {int_ext: INT|EXT|INT/EXT|I/E|OTHER, location, time_of_day, qualifiers[]}
                 Element {id, seq, type, text, language?, locked, origin, source_refs[]}
                   type ∈ action | character | dialogue | parenthetical | transition |
                          shot | montage_start | montage_end | intercut | flashback_marker |
                          lyric | note | centered | unknown
                   character element: {character_id, display_name, extension: V.O.|O.S.|O.C.|CONT'D|PRE-LAP|custom}
```

Elements are stored as rows. They are never stored as formatted text. Scene numbers are assigned by code at render time, or frozen once the user "locks numbering" for production.

## 2. Hollywood profile (MVP default)

| Element | US Letter (8.5×11 in) | A4 (210×297 mm) |
|---|---|---|
| Font | Courier Prime 12 pt, 6 lines/inch | same |
| Page margins | Top 1.0", bottom 1.0", left 1.5", right 1.0" | Top 25 mm, bottom 25 mm, left 38 mm, right 20 mm |
| Scene heading | Left 1.5", uppercase, 1 blank line before | same offsets |
| Action | Left 1.5", width 6.0" | Width scaled to A4 |
| Character cue | Left 3.7", uppercase | |
| Parenthetical | Left 3.1", width ~2.0" | |
| Dialogue | Left 2.5", width ~3.5" | |
| Transition | Right-aligned at 7.5", uppercase | |
| Page number | Top right, `N.`, from page 2 | |

### Pagination rules (deterministic)
- Never end a page with a scene heading or a character cue. Move it to the next page.
- Dialogue split across pages: at least 2 lines on each side; add `(MORE)` at the bottom and `CHARACTER (CONT'D)` at the top of the next page. Split only at sentence boundaries.
- Never split a parenthetical from the dialogue line that follows it.
- Action paragraphs split only at sentence boundaries, with at least 2 lines on each side.

These rules require **our own line-breaking and pagination engine**. The DOCX output then uses explicit page breaks. If Word re-flowed the text instead, the result would not be deterministic.

## 3. Indian conventions: a configurable profile system (D-007, accepted)
Indian productions use several conventions: Hollywood-style layout, two-column audio/visual layouts, and dialogue in native script or in romanized transliteration. FrameVault does **not** assume one universal Indian format. The profile engine is data-driven (versioned profile definitions), so new profiles can be added without code changes.

The **Indian (configurable) base profile** exposes these settings:
- `layout_mode`: `single_column` | `two_column_av`
- `dialogue_script`: `native` | `romanized` | `both`
- `transliteration_scheme`
- Scene-heading vocabulary (for example, INT/EXT or local-language equivalents)
- Scene numbering style
- Paper size
- Font stack per script

Its defaults are labelled **provisional** until the owner supplies sample scripts for calibration.

## 4. Multilingual rendering
- Fonts: Courier Prime (Latin), Noto Sans Mono where it exists, Noto Sans Telugu and Noto Sans Devanagari. Telugu and Devanagari have no widely used monospaced faces, so line widths for those scripts are measured with real font metrics after HarfBuzz shaping, not by counting characters.
- "One page ≈ one minute" timing is only meaningful for the Latin Courier profile. For other scripts it is shown as an estimate with a caveat.
- Font coverage check: before rendering, every grapheme cluster is checked against the profile's font stack's cmap. Missing glyphs fail the export with a list.
- DOCX: set `w:rFonts` `ascii`/`hAnsi`/`cs` and `w:lang` `bidi`/`eastAsia`/`val` per run so that Word selects the correct font for each script.
- PDF: the renderer must shape complex scripts correctly (conjuncts, vowel signs). **Phase 0 spike S-2** compares PyMuPDF `Story`/`insert_htmlbox` (HarfBuzz shaping), Typst, and LibreOffice headless DOCX→PDF. The approach is chosen by visual inspection of the Telugu and Devanagari fixtures.

## 5. Export validation
After rendering, the file is reopened and these checks run:
- **DOCX:** opens in python-docx; the paragraph count matches the element count plus structural paragraphs; text round-trips after NFC normalization; styles exist.
- **PDF:** opens in PyMuPDF; the page count matches the paginator's count; extracted text contains every scene heading; every font is embedded; Telugu and Devanagari text extracts to the expected Unicode (checked on fixtures); page size matches the profile.
- Visual regression: render page PNGs of the fixtures and compare them with approved baselines.
