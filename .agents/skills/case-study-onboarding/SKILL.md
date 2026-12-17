---
name: case-study-onboarding
description: Onboard or normalize a DA/planning case study folder to comply with CONTRIBUTING.md naming rules. Extracts metadata from folder files/PDFs, proposes compliant folder names for user confirmation, renames folders, records extra metadata in README.md, and validates with scripts/ci/check_case_study_names.py. Use when adding, importing, or renaming case studies under `case_studies/`.
---

# Case Study Onboarding

Standardize newly contributed or legacy case study folders under `case_studies/` so they pass CI naming checks while preserving rich project metadata in each case's `README.md`.

## Workflow

### 1. Load Current Specification
- Read `CONTRIBUTING.md` (section `Adding a Case Study`) for the canonical naming rule and allowed field values.
- Check `scripts/ci/rules/<Country>.json` for country-specific `states` and `postcode_pattern` rules.

### 2. Inspect Case Folder & Extract Metadata
For each target case folder, inspect available evidence in priority order:
1. Existing `README.md` or `_DA_Audit/` report (e.g., `DA_Document_Readiness_Report.md`)
2. Manifest/notes files (e.g., `00_*.txt`)
3. Official PDFs (Notice of Determination, Conditions of Consent, Exhibition Notice, SEARs cover letter, Council Assessment Report)

Extract the required folder-name fields:
- **`Country`** / **`State`** / **`Postcode`** / **`Suburb`**: Use `_` for spaces (e.g., `St_Marys`).
- **`StreetAddress`**: Primary street address with **full street type names** (`Street`, `Road`, `Boulevard`, `Highway`, `Circuit`, etc. — never abbreviate). Merge contiguous street numbers with `-` (e.g., `14-18_Phillip_Street`).
- **`ApplyYear`**: 4-digit **lodgement** year (not determination year). Cross-check against DA numbers (e.g., `DA20-0824` → `2020`) or official exhibition/lodgement notices.
- **`Storeys`**: Total storeys as `{N}F` (e.g., `10F`).
- **`PropertyType`**: Concise English token (`Apt`, `ShopTop`, `Townhouse`, `Office`, `Hotel`, `MixedUse`, `Office_Hotel`).
- **`Outcome`**: One of `Approved`, `Refused`, `Pending` (actively under assessment), `Withdrawn`, `Surrendered`, or `TBD` (final outcome cannot be confirmed from available files).

Also collect non-name metadata for `README.md`: DA/SSD reference numbers, project/marketing name, applicant/developer, zoning, site area, FSR, CIV/cost, key dates, and related modifications.

### 3. Propose & Confirm Before Renaming
- Pre-validate every proposed name with:
  ```bash
  python3 scripts/ci/check_case_study_names.py --name <proposed_name>
  ```
- Present a concise table showing `Current Name`, `Proposed Name`, and `Evidence / Notes` (explicitly flagging any `TBD` or inferred fields).
- **Wait for user confirmation** before renaming folders.

### 4. Rename, Write `README.md`, & Update `INDEX.md`
After user approval:
1. Rename each folder (`mv`) without modifying internal files.
2. Create or update the case folder's `README.md` with YAML frontmatter matching the template in `CONTRIBUTING.md` (`Case Study README.md Template`), using `null` for unknown fields so metadata stays database-ready:
   ```markdown
   ---
   case_id: <folder_name>
   country: <Country>
   state: <State>
   postcode: "<Postcode>"
   suburb: <Suburb>
   street_address: <Street Address>
   apply_year: <YYYY>
   storeys: <N>
   property_type: <PropertyType>
   outcome: <Outcome>
   reference: <DA/SSD number or null>
   pathway: <Local DA | RSD | SSD | null>
   applicant: <Developer/Applicant or null>
   zoning: <Zone code or null>
   site_area_sqm: <Number or null>
   fsr: <Number or null>
   gfa_sqm: <Number or null>
   dwellings: <Integer or null>
   parking_spaces: <Integer or null>
   civ_aud: <Number or null>
   updated_at: "<YYYY-MM-DD>"
   ---
   ```
   Preserve any existing narrative body in `README.md` when adding frontmatter.
3. If the parent collection directory has an `INDEX.md`, add or update the case's row (keeping the table sorted by folder name) so links and metadata stay in sync.

### 5. Final Verification
Run the deterministic checker script across the target directory (or full `case_studies/` root):
```bash
python3 scripts/ci/check_case_study_names.py
```
Only report completion when all onboarded folders exit `0` (`OK`).
