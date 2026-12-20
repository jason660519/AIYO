# AIYO — Agent Rules

Repo-wide rules for every AI assistant (Codex, Claude, Antigravity, others).

## This repository is public

This repository is the public face of AIYO: product docs, architecture decisions, database schemas, public case studies and terminology. The engine (drawing, feasibility, site model and DA services, standard packs, cost data, the 3D viewer, the pitfalls register) lives in the private repository `jason660519/aiyo-engine` ([ADR-002](docs/03_architecture/adr_002_data_storage_paywall_open_core.md)).

1. Never add engine code, standard or regulation value packs, cost rates, financial model templates or case figures (yields, margins, prices) here. Engine work happens in `aiyo-engine`.
2. Links from public docs into the engine use full `https://github.com/jason660519/aiyo-engine/...` URLs and only in internal docs, never in the README.
3. Public facts (NSW lot IDs, zoning, controls) are searched in the repo or case folder, then looked up; never asked of the user.

## Workspace

- Python: `uv` only. Node: `npm` only.
- `local_workspace/` is gitignored case data and belongs with the engine checkout.
- `database/schemas/` is the source of truth for the schema; the engine repo keeps a pinned copy.
