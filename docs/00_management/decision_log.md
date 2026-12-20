---
doc_type: decision_log
id: DEC-LOG-001
title: AIYO Owner Decision Log
status: Living
version: "1.0"
created_at: "2026-12-20T17:30+11:00"
updated_at: "2026-12-20T17:30+11:00"
author: "Claude (Anthropic, claude-opus-5-5) via Claude Code project thread, for the owner"
related: "documentation_map.md"
---

# DEC-LOG-001 · Owner Decision Log

This log records decisions the product owner made, why they were made, and where they took effect. It is the durable record that DOC-MAP-001 §2.3 item 5 asked for: developer logs under `dev-logs/` are local-only and are never committed, so they cannot be the only place a decision lives.

Rules for this file:

1. One row per decision. Append new rows; never rewrite an old one. A reversed decision gets a new row that names the row it supersedes.
2. Case-specific numbers (land price, margins, unit mix) stay in the case's `Design_Logs/` or build report. This log names the decision and points to the record.
3. Status is one of **Accepted**, **Superseded**, **Pending owner** (proposed, waiting for a go).

## 2026-12-20

| ID | Decision | Reason | Status | Where it took effect |
|---|---|---|---|---|
| D-2026-12-20-01 | Keep the 64 Union Road site address public in the repository and the README. | The owner wants the site visible so investment partners can find it. | Accepted | [README.md](../../README.md), PR #6 |
| D-2026-12-20-02 | The driveway stays on the east side of 64 Union Road. Sheet A-308 is relabelled EAST HANDOVER. | A power pole sits on the west frontage. Only the label was wrong; the geometry was already east. | Accepted | PR #6 |
| D-2026-12-20-03 | The README is a public face (linked from the owner's resume and marketing site). It is written to a professional standard and shows the two EV lift films instead of aerial screenshots. | First impression for clients and partners. | Accepted | [README.md](../../README.md), [docs/images/](../images/), PR #6 |
| D-2026-12-20-04 | The resume-site case study page publishes the 64 Union Road study with every financial figure withheld (blurred placeholders) and a contact call to action. | Show capability without giving away the paid result. | Accepted | Resume site (outside this repo) |
| D-2026-12-20-05 | The 3D viewer supports options without a basement, and the viewer pages are English only. | The shop top housing option has no basement; all deliverables are English. | Accepted | [apps/sheet_catalog/](https://github.com/jason660519/aiyo-engine/tree/main/apps/sheet_catalog), PR #7 |
| D-2026-12-20-06 | Every cost and price in a feasibility study comes from online research with a cited source (link, publication, date). Unsourced or "AI estimate" figures are not allowed. Sales comparables and the cost estimate are separate supporting reports that feed the financial model. | A paid feasibility study must be traceable. | Accepted | Case `Design_Logs/` for the shop top option |
| D-2026-12-20-07 | Keep a maintained, sourced construction cost rate table, refreshed by a quarterly check of the ABS construction price index (30 Jan, 1 May, 31 Jul, 31 Oct). The check opens a GitHub issue only when the index moves more than 2 % from the table's base date or a source is older than 13 months. | Later studies reuse sourced rates instead of re-researching, which saves tokens. | Accepted | [construction_costs/](https://github.com/jason660519/aiyo-engine/tree/main/packages/Australia_New_South_Wales_Shared/data/construction_costs), PR #11 |
| D-2026-12-20-08 | Scheduled tasks live in `scripts/scheduled/<task>/` with a registry in `scripts/scheduled/README.md`, triggered by `.github/workflows/scheduled-<task>.yml`. They run as plain scripts on GitHub Actions, with no AI calls. An unregistered scheduled workflow fails a test. | One known place for recurring jobs; they keep running when the owner's Mac is off and cost no tokens. | Accepted | [scripts/scheduled/](https://github.com/jason660519/aiyo-engine/tree/main/scripts/scheduled), PR #11 |
| D-2026-12-20-09 | Development options are named `Address · CODE · description`, e.g. `64 Union Rd, Penrith · STH-G8-NB · Shop top housing G+8, no basement`. The code is type-storeys-basement (`NB` = no basement). Drawing files are named `Address_Option_SheetNo_Sheet-Name_Rev`. The 2D catalog lists only the selected option's drawings and says so when there are none. | Names did not say which site or option a sheet belonged to, and the catalog silently fell back to the G+9 set. | Accepted | [CONTRIBUTING.md](../../CONTRIBUTING.md), PR #11 |
| D-2026-12-20-10 | Land cost for 64 Union Road studies is AUD 1.5 M. | Owner instruction; older studies used other figures. | Accepted | Case `Design_Logs/` |
| D-2026-12-20-11 | The shop top housing option STH-G8-NB is parked. | Result R03 with sourced comparables and a sourced cost estimate shows a loss even in the best case; parking and height also need planning concessions. | Accepted | Case Decision Memo R03 |
| D-2026-12-20-12 | Track tokens and elapsed time per stage (G0–G5, drawings, website) so the service fee schedule can be priced from measured cost. | Pricing basis for AIYO's service menu. | Accepted | Case Time and Token Report; draft fee schedule (not in Git) |
| D-2026-12-20-13 | Drawing engine layering per ADR-001: L0 global core and solvers, L1 country standard pack, L2 state and council, L3 model-expanded sheet sets, L4 case only. AI edits the model JSON and does visual QA; it never draws linework. | A universal engine whose moat is traceable rules, the pitfalls register and the case corpus. | Accepted | [ADR-001](../03_architecture/adr_001_drawing_engine_layering.md), PR #8 |
| D-2026-12-20-14 | Open-core: the engine (sheet generators, massing, feasibility, financial templates, cost data) moves to a private repository; the public repository keeps the README, films, docs, schemas, case studies and the viewer. Storage on Supabase (Sydney), Stripe webhook to entitlements, server-side redacted previews. | The public repo had no licence and exposed the engine and financial templates. | Accepted (direction). The private repo move is **Pending owner**. | [ADR-002](../03_architecture/adr_002_data_storage_paywall_open_core.md), PR #9 |

### Working rules set on 2026-12-20

These are how the owner wants work done, not product decisions. They are recorded here so every assistant sees them.

- "Commit and push" means: commit, push, open the pull request, and merge it to `main` once CI passes. Do not ask the owner to merge on GitHub.
- All deliverables (reports, drawings, price lists, websites) are in English.
- Any reply that mentions a file or folder gives a clickable link: a GitHub link for repository files, a full absolute path for local-only files.
