---
name: harness-development-loop
description: Iterate on a software change through implementation, focused verification, failure diagnosis, and session evidence. Use for building, fixing, or continuing development in projects using this harness.
---

# Development loop

## When to use it

- Implement/fix/continue concrete requested behavior. Output: scoped changes, actual verification, blockers, configured journal. PR review is a separate request.
- Default to the single-agent loop below for trivial/scoped changes. Explicitly request `orchestrated mode` (for example, `$harness-development-loop orchestrated mode: <objective>`) to opt in; multiple tracks alone do not opt in.
- **Fast-Path Gate:** If a task only modifies documentation (`*.md`), comments, configuration templates, or <= 2 files with < 50 lines of non-complex changes, **DO NOT spawn subagents** (no Implementer/Verifier split). Close-out doc housekeeping (`ROADMAP.md` checkbox, in-place `docs/domain/` sync, `active/` -> `archive/` spec move) does not count against this code-complexity threshold. The current root agent performs the edit using its existing model/settings, runs `git diff --check` (and `bash -n` if shell blocks changed), logs the session, and finishes in a single pass.
- Tool selection follows the root `AGENTS.md`; load only the selected profile. Selection never opts into orchestration. On the Codex profile, explicit orchestrated mode routes to [orchestration](references/orchestration.md), [task contracts](references/task-contract.md), and the [orchestrator](agents/orchestrator.md). Other profiles retain the single-agent loop unless a supported native delegation workflow is explicitly established. In opted-in Codex sessions, retain the Tier 2 driver, configured Tier 1 mechanical workers and one tool-free Tier 3 advisory at its trigger. Those rules never replace repository instructions or Git/credential safeguards. Load role files only when dispatching that role; never fabricate delegation or silently substitute unavailable models.

## Establish the target

- Inspect actual checkout, applicable instructions/status/origin and relevant recent evidence; confirm historical claims against current state. Preserve existing work; use project tooling/tests.
- When the repo uses `docs/roadmap/ROADMAP.md` and `docs/specs/active/`, read `docs/roadmap/ROADMAP.md` and the target active spec (+ paired `.feature`, `adrs_referenced`, and only relevant `docs/domain/` sections) before decomposing work. Ignore `docs/specs/archive/` and `docs/specs/ideas/` unless explicitly named.
- **Zero-Scan Default:** NEVER scan or validate historical session records in `conversations/` or `.harness/*/sessions/` during development unless explicitly requested. Keep `python3 harness/audit.py --config harness-config.json check` fast check before logging without reading JSONL.
- Establish acceptance criteria. For wrappers/automation, read the documented command sequence first; explain necessary deviations and verify against the requested sequence.
- Ask only for material missing information while continuing independent work. Later constraints/status questions retain the original objective.
- Before branches, commits, pushes, connector publication, or cleanup, read [Git workflow](references/git-workflow.md).
- **Local-First Default:** Do not run network Git commands or preflight unless explicitly asked.

## Implement, verify, diagnose, repeat

1. Make the smallest coherent change; inspect setup for destructive effects.
2. Run focused behavioral checks; reproduce regressions and add meaningful tests when warranted. Exercise UI/integration interactions when access permits; report unverified flows.
3. Classify failures: changed code, existing behavior, environment, credentials, external dependency. Fix one coherent cause; rerun affected checks.
4. Continue authorized progress; do not repeat unchanged blockers or weaken acceptance criteria. Finish independent work and identify the required external change.
5. Inspect the final diff and run required project checks. Broaden/repeat tests only for new changes, failures, or unresolved uncertainty.

## Close the loop

- When executing a spec from `docs/specs/active/`, perform context write-back after verification passes:
  1. Check off `- [x] **SPEC-XXX**` in `docs/roadmap/ROADMAP.md` (ID-only reference; do not rewrite relative links).
  2. Update `docs/domain/` files in place (`< 200` lines each, current-state only—no changelogs or temporary bug notes) if schemas, invariants, or module boundaries changed.
  3. Fill `## Close-Out Evidence`, set YAML `status: done`, and move the spec (plus paired `.feature`) from `docs/specs/active/` to `docs/specs/archive/`.
- Report resulting behavior, actual checks/blockers; distinguish syntax, tests, health, and user flows.
- Save/verify a sanitized configured journal via the sibling session-evidence skill or project logging instructions.
- Commit/publish/deploy/message only within user authorization. Completion does not trigger scheduling or self-improvement.
