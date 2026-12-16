---
name: au-nsw-da-audit
description: Audit a NSW DA/SSD case study folder against AIYO's NSW DA domain knowledge base and generate an English `_DA_Audit/DA_Document_Readiness_Report.md` with YAML frontmatter compatible with `archive.py`. Use when auditing DA document completeness, checking missing/present submission documents, or updating an existing `_DA_Audit` report.
---

# AU NSW DA Document Readiness Audit

Thin workflow SOP for running a read-only document readiness audit on a NSW DA / RSD / SSD case folder. All domain criteria live in `services/AU/Australia_New_South_Wales_Property_Development_Application_Service/knowledge/` (Single Source of Truth — do not duplicate regulatory rules here).

## Workflow

### 1. Inspect the Case Folder
- Inventory all files in the target case folder (PDFs, drawings, correspondence, consent notices, `README.md`).
- Identify address, DA/SSD reference, lodgement year, storeys, development type, and determination outcome (`Approved`, `Refused`, `Pending`, `Withdrawn`, `Surrendered`, or `TBD`).

### 2. Load Only the Relevant Knowledge Specs
Base path: `services/AU/Australia_New_South_Wales_Property_Development_Application_Service/knowledge/`
1. Read `pathway_decision_matrix.md` to classify the dual-track pathway (at lodgement vs. current rules).
2. Read **only** the matching requirements baseline:
   - Local DA / RSD → `local_da_document_requirements.md`
   - State Significant Development (SSD) → `ssd_document_requirements.md`
3. Consult `da_document_readiness_master.md` only when cross-checking refusal risk patterns or appendix conventions.

### 3. Write `_DA_Audit/DA_Document_Readiness_Report.md`
- **Filename**: Fixed English path `_DA_Audit/DA_Document_Readiness_Report.md` (never embed dates in the filename; keep exactly one `.md` file inside `_DA_Audit/`).
- **Language**: **English only** (no bilingual Part 2 section).
- **YAML Frontmatter** (audit state only — keep static site metrics like FSR, GFA, dwellings, parking in the case folder's `README.md`):
  ```yaml
  ---
  case_id: <case_folder_name>
  report_type: da_document_readiness_audit
  report_version: "1.0"
  as_of: "<YYYY-MM-DD>"
  updated_at: "<YYYY-MM-DD>"
  reference: "<DA/SSD reference or null>"
  pathway: <Local DA | RSD | SSD>
  outcome: <Approved | Refused | Pending | Withdrawn | Surrendered | TBD>
  ---
  ```
- **Required Checklist Headings** (contract enforced by `archive.py`):
  - `### 4.1 Present` (or `## 4.1 Present`)
  - `### 4.2 Missing`
  - `### 4.3 Needs Revision`
  Each section must contain at least one bullet or Markdown table row so automated archive parsing succeeds.

### 4. Verify Parser Compatibility
Validate the generated report with `archive.py`:
```bash
PYTHONPATH=services/AU/Australia_New_South_Wales_Property_Development_Application_Service/src \
  python3 -c "from pathlib import Path; from aiyo_au_nsw_development_application.baseline.archive import read_audit; print(read_audit(Path('<report_path>'))['case'])"
```
Only report completion when `read_audit()` succeeds without raising `BaselineError`.
