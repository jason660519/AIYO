# Contributing to AIYO

## Development Setup

### Running Locally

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

Current test status: **XX unit test files** covering:

- Provider translators and format conversion

---

## Code Style

- **ESLint** — Run `npm run lint` before committing
- **Prettier** — Auto-formatted via `lint-staged` on commit (2 spaces, semicolons, double quotes, 100 char width, es5 trailing commas)
- **TypeScript** — All `src/` code uses `.ts`/`.tsx`; `open-sse/` uses `.ts`/`.js`; document with TSDoc (`@param`, `@returns`, `@throws`)
- **No `eval()`** — ESLint enforces `no-eval`, `no-implied-eval`, `no-new-func`
- **Zod validation** — Use Zod v4 schemas for all API input validation
- **File & Folder Naming (Repo-wide)** — All new or renamed files and directories across the repository (including `docs/`, `services/`, `scripts/`, and `_DA_Audit/` reports) must use **English ASCII names only** (no non-ASCII characters or spaces; use `snake_case` or `kebab-case`). Do **not** embed last-updated dates in filenames — record dates such as `updated_at` / `as_of` inside YAML frontmatter instead.

## Project Structure

Use the right top-level directory for your contribution so data, documentation, and executable code stay cleanly separated:

| Directory | Purpose | Typical Contributors |
| --- | --- | --- |
| `case study/` | Real-world DA / development application case studies (see `Adding a Case Study` below) | Planners, developers, community |
| `regulations/` | Country/jurisdiction building & planning regulation references (PDFs, Markdown guides, summaries; e.g., `regulations/AU/NSW/`, `regulations/TW/TPE/`) | Architects, planners, domain researchers |
| `packages/` | Shared executable code libraries (`src/`, `tests/`, `pyproject.toml` / `package.json`) imported by multiple services — **do not drop raw PDFs or standalone docs here** (see [`packages/README.md`](packages/README.md)) | Engineers |
| `services/` | Domain-specific services (each with its own `src/`, `docs/` for engineering SDDs, and `knowledge/` for proprietary domain baselines) | Engineers & domain leads |
| `scripts/` | Lightweight automation scripts (`ci/`, `case-studies/`, `dev/`, `release/`) — see [`scripts/README.md`](scripts/README.md) | Engineers |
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

- **English Originals**: All new original files, documentation, code comments, generated reports, and examples must be written in **English**. Keep third-party materials, official identifiers, and prescribed forms intact. Reader translations (e.g., Traditional Chinese) are generated separately via [`tools/EN to ENTW translation tools for md files/`](tools/EN%20to%20ENTW%20translation%20tools%20for%20md%20files/).
- **Abbreviations & Glossaries**: On first use in a document, write the full English term followed by its abbreviation and link to the matching entry under `terminology/` (e.g., `State Significant Development (SSD)`); use the abbreviation alone thereafter. Headings, table headers, code, and prescribed forms are exempt.

---

## Naming Conventions

### Cross-Platform Apps & Modules

Use lowercase `kebab-case` with the `aiyo-` prefix:

- `aiyo-web` (Web frontend)
- `aiyo-desktop` (Desktop app)
- `aiyo-ios` / `aiyo-android` (Mobile apps)
- `aiyo-shared` (Shared types, UI tokens, or SDKs)

### Git Repo Files vs. External Deliverables

- **Inside Git (`docs/`, `services/`, `scripts/`, `_DA_Audit/`)**: Use English ASCII names (`snake_case` or `kebab-case`) **without** dates or version numbers in filenames. Track dates (`updated_at`, `as_of`) in YAML frontmatter and versions in Git. Move retired folders into `_archive/`.
- **External Deliverables / Cloud Drive Exports** (PDF/XLSX shared with clients or councils outside Git):
  ```text
  AIYO_<DocType>_<Topic>_<YYYYMMDD>_v<MAJOR.MINOR>.<ext>
  ```
  - Standard `DocType` codes: `PRD`, `SPEC`, `API`, `UI`, `QA`, `MOM`, `DEVLOG`.
  - Example: `AIYO_PRD_MemberRegistrationFlow_20261217_v1.0.pdf`, `AIYO_API_PaymentWebhookSpec_20261217_v2.1.pdf`.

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

## Adding a Service

step 1



## Adding a Case Study

Place contributed case studies under `case study/<Collection>/<Category>/` (grouped by property type category with no spaces, e.g., `Apartments/`, `BoardingHouse/`, `Childcare/`, `DataCenter/`, `Offices/`, `ShopTop/` under `case study/AU_NSW_DA Application Case Study/`).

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

- [ ] Tests pass (`npm test`)
- [ ] Linting passes (`npm run lint`)
- [ ] Build succeeds (`npm run build`)
- [ ] TypeScript types added for new public functions and interfaces
- [ ] No hardcoded secrets or fallback values
- [ ] Error responses route through
- [ ] All inputs validated with Zod schemas
- [ ] Documentation updated (if applicable)
- [ ] No AI/bot `Co-authored-by` trailers in commit messages (Hard Rule #16) — human collaborators whose work is reused are credited with standard `Co-authored-by: Name <email>` trailers

---

## Releasing

Releases are managed via the `/generate-release` workflow. When a new GitHub Release is created, the package is **automatically published to npm** via GitHub Actions.

For VPS deploys, use `npm run build:release` (not `npm run build`) — it performs a clean
rebuild, assembles the bundle into `dist/`, and writes the `dist/BUILD_SHA` sentinel.
Then use the `/deploy-vps-*-cc` skills which rsync `dist/` to the remote `app/` directory.

---

## Getting Help

- **Architecture**: See [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)
- **API Reference**: See [`docs/reference/API_REFERENCE.md`](docs/reference/API_REFERENCE.md)
- **Security docs**: [`docs/security/CLI_TOKEN.md`](docs/security/CLI_TOKEN.md), [`docs/security/ROUTE_GUARD_TIERS.md`](docs/security/ROUTE_GUARD_TIERS.md), [`docs/security/ERROR_SANITIZATION.md`](docs/security/ERROR_SANITIZATION.md), [`docs/security/PUBLIC_CREDS.md`](docs/security/PUBLIC_CREDS.md)
- **Ops docs**: [`docs/ops/SQLITE_RUNTIME.md`](docs/ops/SQLITE_RUNTIME.md)
- **Issues**: [github.com/diegosouzapw/OmniRoute/issues](https://github.com/diegosouzapw/OmniRoute/issues)
