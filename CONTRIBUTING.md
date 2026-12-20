# Contributing to AIYO

## Development Setup

### Running Locally

AIYO is a Python monorepo. `uv` owns the workspace and dependencies; run everything from the repository root.

```bash
uv sync                                      # install workspace members
uv run --all-packages python -m pytest \
  packages/All_Countries_Shared/tests \
  packages/Australia_New_South_Wales_Shared/tests \
  services/AU/Australia_New_South_Wales_Property_Development_Application_Service/tests \
  services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/tests
```

The root `pyproject.toml` declares the workspace members; `uv.lock` is committed so `uv sync --locked` stays reproducible. Node is only used by the translation tooling under `tools/`.

### Git Workflow

> **NEVER commit directly to `main`.** Always use feature branches.

#### Branch Naming Rule

```text
<type>/<issue-id>-<platform>-<short-desc>
```

- `type`: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`
- `platform`: `web`, `ios`, `android`, `desktop`, `mobile`, `api`, `all`
- Examples:
  - `feat/104-web-google-login`
  - `fix/215-mobile-push-token-crash`
  - `chore/301-all-update-api-client`

#### Commit Messages (Conventional Commits)

```text
<type>(<scope>): <concise summary>
```

- Examples:
  - `feat(web-checkout): add Apple Pay button`
  - `fix(ios-auth): prevent crash on expired token at cold start`

### Pull Request Requirements

Current test status: **27 test files / 333 tests** across four suites. 330 pass offline; three stay skipped until the `sculta` binary is installed locally.

| Suite | Covers |
|---|---|
| `packages/All_Countries_Shared` | Shared intake and evidence domain, 3D massing contracts and verification, Sculta CLI adapter, import boundaries |
| `packages/Australia_New_South_Wales_Shared` | NSW public data adapters, spatial checks, land-use rule tables, council tables |
| `services/AU/Australia_New_South_Wales_Property_Development_Application_Service` | DA baseline, document set generation, gap analysis, archive review |
| `services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service` | Intake, screening, benchmarking, blind tests, NSW adapters, reporting |

New work must keep this suite green; the case-study naming check runs in CI.

---

## Code Style

- **Python** — Target 3.11+. Keep domain modules free of third-party dependencies; see [Third-Party Integration Standard](#third-party-integration-standard-ports--adapters).
- **Tests** — `unittest` style. Every suite must run offline, with no network access.
- **Contracts** — Validate every external payload against a versioned JSON Schema before use.
- **No hardcoded secrets** — Read credentials from the environment; never commit them.
- **Docstrings** — Document public functions with a short summary and its parameters and return value.
- **File & Folder Naming (Repo-wide)** — All new or renamed files and directories across the repository (including `docs/`, `services/`, `scripts/`, and `_DA_Audit/` reports) must use **English ASCII names only** (no non-ASCII characters or spaces; use `snake_case` or `kebab-case`). Do **not** embed last-updated dates in filenames — record dates such as `updated_at` / `as_of` inside YAML frontmatter instead. The one exception is the terminology registries under `terminology/`, which use `<SCOPE>_TECHNICAL_TERMS_EN_TW.md` in upper snake case so the scope and the bilingual marker stay visible in the filename; see [`terminology/README.md`](terminology/README.md).

## Project Structure

Use the right top-level directory for your contribution so data, documentation, and executable code stay cleanly separated:

| Directory | Purpose | Typical Contributors |
| --- | --- | --- |
| `case_studies/` | Real-world DA / development application case studies (see `Adding a Case Study` below) | Planners, developers, community |
| `regulations/` | Country/jurisdiction building & planning regulation references (PDFs, Markdown guides, summaries; e.g., `regulations/AU/NSW/`, `regulations/TW/TPE/`) | Architects, planners, domain researchers |
| `packages/` | Shared executable code libraries (`src/`, `tests/`, `pyproject.toml` / `package.json`) imported by multiple services — **do not drop raw PDFs or standalone docs here** (see [`packages/README.md`](packages/README.md)) | Engineers |
| `services/` | Domain-specific services (each with its own `src/`, `docs/` for engineering SDDs, and `knowledge/` for proprietary domain baselines) | Engineers & domain leads |
| `scripts/` | Lightweight automation scripts (`ci/`, `scheduled/`, `case-studies/`, `dev/`, `release/`) — see [`scripts/README.md`](scripts/README.md) | Engineers |
| `tools/` | Standalone multi-file developer utilities with their own docs or dependencies | Engineers |
| `terminology/` | Country/domain-specific building and planning glossaries (e.g., `terminology/AU/`, `terminology/TW/`) | Planners, architects, domain leads |
| `.agents/skills/` | Cross-agent workflow SOPs (`SKILL.md`) for AI coding assistants | Engineers & AI ops |

---

## Project Terminology & Statuses

### Core Hierarchy Terms

| Term | Meaning | Example |
| --- | --- | --- |
| **Project** | AIYO, the shared platform and repository | Shared access controls |
| **Product line** | A set of related user outcomes governed by one PRD | AIYO Property |
| **Service** | An outcome a user can request | Land development screening |
| **Workflow** | The ordered decisions and checks that deliver a service | Confirm parcel, check constraints, review and export |
| **Task** | One action with a verifiable result | Match parcel ID across exports |
| **Module** | A software component serving multiple workflows or products | Report exporter |
| **Case study** | A bounded real-world example with its own evidence and decisions | 64 Union Road, Penrith |

### Three Independent Status Dimensions

Record status dimensions separately rather than overloading a single label (use `Unknown` for missing evidence and `N/A` when irrelevant):

| Dimension | Allowed Values |
| --- | --- |
| **Work lifecycle** | `Proposed` / `Active` / `On Hold` / `Completed` / `Closed` / `Cancelled` |
| **Owner decision** | `Undecided` / `Under Consideration` / `Preferred` / `Alternative` / `Rejected` |
| **Deliverable status** | `Draft` / `Under Review` / `Verified` / `Approved` / `Superseded` |

---

## Language & Glossary Policy

- **English Originals**: All new original files, documentation, code comments, generated reports, and examples must be written in **English**. Keep third-party materials, official identifiers, and prescribed forms intact. Reader translations (e.g., Traditional Chinese) are generated separately via [`tools/en_to_entw_translation/`](tools/en_to_entw_translation/).
- **Bilingual terminology registries**: The registries under `terminology/` named `*_TECHNICAL_TERMS_EN_TW.md` are the one place where an English original and its Traditional Chinese counterpart sit in the same entry, because a glossary is only useful when both languages can be read side by side. Every other original stays English-only.
- **Abbreviations & Glossaries**: On first use in a document, write the full English term followed by its abbreviation and link to the matching entry in the registry that owns the term (e.g., `State Significant Development (SSD)`); use the abbreviation alone thereafter. New links use the canonical anchor `#<id>`; the legacy `#<id>-zh` anchor keeps working. See [`terminology/README.md`](terminology/README.md). Headings, table headers, code, and prescribed forms are exempt.

---

## Naming Conventions

### Cross-Platform Apps & Modules

Use lowercase `kebab-case` with the `aiyo-` prefix:

- `aiyo-web` (Web frontend)
- `aiyo-desktop` (Desktop app)
- `aiyo-ios` / `aiyo-android` (Mobile apps)
- `aiyo-shared` (Shared types, UI tokens, or SDKs)

### Git Repo Files vs. External Deliverables

- **Inside Git (`docs/`, `services/`, `scripts/`, `_DA_Audit/`)**: Use English ASCII names (`snake_case` or `kebab-case`) **without** dates or version numbers in filenames. Track dates (`updated_at`, `as_of`) in YAML frontmatter and versions in Git. Move retired folders into `_archive/`. The terminology registries are the one exception to the letter case; see [`terminology/README.md`](terminology/README.md).
- **External Deliverables / Cloud Drive Exports** (PDF/XLSX shared with clients or councils outside Git):
  ```text
  AIYO_<DocType>_<Topic>_<YYYYMMDD>_v<MAJOR.MINOR>.<ext>
  ```
  - Standard `DocType` codes: `PRD`, `SPEC`, `API`, `UI`, `QA`, `MOM`, `DEVLOG`.
  - Example: `AIYO_PRD_MemberRegistrationFlow_20261217_v1.0.pdf`, `AIYO_API_PaymentWebhookSpec_20261217_v2.1.pdf`.

### Development Options & Drawings

An option is named the same way on screens, drawings and reports:

```text
<short address> · <option code> · <description>
64 Union Rd, Penrith · STH-G8-NB · Shop top housing G+8, no basement
```

- **Option code**: `<type>-<storeys above ground>-<basement>`, set as `code` in the option's `option.json`. Types: `APT` apartment, `STH` shop top housing, `BH` boarding house, `COL` co-living, `CCC` childcare, `JV` joint venture. Basement: `B1`, `B2` or `NB` for none; leave it out while undecided.
- **Drawing file**: an underscore separates fields and a hyphen joins words inside a field.

```text
<address>_<option code>_<sheet number>_<sheet title>_<revision>.<ext>
64-Union-Rd-Penrith_STH-G8-NB_A-100_Ground-Floor-and-Site-Plan_R01.svg
```

Build names with `aiyo_au_nsw_cad_drawing.naming`; do not format them by hand. Sets issued before this rule keep their file names, because their QA reports record them.

### Financial Model Templates (`packages/All_Countries_Shared/templates/financial_models/`)

```text
{PropertyType}_{ExitStrategy}_{ModelType}.xlsx
```

- `PropertyType`: `Apartments`, `Multifamily`, `ShopTop`, `Office`, `Childcare`, `Hotel`, `Townhouse`, `MixedUse`, `BoardingHouse`, `CoLiving`
- `ExitStrategy`: `BuildToSell`, `BuildToRent`, `BuildToHold`, `BuildToOperate`, `SellAndHold`, `JointVenture`
- `ModelType`: `Feasibility_CashFlow_Model`, `Quick_Screening_Model`, `DCF_Valuation_Model`
- Do **not** include site-specific addresses or city names in shared template filenames.
- Examples: `Apartments_BuildToSell_Feasibility_CashFlow_Model.xlsx`, `ShopTop_SellAndHold_Feasibility_CashFlow_Model.xlsx`.

### Versioning

- Follow Semantic Versioning (`vMAJOR.MINOR.PATCH`).
- Manage **Web** and **Mobile** (`iOS` / `Android`) release versions independently so mobile store review cycles do not block web deployments.

### Cross-Platform UI Components & Screens

- **Shared Components**: Use English `PascalCase` across React, Swift, Kotlin, and Flutter (e.g., `PrimaryButton`, `OrderStatusBadge`, `BottomSheetModal`).
- **Screens / Pages**: Use `<Module>_<ScreenName>_<Platform>` in English (e.g., `Auth_Login_Mobile`, `Dashboard_Overview_Web`).

---

## Testing

- **Layout** — Every package and service keeps its tests in a `tests/` directory beside `src/`, named `test_<module>.py` to mirror the module under test. A test file never sits outside `tests/`, because the ignore allowlist only permits that path.
- **Style** — `unittest` (`unittest.TestCase`), so the suite runs on the standard library alone. `pytest` may act as the runner.
- **Offline** — Every test runs without network access. External engines are exercised through a Port's test double; live-endpoint tests are opt-in through an environment variable and must show a skip message naming it.
- **Fixtures** — Frozen JSON, GeoJSON, or synthetic case packs only. Never commit private case documents or client drawings as fixtures.
- **Coverage** — A new external integration ships a Port, a schema, a double, and unit tests in the same change. See [QA-001](docs/04_quality/quality_assurance.md) and [TP-001](docs/04_quality/test_plan.md).
- **Run** — From the repository root: `uv run --all-packages python -m pytest packages/All_Countries_Shared/tests services/AU/*_Service/tests`.

---

## Third-Party Integration Standard (Ports & Adapters)

Every external platform, government geodata API, commercial SDK, and external CLI tool (Sculta, Blender, NSW Spatial Services, DEA STAC, Overture Maps, future finance and valuation APIs) must integrate through a versioned Port, so core business logic never binds to a vendor. This section is the single source of truth for that pattern; it replaces the former ADR-001 document.

### Layering and Dependency Direction

| Layer | Location | May depend on | Forbidden |
|---|---|---|---|
| **Global Core & Ports** | `packages/All_Countries_Shared/src/aiyo_all_countries_shared/<domain>/` | Python stdlib and lightweight shared tooling such as `jsonschema` | Any jurisdiction package, government SDK, or vendor-specific format |
| **Jurisdiction Adapters** | `packages/<Country>_<State>_Shared/src/aiyo_<region>_shared/` | `All_Countries_Shared` plus the region-specific network and parsing libraries | Cross-region imports (NSW must never import TW) |
| **Business Services** | `services/<Country>/<ServiceName>/` | `All_Countries_Shared` plus the matching jurisdiction shared package | Calling external APIs directly (a hardwired `requests.get()` inside a workflow) |
| **External CLI Adapters** | e.g. `packages/All_Countries_Shared/src/aiyo_all_countries_shared/massing_3d/sculta_cli.py` | The Port only | Importing the external engine as a library dependency |

Every new module must satisfy the boundary check in `packages/All_Countries_Shared/tests/test_import_boundaries.py`.

### Port Contracts

- Define or reuse a Port as a `Protocol` plus a JSON Schema under `schemas/`, versioned as `contract_version` (`MAJOR.MINOR.PATCH`).
- Requests and results must round-trip their `contract_version`, `request_id` or `job_id`, and an `input_hash`, so any output can be traced back to the inputs that produced it.
- A result must separate success from failure and carry a structured `error` object instead of leaking a vendor exception.

### Anti-Corruption Layer

- Vendor-specific fields (Esri `wkid` and `esriGeometryPoint`, Overture `source_tags`, TopoExport filename formats, vendor internal codes) must be consumed inside the Adapter and converted to the AIYO standard schema. They must never cross the Port.
- Every external result must carry a `provenance` block:

| Field | Meaning |
|---|---|
| `source_id` | Data source identifier (e.g. `au-nsw-spatial-dem-5m`, `au-dea-stac-dem-2m`, `user-survey-upload`) |
| `retrieved_at` | ISO 8601 UTC retrieval time |
| `datum` | Coordinate and vertical datum (e.g. `EPSG:28356`, `AHD`, `WGS84`) |
| `vertical_accuracy_m` | Estimated vertical error in metres; use `null` when unknown, never `0` |
| `license` | Source licence (e.g. `CC BY 4.0`, `ODbL`, `Proprietary`) |
| `allowed_stages` | Design stages allowed to use the data (e.g. `["G0", "G1", "G2"]`) |

### Error Taxonomy and Fallback

- Adapters must catch low-level exceptions and map them to a standard category: `unavailable`, `rate_limited`, `auth_error`, `no_coverage`, `adapter_error`.
- Every network call must set an explicit `timeout` and a bounded number of retries with exponential backoff.
- Multi-source scenarios (for example elevation lookup) run the waterfall in the Use Case, not inside a single Adapter: user survey → government high-precision LiDAR → regional DEM → global DEM → explicitly missing.

### Offline Testing

- Core and Use Case tests run fully offline, using `doubles.py` or frozen JSON and GeoJSON fixtures.
- Tests that hit a live endpoint are opt-in through an environment variable, so external downtime cannot fail CI.
- Cache only publicly licensed data (for example CC BY 4.0 government geodata); never bulk-cache data whose terms forbid it.

### Reference Implementation

`packages/All_Countries_Shared/src/aiyo_all_countries_shared/massing_3d/` is the reference layout:

- `domain.py` — pure domain calculation and validation with **zero third-party dependencies**; it must run on the Python stdlib alone.
- `contract.py` and `schemas/` — the Port `Protocol` and strict versioned JSON Schemas.
- `use_case.py` — workflow orchestration, depending on the Port interface only.
- `doubles.py` — offline test doubles (`SuccessDouble`, `FailureDouble`).
- `sculta_cli.py` — external engine Adapter, invoked as a separate OS process so licensing and coupling stay out of the core.

### Adapter Checklist

Before adding any external API or tool Adapter, complete all five steps:

1. Define or reuse a Port in `packages/All_Countries_Shared` (`Protocol` plus JSON Schema).
2. Implement the Adapter in the matching jurisdiction package, with anti-corruption conversion and `provenance` metadata.
3. Register the endpoint, authentication method, licence, and accuracy tier in `docs/03_architecture/api_specification/`.
4. Add offline `doubles.py` and unit tests, including exception isolation and a test that no vendor field crosses the Port.
5. Run `packages/All_Countries_Shared/tests/test_import_boundaries.py` to confirm the dependency direction.

---

## Adding a Service

A service is a jurisdiction-specific business outcome. It lives at `services/<Country>/<Service_Name>/` and must ship four things:

```
services/<Country>/<Service_Name>/
  README.md          what the service delivers, and how to run it
  AGENTS.md          the operating instructions an AI agent or engineer reads first
  pyproject.toml     manifest with the workspace dependencies
  src/<package_name>/the implementation, as an importable package
  tests/             one test file per module, named test_<module>.py
  docs/              engineering design documents for this service
  knowledge/         proprietary domain baselines: regulations, matrices, references
```

Register the new service in the uv workspace by adding its path to `[tool.uv.workspace] members` in the root `pyproject.toml`, then run `uv sync`.

## Rules for a new service

- **Dependency direction**: a service may import the shared packages and its own jurisdiction package. It must never import another service, and a shared package must never import a service. The check in `packages/All_Countries_Shared/tests/test_import_boundaries.py` enforces this.
- **External integrations**: a service that reads external data implements an Adapter for a Port defined in `packages/All_Countries_Shared`. See [Third-Party Integration Standard](#third-party-integration-standard-ports--adapters).
- **Tests are mandatory**: a service ships tests in the same change as its code, and the suite must pass offline. See [Testing](#testing).
- **Documents have one home**: a service's own design belongs in `docs/`, its domain baselines in `knowledge/`, and the product-level documents in the repository `docs/` folder. See [DOC-MAP-001](docs/00_management/documentation_map.md).



## Adding a Case Study

Place contributed case studies under `case_studies/<Collection>/<Category>/` (grouped by property type category with no spaces, e.g., `Apartments/`, `BoardingHouse/`, `Childcare/`, `DataCenter/`, `Offices/`, `ShopTop/` under `case_studies/au_nsw_da_application_case_study/`).

### Folder Naming Rule

```text
{Country}_{State}_{Postcode}_{Suburb}_{StreetAddress}_{ApplyYear}_{Storeys}F_{PropertyType}_{Outcome}
```

#### Field Definitions

- **`Country`**: ISO 3166-1 alpha-2 code (e.g., `AU`, `US`, `UK`).
- **`State`**: Standard state/territory abbreviation (e.g., `NSW`, `VIC`, `QLD`).
- **`Postcode`**: Postal code (e.g., `2750`, `2760`).
- **`Suburb`**: Suburb name with `_` instead of spaces (e.g., `Penrith`, `St_Marys`).
- **`StreetAddress`**: Primary street address using full street type names (`Street`, `Road`, `Boulevard`, `Highway`, `Circuit`, etc. — do not abbreviate) with `_` instead of spaces. Merge contiguous street numbers with `-` (e.g., `14-18_Phillip_Street`). For landmark/SSD projects without a single street number, use the project name with `_` (e.g., `Atlassian_Central`).
- **`ApplyYear`**: 4-digit DA/application lodgement year (e.g., `2022`).
- **`Storeys`**: Total storeys as an Arabic numeral followed by `F` (e.g., `4F`, `10F`, `45F`), or `TBDF` for pre-DA due-diligence records without a fixed storey count.
- **`PropertyType`**: Concise English type token — e.g., `Apt`, `ShopTop`, `Townhouse`, `Office`, `Hotel`, `MixedUse`, `Office_Hotel`.
- **`Outcome`**: Standardized determination status — `Approved`, `Refused`, `Pending`, `Withdrawn`, `Surrendered`, or `TBD` (use `TBD` when the final determination outcome cannot be confirmed from available files).

#### Formatting Guidelines

- Use **English and Arabic numerals only**; use `_` as the separator both between fields and between words within a field (reserve `-` for street number ranges like `14-18`).
- Avoid spaces, commas, `&`, and redundant location/type repetition.
- Do **not** include extra metadata (developer name, zoning, site area, FSR, CIV/cost, notes) in the folder name — record those in the case folder's `README.md` using YAML frontmatter (see template below).

#### Examples

- `AU_NSW_2750_Penrith_64_Union_Road_2022_10F_Apt_Approved`
- `AU_NSW_2750_Penrith_614-632_High_Street_2021_45F_Apt_Refused`
- `AU_NSW_2760_St_Marys_14-18_Phillip_Street_2020_5F_Apt_Approved`
- `AU_NSW_2170_Liverpool_41-43_Forbes_Street_2022_8F_ShopTop_Approved`
- `AU_NSW_2000_Sydney_Atlassian_Central_2020_40F_Office_Hotel_Approved`

### Case Study `README.md` Template (YAML Frontmatter)

Every case study folder should include a `README.md` with YAML frontmatter at the top so the metadata is both human-readable on GitHub and machine-parseable for future database ingestion or index generation. Use `null` for unknown values.

```markdown
---
case_id: AU_NSW_2750_Penrith_614-632_High_Street_2026_48F_ShopTop_Pending
country: AU
state: NSW
postcode: "2750"
suburb: Penrith
street_address: 614-632 High Street
apply_year: 2026
storeys: 48
property_type: ShopTop
outcome: Pending
reference: SSD-99780457
pathway: SSD
applicant: UPG High St Pty Ltd
zoning: null
site_area_sqm: null
fsr: null
gfa_sqm: null
dwellings: null
parking_spaces: null
civ_aud: null
updated_at: "2026-12-17"
---

# 614-632 High Street, Penrith (SSD-99780457)

Brief summary of the development proposal, key planning issues, and notes on included files or modifications.
```

### Audit Reports (`_DA_Audit/`)

- Store per-case document readiness audits as `_DA_Audit/DA_Document_Readiness_Report.md` (fixed English filename, no date in filename; exactly one `.md` file per `_DA_Audit/` folder).
- Write the report in **English only** and include YAML frontmatter for audit metadata (`report_version`, `as_of`, `updated_at`, `pathway_at_lodgement`, `pathway_current`, `outcome`). Keep static site/proposal metrics in the case's `README.md` frontmatter to avoid duplication.
- Preserve the checklist headings `4.1 Present`, `4.2 Missing`, and `4.3 Needs Revision` so automated archive parsers continue to work.

---

### Pull Request Checklist

- [ ] Tests pass (`uv run --all-packages python -m pytest`)
- [ ] Case-study folder names pass the CI naming check
- [ ] No hardcoded secrets or fallback values
- [ ] Error responses route through the documented error taxonomy
- [ ] All inputs validated with a versioned JSON Schema
- [ ] Documentation updated (if applicable)
- [ ] No AI/bot `Co-authored-by` trailers in commit messages — human collaborators whose work is reused are credited with standard `Co-authored-by: Name <email>` trailers

---

## Releasing

- AIYO ships through Git tags and GitHub Releases. There is no package registry publication.
- Follow [Semantic Versioning](#versioning), and keep the Web and Mobile (iOS / Android) release versions independent so mobile store review cycles do not block web deployments.
- Before tagging, confirm the full test suite passes and the case-study naming check is green.

---

## Getting Help

- **Third-party integration rules**: [Third-Party Integration Standard](#third-party-integration-standard-ports--adapters)
- **System architecture**: [`docs/03_architecture/`](docs/03_architecture/)
- **API specifications**: [`docs/03_architecture/api_specification/`](docs/03_architecture/api_specification/)
- **Issues**: [github.com/jason660519/AIYO/issues](https://github.com/jason660519/AIYO/issues)
