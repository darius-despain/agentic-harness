# Markdown task pilot

- Keep one project-local roadmap using [the roadmap template](../templates/roadmap.md). Record the goals, why now, ordered priorities, epics, and rough subtasks. The project owner chooses where planning files live and whether to track them in Git.
- When the owner asks for a new task, present a concise proposal using [the task template](../templates/task.md) before starting implementation. Give it a stable reference and link the relevant roadmap item when one applies. Propose priority or scope changes to the owner. A small task may live inline on the roadmap at a stable anchor if it contains the same information.
- Implementers start with the assigned task reference and this workflow. Get owner approval of the plan, intended behavior, and checks before implementation and testing. Before changing existing code, assess the affected automated tests. Record coverage and gaps, add any needed pin-down tests, and verify the baseline on the existing implementation. Rerun the same checks after the change.
- Update progress and evidence on the task. Propose follow-ups and get owner approval before acting on material tradeoffs, especially irreversible ones.
- Reviewers start from the task, including the rationale, tradeoffs, evidence, and user-runnable check. Use the existing adversarial review workflow before PR submission and task closure. Record the reviewed revision and explicit recommendations. One review can cover both gates on the same unchanged revision if it explicitly approves submission and recommends closure against acceptance criteria. Fix requested changes and re-review.
- Close after owner sign-off on the observed behavior. In the pilot, give an independent implementation session only the task reference and this entry point. Record any missing context or steps that needed clarification for future tooling.

Existing authorization remains valid across turns. Integrating and publishing an
already approved change does not start a new task or require repeating approval.

## Two-stage context layout (upstream planning -> downstream execution)

Projects adopting two-stage planning use [the context templates](../templates/context/) (scaffolded optionally with `harness/install_project.py --with-context`):

- `docs/roadmap/ROADMAP.md` — ordered milestones with `- [ ]` / `- [x]` checkboxes referencing specs by stable ID only (never fragile relative `active/`/`archive/` paths).
- `docs/domain/GLOSSARY.md` & `docs/domain/ARCHITECTURE.md` — concise, current-state truth (`< 200` lines each). Update or replace stale lines in place; never append changelogs or temporary bug notes.
- `docs/adr/` — durable architectural decisions and rationale.
- `docs/specs/active/` — dropzone for queued/in-progress specs (`SPEC-XXX-short-title.md` + optional `.feature`). Upstream planners ignore `docs/specs/archive/` and `docs/specs/ideas/` by default.
- `docs/specs/ideas/` — unscheduled ideas awaiting triage.
- `docs/specs/archive/` — completed or cancelled specs retaining close-out evidence.

Folder location plus YAML frontmatter `status:` is the single source of truth for spec state:

- **`status: ready` in `docs/specs/active/`** — pre-scoped upstream handoff; start execution directly unless ambiguous or blocked.
- **`status: draft`** — open decisions remain; clarify and obtain owner approval before edits.

### Close-out write-back (after verification passes)

1. Flip `- [ ]` to `- [x]` for the matching spec ID in `docs/roadmap/ROADMAP.md` (do not rewrite relative paths).
2. Update `docs/domain/GLOSSARY.md` and `docs/domain/ARCHITECTURE.md` in place (`< 200` lines each) when schemas, invariants, or module boundaries changed (or record `none`).
3. Fill `## Close-Out Evidence`, set YAML `status: done`, and move the verified spec (and paired `.feature`, if present) from `docs/specs/active/` to `docs/specs/archive/`.
