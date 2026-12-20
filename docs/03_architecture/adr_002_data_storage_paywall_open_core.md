---
doc_type: architecture_decision_record
id: ADR-002
title: Data Storage, Paid Downloads and Open-Core Code Split
status: Accepted (open-core split carried out 2026-12-20)
version: "1.1"
updated_at: "2026-12-20"
related: "system_architecture.md, adr_001_drawing_engine_layering.md, database/schemas/core_v1.sql"
---

# ADR-002 · Data Storage, Paid Downloads and Open-Core Code Split

## 1. Context

AIYO sells generated deliverables: 2D drawing sets (SVG, PDF, DXF), 3D models and feasibility reports with a cash-flow model. Part of each deliverable should be visible before purchase as a preview. The full files and the key fields (margins, residual land value, sale prices, unit mix, dimensions) are released only after the buyer pays.

What exists on 2026-12-20:

- [`system_architecture.md` §4](./system_architecture.md) and the CAD service [`user_input_output_guide.md` §4](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/user_input_output_guide.md) define a 1:1 mapping from `local_workspace/` to PostgreSQL plus object storage (`projects/<project_id>/...`).
- [`core_v1.sql`](../../database/schemas/core_v1.sql) has `projects`, `uploaded_assets`, `site_facts`, `design_scenarios`, `compute_jobs` and `artifacts`. It has no accounts, orders, entitlements or visibility tier.
- [PRD-R18 to PRD-R21](../01_requirements/product_requirements.md) set the payment rules: no charge when the address or sources fail, a confirmed purchase locks the quote, failed orders are retried or refunded, and one order is charged at most once.
- No AIYO cloud resources exist yet. The resume site on Vercel already publishes a redacted case study whose HTML carries only placeholders, never the real values. That is the pattern this ADR adopts.
- The GitHub repository is **public** and has no licence file. The drawing engine, feasibility workflows and financial model templates (about 19,000 lines of Python plus six `.xlsx` templates) are readable by anyone. [ADR-001 §5](./adr_001_drawing_engine_layering.md) left the hosting question open.
- A public process document listed the screening yield, FSR and margin for the 64 Union Rd study, the same figures the public case study withholds. This ADR removes them (see §6).

## 2. Decision: storage

### 2.1 One system of record

Use **Supabase in the Sydney region** (`ap-southeast-2`) for PostgreSQL, Auth and Storage. Case data about Australian sites and clients stays in Australia. Postgres holds metadata, orders and entitlements; files live in object storage. If large 3D or point-cloud egress becomes expensive, the `deliverables` bucket can move to an S3-compatible store (for example Cloudflare R2) without a schema change, because `artifacts.storage_uri` already abstracts the location.

### 2.2 Buckets

| Bucket | Access | Holds |
| --- | --- | --- |
| `previews` | Public read | Derived preview files only: low-resolution PNG sheets with a watermark and without dimensions, preview PDFs with key fields replaced by `■■■`, poster frames and approved films |
| `deliverables` | Private | Full PDF, DWG/DXF, XLSX, GLB and issued packages. Served only through short-lived signed URLs (default 5 minutes) after an entitlement check |
| `case-inputs` | Private | Buyer uploads: contracts, title, survey, photos, point clouds, Revit files. Never public, never linked from a page |

Object keys follow the existing mapping: `projects/<project_id>/scenarios/<scenario_id>/artifacts/<run_id>/<file>`.

### 2.3 Schema additions (next migration, `core_v2.sql`)

| Table / column | Purpose |
| --- | --- |
| `accounts` | Buyer identity (linked to Supabase Auth user) |
| `orders` | Quote, scope, delivery time, data cut-off and refund rules locked at purchase (PRD-R19); status `quoted → paid → delivered / refunded`; unique `payment_event_id` (PRD-R21) |
| `entitlements` | `account_id`, `project_id` or `artifact_id`, `tier`, `granted_by_order_id`, `expires_at` |
| `download_events` | Audit row per signed URL issued: who, what, when, IP |
| `artifacts.tier` | `public_preview`, `paid` or `internal` |
| `artifacts.preview_of` | Links a preview artifact to the full artifact it was derived from |

Row Level Security is on for every table. The browser never queries `deliverables` metadata it is not entitled to.

## 3. Decision: previews and redaction

1. **Redaction happens server-side, at build time.** Each run that produces a paid deliverable also produces its preview artifact. The preview file contains no hidden value at all; it is not the full file with something drawn over it.
2. **Never hide a value with CSS, an overlay or a PDF annotation.** Blur placeholders on a web page are fine only when the real value is absent from the HTML, as on the current resume case study.
3. **Field-level policy lives in the report template.** Each report or sheet type declares which fields are `public` and which are `paid` (for example: zoning and controls public; yield, GFA, margin, residual land value, sale prices, cost rates paid). The preview generator reads that declaration, so a new field defaults to `paid` until someone marks it public.
4. **Drawing previews** are raster, watermarked, without dimension strings, levels or area tables, and below print resolution. Vector files (SVG, PDF, DXF) are never public for paid sheets.
5. A guard test checks every preview artifact for numbers that appear in the paired full artifact's `paid` fields.

## 4. Decision: payment to entitlement

```
quote (PRD-R18 checks pass) ─► Stripe Checkout ─► webhook (signature verified, idempotent on event id)
      ─► orders.status = paid ─► entitlements row(s) ─► worker delivers artifacts
buyer clicks Download ─► server checks entitlement ─► signed URL (5 min) ─► download_events row
```

- The webhook runs server-side (a Supabase Edge Function or a Vercel function). It is the only writer of `orders.status = paid` and of entitlements.
- Re-downloads issue new signed URLs and never charge again (PRD-R21). Refunds revoke the entitlement.
- QA-rejected or failed orders follow PRD-R20: retry at no charge, else cancel or refund in full.

## 5. Decision: open-core code split

### 5.1 Choice

Owner decision (2026-12-20): **open-core**. The engine moves to a new **private** repository. The public repository keeps the public face (README, films, docs, schemas, public case studies, viewer) so links from the resume and marketing site keep working.

Options considered:

| Option | Result | Why not chosen / chosen |
| --- | --- | --- |
| **A. Open-core** | Private engine repo; public showcase repo | **Chosen.** Protects new engine work; public links stay valid |
| B. Whole repo private, new public showcase repo | Cleanest split | Breaks existing public links; loses the public history of the showcase |
| C. Stay public with a proprietary licence | Legal deterrent only | Anyone can still read and learn the method |

What is already public stays public: everything pushed before the split is in the public history and may have been cloned. The split protects work done from now on. The compounding assets named in [ADR-001 §2.3](./adr_001_drawing_engine_layering.md) (jurisdiction packs, pitfalls register and guard tests, the reviewed backtest set, the cost database) are created and kept private from the split onward. Public history is **not** rewritten: forks and clones would keep it anyway, and rewriting breaks every existing link.

### 5.2 What goes where

| Stays public (`jason660519/aiyo`) | Moves private (`aiyo-engine`, name to confirm) |
| --- | --- |
| `README.md`, `docs/images/` films | `packages/*_Shared/` (src, tests, templates including the financial model `.xlsx`) |
| `docs/01_requirements/`, `docs/03_architecture/` (ADRs, architecture), `docs/00_management/` | `services/*/src`, `services/*/tests`, `services/*/templates` |
| `database/schemas/`, `packages/data_format_contracts/` | Service method docs (drawing workflow, contributing sheets, feasibility process, AI engineering workflow) |
| `case_studies/` (public DA records) | `docs/04_quality/3d_pitfalls_register.md` and its guard tests |
| Films and stills exported from the viewer (`docs/images/`) | `scripts/dev/`, `scripts/scheduled/` and the cost database |
| `terminology/`, `tools/en_to_entw_translation/`, `regulations/README.md` | `.github/workflows/run-python-unit-tests.yml`, `drawing-visual-diff.yml`; `apps/sheet_catalog/` (see note) |
| Service `README.md` files (what each service does, not how) | `pyproject.toml` / `uv.lock` workspace |
| `LICENSE` (new, proprietary notice for anything not marked otherwise) | `.agents/skills/` that describe engine internals |

Note (v1.1): the sheet catalog and 3D viewer moved to the private repo. The CAD service serves it locally and its tests depend on it, so it is the engine's working UI rather than a showcase. The public repo shows its output through exported films and stills.

### 5.3 Migration plan (approved by the owner and carried out 2026-12-20)

1. **Create the private repo** `jason660519/aiyo-engine` (empty, private).
2. **Copy with history** using `git filter-repo` on a fresh clone, keeping only the "moves private" paths, and push to the private repo. This keeps blame and log for engine files.
3. **Make the private repo self-contained**: root `pyproject.toml` workspace, `uv.lock`, CI workflows, `AGENTS.md` / `CLAUDE.md` with the engine rules. Run the full test suite and visual diff there until green.
4. **Trim the public repo** in one pull request: delete the moved paths, keep stub READMEs that describe each service in plain terms, add `LICENSE`, update `AGENTS.md`, `CONTRIBUTING.md`, the documentation map and links in README and docs that pointed into moved code. Keep `check-case-study-folder-names.yml` and `check-terminology-links.yml`.
5. **Viewer**: moves with the engine (see the v1.1 note). Public pages use only exported films and stills.
6. **Local workflow**: on the Mac, clone `aiyo-engine` beside `aiyo`; `local_workspace/` moves to (or is symlinked from) the engine repo, still gitignored.
7. **Cloud sessions and CI**: add `aiyo-engine` to the project's repositories so cloud sessions can work in it. Its CI needs no extra secrets because it is self-contained.
8. **Verify**: public repo CI green; resume and README links resolve; a search of the public repo for engine module names returns nothing.

Rollback: until step 4 merges, nothing public changes. If step 4 causes problems, revert that one merge.

## 6. Private case data

- `local_workspace/` remains gitignored and is the only place case inputs live before the cloud store exists. Case-specific decisions go in the case's `Design_Logs/` or build report.
- Public pages (README, resume, marketing site) only use preview artifacts or figures the owner approved for publication. 64 Union Rd may be named publicly (owner decision 2026-12-20); its financial results and design yields may not.
- This ADR's pull request removes the screening yield, FSR and margin from [`AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md). They remain in the gitignored case folder.

## 7. Consequences

- Every deliverable type needs a declared public/paid field list and a preview generator before it can be sold.
- Engine contributions happen in the private repo; the public repo changes rarely and mainly for docs and showcase.
- Two repositories to keep in sync for contracts (`data_format_contracts`, database schemas). The public repo is the source of truth for those; the engine pins a version.
- Supabase, Stripe and storage costs begin only when the first paid flow ships. No cloud resources are created by this ADR.

## 8. Open questions

1. Private repo name (`aiyo-engine` proposed).
2. ~~Whether the 3D viewer counts as showcase or engine.~~ Resolved in v1.1: engine (private).
3. Preview resolution and watermark style per deliverable.
4. Which legal entity holds the Stripe account, and the GST treatment of digital deliverables.
