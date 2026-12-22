# AIYO — Agent Rules

Repo-wide rules for every AI assistant (Codex, Claude, Antigravity, others).

## This repository is public

This repository is the public face of AIYO: product docs, architecture decisions, database schemas, public case studies and terminology. The engine (drawing, feasibility, site model and DA services, standard packs, cost data, the 3D viewer, the pitfalls register) lives in the private repository `jason660519/aiyo-engine` ([ADR-002](docs/03_architecture/adr_002_data_storage_paywall_open_core.md)).

1. Never add engine code, standard or regulation value packs, cost rates, financial model templates or case figures (yields, margins, prices) here. Engine work happens in `aiyo-engine`.
2. Links from public docs into the engine use full `https://github.com/jason660519/aiyo-engine/...` URLs and only in internal docs, never in the README.
3. Public facts (NSW lot IDs, zoning, controls) are searched in `regulations/` and the case folder first, then looked up on the official website; never asked of the user. Follow the lookup order in `regulations/README.md`. Official documents downloaded to answer a question are saved into `regulations/` and listed in its README. A decision for one site goes only in that site's case folder.

## Language

- The owner reads Traditional Chinese, but planning and building terms are never translated. Write them in English exactly as NSW uses them: setback (front, side, rear), lot width, lot size, site area, landscaped area, deep soil, FSR, GFA, building height, storey, car parking rates, visitor parking, DCP, LEP, SEPP, non-discretionary development standards, merit assessment, variation, in-fill affordable housing, low and mid-rise housing (LMR), shop top housing, residential flat building, development application (DA), Section 10.7 planning certificate, consent authority, planning pathway, and the statuses Applies, Displaced, Not applicable, Hold, Owner decision. If you are unsure how to translate a term, leave it in English.
- Write every regulation figure as: English term, value, clause, then this site's value. Example: "DCP minimum lot width 20 m (C2 5.3); this lot 17.2 m". A bare number or a Chinese rendering of the term is a defect.
- Documents that AI agents read exist in English. The Chinese copy for the owner has the same name without `.en`; the English one is canonical and both are updated together.

## Workspace

- Python: `uv` only. Node: `npm` only.
- `local_workspace/` is gitignored case data and belongs with the engine checkout.
- `database/schemas/` is the source of truth for the schema; the engine repo keeps a pinned copy.
