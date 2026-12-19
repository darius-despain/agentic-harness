# Project context router

This file **composes with** `agentic-harness` rather than replacing it. When running inside a harness session, follow the core `agentic-harness` startup routing and safeguards first:

1. Tool selection (`codex`, `antigravity`, `claude-code`, or `generic`)
2. `harness/CORE.md` (credential handling, local-first Git, zero-scan default, verification reporting, sanitized journal close-out)
3. Only the selected `harness/profiles/<tool>.md`
4. Optional project-local `AGENTS.local.md`

This file adds repository-specific context routing and never overrides credential (`.env*`), Git, or owner-approval safeguards.

## Context load order (lazy-loaded)

1. `docs/roadmap/ROADMAP.md` — milestone sequence, completion gates, and spec IDs.
2. Target `docs/specs/active/SPEC-XXX-*.md` + paired `.feature` (if present) and only its declared `dependencies`.
3. Referenced `docs/adr/ADR-XXX-*.md` — only IDs listed in the spec's `adrs_referenced`.
4. `docs/domain/GLOSSARY.md` and `docs/domain/ARCHITECTURE.md` — only sections covering `target_packages`.
5. Project-local `.agents/skills/` — only when triggered by the spec or task.

## Upstream snapshot rules (planning stage)

- **Ignore `docs/specs/archive/` and `docs/specs/ideas/` by default** unless the user explicitly names a specific spec ID.
- Read this file, `docs/roadmap/ROADMAP.md`, `docs/domain/`, `docs/adr/`, and `docs/specs/active/` to understand current state.
- Output new self-contained specs into `docs/specs/active/SPEC-XXX-short-title.md` (and optional `SPEC-XXX-short-title.feature`) using `docs/specs/TEMPLATE.md` and `docs/specs/TEMPLATE.feature`.
- Never reuse a spec ID. Use `status: ready` only for pre-scoped specs ready for execution; use `status: draft` when open decisions remain.

## Downstream execution and write-back rules

- Before decomposing work, read `docs/roadmap/ROADMAP.md` and list `docs/specs/active/*.md`.
- After verification passes:
  1. Check off `- [x] **SPEC-XXX**` in `docs/roadmap/ROADMAP.md` (reference specs by ID only—do not rewrite relative file paths).
  2. Update `docs/domain/GLOSSARY.md` and `docs/domain/ARCHITECTURE.md` **in place** (`< 200` lines each, current-state truth only; never append changelogs or temporary bug notes) when schemas, invariants, or module boundaries changed.
  3. Fill `## Close-Out Evidence`, set YAML `status: done`, and move the verified spec (and paired `.feature`, if present) from `docs/specs/active/` to `docs/specs/archive/`.

## Verification commands

Replace these placeholders with the repository's actual checks:

- Syntax / lint: `<lint command>`
- Tests: `<test command>`
- Diff hygiene: `git diff --check`
