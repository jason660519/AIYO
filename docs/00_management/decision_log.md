---
doc_type: decision_log
id: DEC-LOG-001
title: AIYO Owner Decision Log
status: Living
version: "1.2"
created_at: "2026-12-20T17:30+11:00"
updated_at: "2026-12-24T03:15+11:00"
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

## 2026-12-21

Covers decisions made between 2026-12-20 17:30 and 2026-12-21 05:00 AEDT.

| ID | Decision | Reason | Status | Where it took effect |
|---|---|---|---|---|
| D-2026-12-21-01 | Status update for D-2026-12-20-07, -08 and -09: the sourced cost rate table, the quarterly ABS check (first run 2027-01-30), option naming and the per-option drawing catalogue are merged. They now live in the private engine repository. | Owner said "commit, push and merge". | Accepted | PR #11; `aiyo-engine` |
| D-2026-12-21-02 | The open-core split is executed. This repository keeps docs, ADRs, schemas, case studies and terminology under a proprietary LICENSE. All code moved, with history, to the private `aiyo-engine` repository. The 3D viewer moved too, unlike ADR-002's plan, because the CAD service and its tests depend on it; this repository keeps only exported films and screenshots. | Owner go on the ADR-002 §5.3 migration plan. | Accepted | PR #12, [LICENSE](../../LICENSE) |
| D-2026-12-21-03 | On the owner's machine, engine code and the private case workspace (`local_workspace/`) live together in the `aiyo-engine` clone. The public clone keeps a shortcut so old links still resolve. | Local drawing and feasibility runs need the engine. | Accepted | Owner's machine (not in Git) |
| D-2026-12-21-04 | ADR-001 roadmap step 1 is done: the CAD service reads site facts from the case instead of hardcoding 64 Union Road, and a guard test blocks hardcoded case data. The 64 Union Road rear yard faces south (street frontage north); nine sheets that said otherwise were corrected. | Generic engine; the solar access conclusion was reversed. | Accepted | PR #13 |
| D-2026-12-21-05 | Non-compliance with the Apartment Design Guide is not, on its own, a reason to park an option. It is still reported, because councils consider it at DA. | The ADG is a guideline, not a mandatory standard. | Accepted | Case Decision Memos |
| D-2026-12-21-06 | Option reports and memos go in `<option>/04_Cloud_AI_Reports/`, as the system architecture document says; the feasibility process document was aligned to it. Option folders use English names with no spaces, matching the option code (e.g. `Option_STH-G8-NB`). | The two documents disagreed; consistent paths keep links stable. | Accepted | `aiyo-engine` PR #1 |
| D-2026-12-21-07 | Further stand-alone options for 64 Union Road are parked on sourced numbers, including the childcare option. The next question is selling the land versus a joint venture with neighbours, not another stand-alone design. | Building cost exceeds achievable value on this lot even before land cost. | Accepted | Case `Option_Childcare_Center/`, `Option_Joint_Venture/` |
| D-2026-12-21-08 | Selling versus joint venture: the analysis favours selling. Next step proposed: two written agent appraisals and an owner search for the adjoining Vista Street lots. The land value assumed in studies is under review against sales evidence. | Analysis result; the owner has not decided. | Pending owner | Case `Option_Joint_Venture/04_Cloud_AI_Reports/` |
| D-2026-12-21-09 | Each repository serves one audience: this public repository for partner engineers, the private `aiyo-engine` for the CEO view, `jason_resume` for recruiters. READMEs are written for that reader. | One clear message per audience. | Accepted | PRs #14, #15; `aiyo-engine` #2; `jason_resume` #1 |
| D-2026-12-21-10 | The product has its own website repository, `aiyo-site`, on Vercel (https://aiyo-site.vercel.app), auto-deployed from `main`. It shows no financial figures. This README's product and contact links point to it; the resume case study page remains a case study. Online payment (Supabase + Stripe per ADR-002) is phase 2. | Clients and investors need their own entry point, separate from the resume. | Accepted | PR #15; `aiyo-site` |

### Working rules added on 2026-12-21

- After a merge, only `main` stays on GitHub; merged branches are deleted.

## 2026-12-22

| ID | Decision | Why | Status | Evidence |
|---|---|---|---|---|
| D-2026-12-22-01 | Everything in `local_workspace/` stays ignored by Git and buyer uploads are never published. Only files on the showcase whitelist may be uploaded for public display. | Case folders hold third party and personal data. | Accepted | `aiyo-site` `showcase/manifest.json` |
| D-2026-12-22-02 | Public demo reports carry a disclaimer on the last page: demonstration only, readers do their own due diligence, no liability accepted so far as the law allows. | Demo output must not be relied on. | Accepted | `aiyo-site` `showcase/DISCLAIMER.txt` |
| D-2026-12-22-03 | Parking studies assume omnidirectional driverless electric vehicles (sideways travel and turning on the spot). Council acceptance is tracked as an open hold in each study. | Owner direction for AIYO projects. | Accepted | Case reports |
| D-2026-12-23-01 | Regulation questions follow one lookup order: the case regulation record, the engine rule data, the local library `regulations/`, the official website, then the owner. Every answer is written back with clause, evidence level and date so it is looked up once. | Stops repeated research and repeated mistakes. | Accepted | `aiyo-engine` `docs/02_design/regulation_lookup_flow.en.html` |
| D-2026-12-23-02 | Official regulation documents are downloaded by the agent without asking, listed in `regulations/README.md`, and a replaced version stays next to its replacement (HISTORICAL in the file name, or a `before_<date>` folder) so there is no separate archive folder. Sites that refuse automated download are not worked around; the owner downloads once. | Keeps the library current and auditable. | Accepted | `regulations/README.md` |
| D-2026-12-23-03 | Each case records its planning pathway once (for example low and mid-rise housing plus the in-fill affordable bonus) and what it displaces. Agents read that record and do not re-derive or re-ask it. A displaced control is never reported as a failure. | The pathway was lost between agents and produced false failures. | Accepted | Case `planning_pathway.json`, engine `planning_pathways.json` |
| D-2026-12-23-04 | Planning and building terms stay in English in chat, reports and AI-facing documents; every figure is written as term, value, clause, this site's value. Documents that AI agents read have an English version that is canonical. | Chinese renderings were misread as the site's own values. | Accepted | Both `AGENTS.md` files, "Language" section |

## 2026-12-24

| ID | Decision | Why | Status | Evidence |
|---|---|---|---|---|
| D-2026-12-24-01 | 2D drawing, 3D modelling and financial feasibility are separate workflows. A concept drawing or model never waits for a gate or a financial result. Formal issue still needs the survey, named reviews and the owner's go at G4. | The analysis may be wrong, and the owner may want the drawing anyway. | Accepted | ARCH-001 v1.1, PRD-001 v1.1 |
| D-2026-12-24-02 | Drawing parameters are set in layers: global, country, state and council, then case. The engine is built in that order. | One engine can serve every place, and drawings come closer to what can be built. | Accepted | `aiyo-engine` CAD service `docs/drawing_workflow.md` |
| D-2026-12-24-03 | The questions that feasibility must ask the owner are planned after the UI design. | They depend on how the UI collects answers. | Accepted | ARCH-001 v1.1 |
| D-2026-12-24-04 | Each site has one folder in the ARCH-001 layout. The earlier `input/` and `output/` template is withdrawn. | Two layouts led to several folders for one site. | Accepted | `aiyo-engine` CAD service `docs/user_input_output_guide.md` |

## 2026-12-27

| ID | Decision | Why | Status | Evidence |
|---|---|---|---|---|
| D-2026-12-27-01 | An option code may end in a plain-word variant, e.g. `STH-G7-B1-STEEL-RECTANGULAR`. The lot is written once in `02_Site_Intelligence/site_parameters.json`; members and connections go in `structure_parameters.json`; one table maps option types to `kind` and `project.building_type`. | One site has many options, and two shop top housing designs of the same size had the same code. A long, readable name is preferred to a letter. | Accepted | `CONTRIBUTING.md`, Development Options & Drawings |
