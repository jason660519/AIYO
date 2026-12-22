# Australian regulation library

Official documents that AIYO rules and drawings rely on. One place, one folder per kind of authority, one index. **Read this file before you look for, add or replace a document.**

**There is no archive folder.** A replaced document stays next to its replacement, and is marked as history either by `HISTORICAL` in the file name or by living in a folder named `before_<date>` (next to `current_from_<date>`). **Never cite a HISTORICAL file or a `before_` folder for a current rule.**

The folders follow the order in which Australian planning law is applied, from the state down to one council, with the national technical codes beside it:

```
EP&A Act and Regulation  >  SEPP (state)  >  LEP (council)  >  DCP (council guidance)
```

## 1. Folder map

| Folder | Holds | Authority |
|---|---|---|
| `nsw_legislation/` | The EP&A Act 1979, the EP&A Regulation 2021 and the SEPPs, as current-version whole PDFs | State law |
| `nsw_guidance/` | Department of Planning, Housing and Infrastructure guidance that is not law: `low_and_mid_rise_housing/` (the two official policy pages), `apartment_design_guide/` (Apartment Design Guide and its appendices), `other_guides/` (tree canopy, greener neighbourhoods, apartment energy efficiency) | Guidance; the Apartment Design Guide is "considered" through the Housing SEPP |
| `nsw_transport/` | Transport for NSW documents, today the Guide to Transport Impact Assessment (parking route s22A(b)) | Guidance |
| `councils/<council>/` | One council per folder. `penrith/lep/` (Penrith LEP 2010 and LEP-related papers), `penrith/dcp/current_from_2026-10-01/` (the DCP in its new structure) and `penrith/dcp/before_2026-10-01/` (the old numbering, history only), `penrith/other/` (contribution rates, DA information sheet, exempt development factsheet, work zone application). `other_councils/` holds samples from other councils | Local law and guidance |
| `national_building_code/` | `ncc_2022/`, `ncc_2025/` (the volumes), `handbooks_and_schedules/` (NCC handbooks, WaterMark schedules, modular construction), `calculators/` (ABCB energy and glazing calculators; `csv_exports/` are sheet-by-sheet exports of the workbooks) | National technical code |
| `australian_standards/` | AS and AS/NZS standards (structural, wiring, parking, access, drawing), `electrical/` (wiring rules and the NSW service and installation rules), `unofficial_translations_zh/` | National standards |
| `forms_and_samples/` | Official form templates (design verification statements) | Forms |

## 2. Where do I look? (by question)

| Question | Look in | How |
|---|---|---|
| Is a use permitted, what are zone, FSR, height, minimum lot size, heritage, flood? | `councils/<council>/lep/` | LEP clause and map values; map values come from the NSW Planning Portal for the lot |
| Setback, landscaped area, lot width, parking rates for a council | `councils/<council>/dcp/current_from_*/` | Chapter for the building type (Penrith: C2 residential, B7 transport access and parking, B11 accessibility) |
| Housing SEPP: in-fill bonus, low and mid-rise, s22A parking, s148 and s149 | `nsw_legislation/` | Search the clause number in the text of the current Housing SEPP |
| What does the Department say a SEPP means? | `nsw_guidance/` | Guidance pages; label as Official guidance |
| Apartment design (ADG parts 3 and 4) | `nsw_guidance/apartment_design_guide/` | Part number (for example 3J parking, 4D apartment size) |
| DA process and what a DA must contain | `nsw_legislation/` | EP&A Act and Regulation |
| Parking space dimensions, accessible spaces | `australian_standards/` | AS 2890.1, AS 1428.1 |
| Fire, structure, energy efficiency, glazing | `national_building_code/` | NCC volume and part number |
| Transport impact assessment | `nsw_transport/` | Guide to Transport Impact Assessment |

Before reading a document, check the rule data and the case record first (see `aiyo-engine/docs/02_design/regulation_lookup_flow.en.html`). The answer may already be stored.

## 3. Reading a document without wasting effort

1. Convert once: `pdftotext -layout "<file>.pdf" "$TMPDIR/<name>.txt"`.
2. Search the text by clause number or keyword (`grep -n`), then read only that section. Do not paste a whole PDF into a conversation.
3. Write what you found into rule data or the case record with the clause number, evidence level and date, so nobody reads it again.

## 4. Naming

`<Instrument>_<version state>_<version date>_<pages>pp_saved-<date saved>.<ext>`, for example `SEPP-Housing_2021_epi-2021-0714_CURRENT-2026-12-16_188pp_saved-2026-12-23.pdf`. The version date is the date in force, read from page 1 of the file, not the date of download. Version state is `CURRENT` or `HISTORICAL`.

## 5. Adding or replacing a document

1. Download the official source unmodified. Do not ask for approval; the agent does it.
2. Check page 1: it must be the current version (legislation files can be point-in-time versions; the first Housing SEPP copy was the May 2024 version).
3. File it in the folder above, with the naming rule.
4. If it replaces a document, leave the old one in the same folder and mark it: add `HISTORICAL-<from>_to_<to>` to its file name, or for a whole set move it into a `before_<date>` folder beside `current_from_<date>`. Keep both rows in the index.
5. Add a row to the index below (date saved, file, evidence level, source).
6. For a council, check the council's page for an Amendment notice first. Penrith renumbered its whole DCP from 2026-10-01.
7. If a site shows a robot check or refuses automated download (legislation.nsw.gov.au and AustLII do), do not work around it. Save what the allowed official pages give, note the gap in section 8, and ask the owner for a manual download only when a rule depends on it.

Files in the library are never edited. Chinese or other unofficial translations are kept apart and are never cited.

## 6. Evidence levels

- **Verified in official text**: the clause was read in the instrument or plan itself.
- **Official guidance**: read in full on a government page that summarises the instrument; the instrument's own clause number was not read.
- **Secondary source**: quoted by another document (a DA report, a search summary); confirm before relying on it.
- **Hold**: not settled; a named professional has to decide.

## 7. What does not belong here

Site decisions, owner decisions, calculations and drawings (they go in the case folder), engine code and rule data (they go in `aiyo-engine`), and secrets.

## 8. Index of documents saved on or after 2026-12-23

| Saved | File (path under `AU/`) | Evidence level | Source |
|---|---|---|---|
| 2026-12-23 | `nsw_legislation/EPandA_Act_1979_act-1979-203_CURRENT-2026-12-03_342pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 3 December 2026 |
| 2026-12-23 | `nsw_legislation/EPandA_Regulation_2021_sl-2021-0759_CURRENT-2026-12-18_322pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 18 December 2026 |
| 2026-12-23 | `nsw_legislation/SEPP-Housing_2021_epi-2021-0714_CURRENT-2026-12-16_188pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 16 December 2026. Chapter 6 low and mid rise, s22A, s148 and s149 are in this version |
| 2026-12-23 | `nsw_legislation/SEPP-Sustainable-Buildings_2022_epi-2022-0521_CURRENT-2025-10-31_25pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 31 October 2025 |
| 2026-12-23 | `nsw_legislation/SEPP-Resilience-and-Hazards_2021_epi-2021-0730_CURRENT-2023-08-04_32pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 4 August 2023 |
| 2026-12-23 | `nsw_legislation/SEPP-Transport-and-Infrastructure_2021_epi-2021-0732_CURRENT-2026-11-06_432pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 6 November 2026 |
| 2026-12-23 | `nsw_legislation/SEPP-Biodiversity-and-Conservation_2021_epi-2021-0722_CURRENT-2026-12-11_156pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 11 December 2026 |
| 2026-12-23 | `councils/penrith/lep/Penrith-LEP_2010_epi-2010-0540_CURRENT-2026-11-17_201pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 17 November 2026 |
| 2026-12-23 | `councils/penrith/dcp/current_from_2026-10-01/` (C2 Residential Development, B7 Transport access and parking, B11, B1, B5, Part A, D11 Penrith, the comparison table, the council page with the Amendment No. 18 notice) | Verified in official text | penrithcity.nsw.gov.au. D2 is now C2 and C10 is now B7 |
| 2026-12-23 | `nsw_transport/Guide_to_Transport_Impact_Assessment_TS00085_v1.1_Sep-2024_saved-2026-12-23.pdf` | Verified in official text | standards.transport.nsw.gov.au, TS 00085 version 1.1, 168 pages, in effect from 4 November 2024 |
| 2026-12-23 | `nsw_guidance/low_and_mid_rise_housing/LMR_Summary_of_key_provisions_DPHI_page-updated-2025-03-21_saved-2026-12-23` (.html and .txt) | Official guidance | planning.nsw.gov.au, summary of key provisions |
| 2026-12-23 | `nsw_guidance/low_and_mid_rise_housing/LMR_Guidance_for_industry_developers_councils_DPHI_page-updated-2025-03-21_saved-2026-12-23` (.html and .txt) | Official guidance | planning.nsw.gov.au, guidance for industry, developers and councils |

Replaced on 2026-12-23 (kept as history, never cite):

| File | Why |
|---|---|
| `nsw_legislation/Housing_SEPP_2021_epi-2021-0714_HISTORICAL-2024-05-13_to_2024-06-30_149pp_from-Google-Drive_saved-2026-12-23.pdf` and its `.txt` | The May 2024 version: no Chapter 6 and no s22A. Read for in-fill s19 and Chapter 4 ss148 and 149 |
| `councils/penrith/dcp/before_2026-10-01/` | The 2022 DCP volumes, Part B principles, F1 to F3, c1, d2, d3, d5, f4 (old chapter numbering) |
| `nsw_guidance/apartment_design_guide/residential-flat-design-code_HISTORICAL_replaced-by-the-ADG-in-2015.pdf` | The Residential Flat Design Code was replaced by the Apartment Design Guide |

## 9. Documents imported before 2026-12-23

These came in the first import and have not had a version check. Confirm the edition before relying on a figure.

- `nsw_guidance/apartment_design_guide/`: two copies of the Apartment Design Guide, both July 2015, 182 pages (the file named `_second-copy-July-2015` came from the standards folder), plus Part 4 and the DA appendices.
- `national_building_code/`: NCC 2022 and NCC 2025 volumes and handbooks, the ABCB calculators (version 1.3). Check the NCC edition in force before quoting.
- `australian_standards/`: file names with Chinese words are English originals with a Chinese label. Standards may have newer editions.
- `councils/penrith/lep/` and `councils/penrith/other/`: 2022 council papers (Amendment 4, contribution rates 2022-23, work zone application FY2022-23, DA information sheet). The LEP itself is the current version; the others are history and need a currency check.

## 10. Known gaps

None from the 2026-12-23 list. Still not saved: the Transport for NSW trip generation data (TS 00085 companion data) and any LEP map sheets (use the NSW Planning Portal for the lot).
