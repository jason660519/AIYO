# AIYO — Agent Rules

Repo-wide rules for every AI assistant (Codex, Claude, Antigravity, others). Service-specific rules live in each service's own `AGENTS.md`.

## 3D site models and the /3d viewer

Before drawing or changing any site model, neighbour, option geometry, driveway/parking layout or viewer code, follow `.agents/skills/site-3d-modelling/SKILL.md`. In short:

1. Read `docs/04_quality/3d_pitfalls_register.md`.
2. Map and point-cloud landmarks come first; design geometry comes last.
3. Lot axes are per case. Never assume x points east.
4. Every new pitfall gets a register row and a guard test.
5. Public facts (NSW lot IDs, zoning, controls) are searched in the repo/case folder, then looked up; never asked of the user.

## Workspace

- Python: `uv` only. Node: `npm` only.
- `local_workspace/` is gitignored case data. Case-specific decisions go in the case's `Design_Logs/` or build report, not in repo docs.
- Recurring jobs: script in `scripts/scheduled/<task_name>/`, trigger in `.github/workflows/scheduled-<task-name>.yml`, registered in `scripts/scheduled/README.md`.
- Cost rates: read them from `packages/Australia_New_South_Wales_Shared/data/construction_costs/`. Never use a rate without a source.
- Services must not import each other (`packages/All_Countries_Shared/tests/test_import_boundaries.py`); share code through `packages/`.
