# FrameVault

FrameVault is an AI-assisted screenplay development platform. A filmmaker uploads an original story (DOCX, PDF with a text layer, or plain text). FrameVault builds an evidence-linked Story Bible from it, plans scenes, generates scenes in a structured form under strict story preservation, checks continuity, and exports a professionally formatted screenplay as DOCX or PDF.

> **Status: Phase 1–2 workflow running in the browser.** The web app (`apps/web`, Next.js) and the API (`services/api`, FastAPI) cover sign-up and sign-in, projects, and story upload (DOCX, PDF, TXT) with extraction and an extracted-text viewer. Playwright and axe-core verify this end to end. The LLM orchestration layer exists on the backend; Story Bible and screenplay generation are not built yet. To run it, see [RUNBOOK §2](docs/OPERATIONS_AND_DEPLOYMENT_RUNBOOK.md). See [`docs/DEVELOPMENT_STATUS.md`](docs/DEVELOPMENT_STATUS.md).

The authoritative requirements are in `FrameVault_Claude_Code_Master_Prompt_3000plus_Lines.md` (Master Prompt v3.0, proposed D-017). The earlier `Screenplay_Studio_Claude_Code_Master_Specification_3000.md` is kept for history. The latest audit against v3.0 is in [`docs/REPOSITORY_AUDIT.md`](docs/REPOSITORY_AUDIT.md).

## Documentation

| Document | Purpose |
|---|---|
| [PRODUCT_REQUIREMENTS](docs/PRODUCT_REQUIREMENTS.md) | Vision, personas, scope, journeys, acceptance criteria |
| [SOFTWARE_REQUIREMENTS_SPECIFICATION](docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md) | Functional and non-functional requirements, constraints |
| [TECHNICAL_DESIGN](docs/TECHNICAL_DESIGN.md) | Architecture, modules, data flows, deployment topology |
| [UI_UX_SPECIFICATION](docs/UI_UX_SPECIFICATION.md) | Sitemap, flows, wireframes, tokens, accessibility |
| [AI_ML_RAG_SPECIFICATION](docs/AI_ML_RAG_SPECIFICATION.md) | Corpus pipeline, retrieval, prompts, generation, evaluation |
| [CORPUS_AND_DATA_RIGHTS_POLICY](docs/CORPUS_AND_DATA_RIGHTS_POLICY.md) | Source registry, permissions, takedown, provenance |
| [SCREENPLAY_DOMAIN_AND_FORMATTING_SPEC](docs/SCREENPLAY_DOMAIN_AND_FORMATTING_SPEC.md) | Element model, format profiles, multilingual rendering |
| [DATABASE_AND_API_SPECIFICATION](docs/DATABASE_AND_API_SPECIFICATION.md) | ERD, data dictionary, endpoints, authorization |
| [SECURITY_PRIVACY_AND_THREAT_MODEL](docs/SECURITY_PRIVACY_AND_THREAT_MODEL.md) | Assets, trust boundaries, threats, mitigations |
| [TEST_AND_EVALUATION_PLAN](docs/TEST_AND_EVALUATION_PLAN.md) | Test pyramid, fixtures, AI evaluation, release gates |
| [OPERATIONS_AND_DEPLOYMENT_RUNBOOK](docs/OPERATIONS_AND_DEPLOYMENT_RUNBOOK.md) | Environments, monitoring, backup, rollback |
| [ROADMAP_AND_REQUIREMENT_TRACEABILITY](docs/ROADMAP_AND_REQUIREMENT_TRACEABILITY.md) | Phases, priorities, requirement → code → test mapping |
| [DEVELOPMENT_STATUS](docs/DEVELOPMENT_STATUS.md) | What is implemented, verified, pending, blocked |
| [REPOSITORY_AUDIT](docs/REPOSITORY_AUDIT.md) | Audit against Master Prompt v3.0: status matrix, conflicts, risks, next slice |
| [DECISION_LOG](docs/DECISION_LOG.md) | Architecture decisions, both accepted and open |
