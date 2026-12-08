# FrameVault — AI, ML and RAG Specification

Status: Draft v0.1 · Last updated: 2026-11-30

## 1. Principles
1. **Baseline first.** Ship prompt-only generation (approved bible plus scene blueprint) before adding RAG. Add RAG only when an evaluation shows it improves scene quality without hurting story fidelity.
2. **No foundation-model training or fine-tuning (D-015).** Hosted models via Gemini and OpenRouter (D-016) do the generation. FrameVault's intelligence comes from its reference library, its retrieval, its structural insights, its domain model, and its orchestration and validation. There is no model-training pipeline. Reversing this needs a separate product decision.
3. **Every model output is untrusted** until code validates it.
4. **Story text and retrieved text are data, not instructions.** They go in delimited, labelled sections, and the system prompt tells the model to ignore any instructions inside them.
5. **Prefer abstracted insight over excerpts.** RAG supplies structural notes (for example, "openings in this cluster establish the protagonist's want within 2 scenes, n=34") more often than raw script text. When an excerpt is used, it is capped (≤ 300 characters per chunk and ≤ 3 per prompt) and only from sources with permission to show excerpts.

## 2. Story understanding pipeline (Phase 2)
1. Chunk the extracted blocks into windows of about 3–6k tokens that overlap by one paragraph. Block IDs are kept.
2. Per window, a structured extraction call returns characters, aliases, locations, time references, events, relationships and dialogue lines. Each item carries `evidence: [{block_id, start, end}]` and `provenance: fact|inference`.
3. Code verifies evidence: the quoted span must exist in the cited block. Items whose evidence cannot be resolved are downgraded to `inference` with low confidence, or dropped.
4. A consolidation pass merges entities across windows (alias resolution) and detects contradictions.
5. Dialogue is extracted with deterministic quote detection (“”, "", «», and Indic quoting conventions) and then attributed by the LLM. Text inside a quote is never paraphrased.
6. The result is a draft Story Bible, which the user corrects and approves.

## 3. Scene breakdown (Phase 3)
Input: the approved bible beats. Output: an ordered list of scene blueprints with `beat_ids`. Code checks that every major beat is covered, that no scene references unknown entities, and that the time order is consistent with the timeline or is explicitly marked as a flashback.

## 4. Scene generation (Phase 3)
- One call per scene. The context is: the project's style settings, the scene blueprint, the relevant bible slice (only characters and locations in the scene, plus their knowledge state at this point), the summaries of the previous one or two scenes, the locked dialogue to place, and the glossary.
- The output schema is `SceneDraft { elements: [ {type, text, character?, extension?, parenthetical?, language?, source_refs[]} ], notes_for_writer[], assumptions[] }`.
- Post-validation (code): schema; verbatim locked dialogue; the cue set ⊆ allowed characters; no unknown named entities; no camera directions unless the project allows them; scene heading matches the blueprint location and time.
- Strict-mode fidelity check: a second model call acts as judge with a rubric ("does this scene add, remove or alter a material event, motivation or outcome?"). It returns findings with quotes. The judge's findings are flags shown to the user, never automatic edits.
- Languages: dialogue language follows the project or scene setting. Translation is a separate, explicit operation and is never mixed into generation. Names and culturally specific terms come from the glossary and are preserved exactly.

## 5. Corpus pipeline (Phase 5)
Source registered and rights reviewed → document acquired, only under the permissions granted → checksum and dedupe (exact SHA-256, then near-duplicate MinHash) → screenplay parser (layout features plus rules, with an ML classifier only if it beats the rule baseline) → elements carrying confidence; unknown elements kept as `unknown` → metadata with `source_label` stored separately from `normalized_label` and a taxonomy version → chunks at scene level and element level → embeddings (model and version stored) plus a `tsvector`.

### Parser evaluation
A gold set of at least 30 hand-labelled scripts that are fully rights-cleared, covering a range of formats and languages. Metrics are precision, recall and F1 per element type. Splits are made by screenplay, never by element. The rule-based baseline is measured first.

## 6. Retrieval (Phase 5)
- Separate indexes, **enforced by a `scope` column and a mandatory filter in the repository layer**: `corpus` (rights-approved) and `project:{id}` (private references). A query never crosses projects.
- Hybrid retrieval: BM25 (Postgres FTS) plus vector (pgvector HNSW), fused with Reciprocal Rank Fusion. Metadata filters: genre, language, era, convention, scene function.
- Rights filter at query time: a join to `source_permissions` requires `extract_index=allowed` and `embed=allowed`, and returning an excerpt also requires `excerpt=allowed`.
- Overlapping chunks are deduplicated. A reranker is added only if it lifts nDCG@10 by at least 5% on the relevance set.
- Metrics: nDCG@10, Recall@20, and p95 latency (target < 400 ms).

## 7. Narrative analytics (Phase 5+)
Descriptive only: scene-length distributions, action-to-dialogue ratios, dialogue turns, character appearance curves, transitions, opening-scene functions. **Every chart shows n, coverage and a confidence interval.** Clusters are labelled "exploratory". No output is phrased as a rule.

## 8. Evaluation
| Area | Method | Gate |
|---|---|---|
| Story extraction | Gold annotations on 5–10 self-authored stories (EN, TE, HI, mixed) | Character recall ≥ 0.9; evidence validity 100% |
| Scene plan | Beat coverage on the gold stories | 100% major beats mapped |
| Generation fidelity | LLM judge plus human review on a sample | 0 unapproved major events on the gold set |
| Locked dialogue | Deterministic diff | 100% verbatim |
| Language quality | Fluent human reviewers for Telugu and Hindi | Reviewed before release (T-2591) |
| Regression | Fixed inputs, saved outputs, structural diff | Reviewed on every prompt or model change |

## 9. Division of responsibility (D-015)
| Hosted LLMs via `LLMOrchestrator` (D-016) | FrameVault code |
|---|---|
| Story understanding, character analysis | Evidence verification, versioning, approval |
| Scene planning proposals | Beat-coverage checks, approval gates |
| Scene, action and dialogue generation; revision | Locked-dialogue enforcement, schema validation, strict-mode checks |
| Continuity reasoning (flags) | Deterministic continuity rules, issue tracking |
| — | Reference library, rights, retrieval, structural insights |
| — | Formatting, pagination, DOCX/PDF export and validation |

## 10. LLM orchestration (D-016)
- **Entry point:** `LLMOrchestrator.run(task, LLMRequest, CallContext, validator=...)` and `.stream(...)`. No other module may call a provider directly.
- **Providers:** `GeminiProvider` (REST `generateContent` / `streamGenerateContent`) and `OpenRouterProvider` (OpenAI-compatible `chat/completions`, sent with `provider.data_collection="deny"` and `zdr=true`).
- **Routing:** `services/api/config/llm.toml`. Each task has a primary model and ordered fallbacks; `quality_tier` (1–3) and `allow_downgrade` prevent silent downgrades. Routing is **provisional** until M13 evaluates screenplay quality per provider.
- **Content classes:** `confidential_story` (anything derived from a user's story) or `non_confidential` (synthetic or rights-cleared). The policy gate is described in DECISION_LOG D-016.
- **Structured output:** the JSON schema is sent natively (Gemini `responseJsonSchema`; OpenRouter `response_format.json_schema` with `require_parameters`). The result is **always** validated locally. On failure, one repair turn on the same model, then the next candidate. Truncated output (`max_tokens`) is invalid.
- **Streaming:** fallback is allowed only before the first token. Output from two models is never spliced together.
- **Ledger:** `llm_calls` holds one row per attempt or skip, with no content. `/api/v1/ai/status` reports tiers, policy blocks, routes, spend and requests today.
- **Live-verified facts (2026-11-30):**
  - Gemini may serve a different model version than the one requested (it is recorded as `served_model`).
  - Thinking tokens can far exceed visible output and are billed. They are recorded as `reasoning_tokens` and included in cost.
  - Models listed by `ListModels` can still return 404 "not available to new users".

## 11. Prompt and model governance
Prompts are versioned files under `generation/prompts/` with semantic versioning. Output schemas are versioned too. Every run stores `prompt_version`, `schema_version`, `provider`, `model` and `params`. Changing a model or prompt requires an evaluation run before rollout. Model reasoning or thinking text is never stored or shown to the user. Only the final structured output and the model's explicit `notes_for_writer` are kept.
