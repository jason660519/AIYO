# Contributing to AIYO

This public repository holds docs, architecture decisions, schemas, public case studies and terminology. Engine code and its engineering rules (setup, code style, testing, Ports & Adapters, adding a service, financial model templates) live in the private `jason660519/aiyo-engine` repository ([ADR-002](docs/03_architecture/adr_002_data_storage_paywall_open_core.md)).

## Development Setup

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

## Project Structure

Use the right top-level directory for your contribution so data, documentation, and executable code stay cleanly separated:

| Directory | Purpose | Typical Contributors |
| --- | --- | --- |
| `case_studies/` | Real-world DA / development application case studies (see `Adding a Case Study` below) | Planners, developers, community |
| `regulations/` | Country/jurisdiction building & planning regulation references (PDFs, Markdown guides, summaries; e.g., `regulations/AU/NSW/`, `regulations/TW/TPE/`) | Architects, planners, domain researchers |
| `scripts/` | Lightweight automation scripts (`ci/`) — see [`scripts/README.md`](scripts/README.md) | Engineers |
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

- **File & Folder Naming (Repo-wide)** — All new or renamed files and directories across the repository (including `docs/`, `scripts/`, and `_DA_Audit/` reports) must use **English ASCII names only** (no non-ASCII characters or spaces; use `snake_case` or `kebab-case`). Do **not** embed last-updated dates in filenames — record dates such as `updated_at` / `as_of` inside YAML frontmatter instead. The one exception is the terminology registries under `terminology/`, which use `<SCOPE>_TECHNICAL_TERMS_EN_TW.md` in upper snake case so the scope and the bilingual marker stay visible in the filename; see [`terminology/README.md`](terminology/README.md).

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

- **Option code**: `<type>-<storeys above ground>-<basement>[-<VARIANT>]`, set as `code` in the option's `option.json`. Basement: `B1`, `B2` or `NB` for none; leave it out while undecided. No two options of a site share a code.

| Type | Meaning | `kind` in `option.json` | `project.building_type` | Retired |
|---|---|---|---|---|
| `APT` | Apartment | `apartment` | `apartments` | |
| `STH` | Shop top housing | `shop_top_housing` | `shop_with_apartments` | |
| `BH` | Boarding house | `boarding_house` | `shared_living` | |
| `COL` | Co-living | `co_living` | `shared_living` | `CLH` |
| `CCC` | Childcare centre | `childcare` | `childcare` | `CHILDCARE` |
| `JV` | Joint venture | `joint_venture` | any | |

- **Variant**: plain capital words that say what is different, added when two options share type, storeys and basement: `STH-G7-B1-STEEL-RECTANGULAR` beside `STH-G7-B1-STEPPED`. A long name is fine; a letter or a version number such as `V14` is not. A new design gets a new variant and its own folder; `R01`, `R02` are later issues of the same design.
- **Option folder**: `Option_<option code>`. Folders and codes made before this rule stay as they are.
- **Parameter files**: the names are fixed and the folder says which option they belong to.

| File | Holds |
|---|---|
| `02_Site_Intelligence/site_parameters.json` | The lot, once for all options: address, location and `site.*` such as the boundary |
| `Option_<code>/01_Parameters/drawing_parameters.json` | The building: levels, setbacks, rooms, windows, facade materials, structural grid. The height limit too, because it follows the planning pathway |
| `Option_<code>/01_Parameters/structure_parameters.json` | Members, connections, base, roof steel and facade fixings, each with a value, unit, source and status |

  Read them in that order. An option repeats no site fact; when it uses another lot, for example joined lots, the entry gives the reason in `site_override`. `design_parameters.json` is the older file that some commands still read; do not start a new one for a new option.
- **Drawing file**: an underscore separates fields and a hyphen joins words inside a field.

```text
<address>_<option code>_<sheet number>_<sheet title>_<revision>.<ext>
64-Union-Rd-Penrith_STH-G8-NB_A-100_Ground-Floor-and-Site-Plan_R01.svg
```

Build names with `aiyo_au_nsw_cad_drawing.naming`; do not format them by hand. Sets issued before this rule keep their file names, because their QA reports record them.

- **Revit models**: `Option_<code>/05_Local_Revit_BIM/`, with `scripts/`, one folder per revision and a `README.md`. The parameter files stay the source; a script builds the model from them.

```text
<address>_<option code>_BIM_<revision>.rvt
64-Union-Rd-Penrith_STH-G7-B1-STEEL-CURTAIN-WALL_BIM_R02.rvt
```

- **Project origin**: one per site, shared by all options. State the lot corner, project north, true north and the AHD level of zero in the `README.md`, with the source of each. A level that does not come from a survey is labelled as such on the sheet.
- **Revit sheet numbers**: `<discipline>-<stage>-<series>-<sheet>`, for example `A-DA-110-000`. This is a house style, not a NSW rule.

| Part | Values |
|---|---|
| Discipline | `A` architecture, `S` structure, `L` landscape, `C` civil, `F` fire |
| Stage | `DA` development application, `CC` construction certificate |
| Series | `000` general, `100` site, `110` floor plans, `111` unit plans, `210` elevations, `310` sections and frames, `410` details, `610` schedules, `710` area diagrams, `750` shadows, `810` materials, `900` 3D views |

### Versioning

- Follow Semantic Versioning (`vMAJOR.MINOR.PATCH`).
- Manage **Web** and **Mobile** (`iOS` / `Android`) release versions independently so mobile store review cycles do not block web deployments.

### Cross-Platform UI Components & Screens

- **Shared Components**: Use English `PascalCase` across React, Swift, Kotlin, and Flutter (e.g., `PrimaryButton`, `OrderStatusBadge`, `BottomSheetModal`).
- **Screens / Pages**: Use `<Module>_<ScreenName>_<Platform>` in English (e.g., `Auth_Login_Mobile`, `Dashboard_Overview_Web`).

---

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

- [ ] Case-study folder names pass the CI naming check
- [ ] No hardcoded secrets or fallback values
- [ ] Documentation updated (if applicable)
- [ ] No AI/bot `Co-authored-by` trailers in commit messages — human collaborators whose work is reused are credited with standard `Co-authored-by: Name <email>` trailers

---

## Releasing

- AIYO ships through Git tags and GitHub Releases. There is no package registry publication.
- Follow [Semantic Versioning](#versioning), and keep the Web and Mobile (iOS / Android) release versions independent so mobile store review cycles do not block web deployments.
- Before tagging, confirm the full test suite passes and the case-study naming check is green.

---

## Getting Help

- **System architecture**: [`docs/03_architecture/`](docs/03_architecture/)
- **API specifications**: [`docs/03_architecture/api_specification/`](docs/03_architecture/api_specification/)
- **Issues**: [github.com/jason660519/AIYO/issues](https://github.com/jason660519/AIYO/issues)
