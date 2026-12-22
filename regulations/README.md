# Building & Planning Regulations

Reference library for raw building codes, national standards, state planning policies, local DCP/LEP documents, and official form templates.

> **Scope Boundary:**
> - **Raw regulation PDFs & reference guides** belong here (`regulations/<Country>/` or `regulations/<Country>/<State>/`).
> - **Real project DA / development case studies** belong in [`case_studies/`](../case_studies/).
> - **Executable shared code & lookup libraries** belong in [`packages/`](https://github.com/jason660519/aiyo-engine/tree/main/packages).
> - **Domain-specific services** belong in [`services/`](https://github.com/jason660519/aiyo-engine/tree/main/services).

## Current Collections

- [`AU/`](./AU/) — Australian building codes & standards (ABCB & NCC, Australian Standards, NSW DPE, Penrith DCP, official templates)

## Lookup order and filing

1. Search this folder first. Quote the clause number and say which file and version the clause came from.
2. Only when the document is not here, look it up on the official website (legislation.nsw.gov.au, planning.nsw.gov.au, the council site).
3. An official document that was downloaded to answer a question is saved here straight away, unmodified, under `<Country>/<State or body>/`, and listed in the table below. No approval is needed.
4. What was decided for one site is never written here. It goes in that site's case folder.
5. Every rule value is labelled in full with one of four evidence levels:
   - **Verified in official text**: the clause was read in the instrument or plan itself.
   - **Official guidance**: read in full on a government page that summarises the instrument (for example the Department of Planning, Housing and Infrastructure). The instrument's own clause number has not been read.
   - **Secondary source**: taken from a document that quotes the clause, such as a DA report or a search summary. Confirm before relying on it.
   - **Hold**: not settled; a named professional has to decide.
6. When a document is replaced by a newer version, the agent that downloads the new one moves the old one to `AU/_superseded/<same sub-folder>/` and notes both in the table below. Nobody asks for permission.
7. Some official sites refuse automated download (a "Just a moment" robot check). Do not try to get around it. Save what the allowed official pages give, record the gap below, and ask the owner for a manual download only when a rule depends on it.

## Added since the first import

| Saved | File (path under `AU/`; the two LMR pages are in `nsw_dpe/LMR_policy/`) | Evidence level | Source |
|---|---|---|---|
| 2026-12-23 | `nsw_dpe/LMR_policy/LMR_Summary_of_key_provisions_DPHI_page-updated-2025-03-21_saved-2026-12-23` (.html and .txt) | Official guidance | planning.nsw.gov.au, Low and Mid-Rise Housing Policy, summary of key provisions |
| 2026-12-23 | `nsw_dpe/LMR_policy/LMR_Guidance_for_industry_developers_councils_DPHI_page-updated-2025-03-21_saved-2026-12-23` (.html and .txt) | Official guidance | planning.nsw.gov.au, Low and Mid-Rise Housing Policy, guidance for industry, developers and councils |
| 2026-12-23 | `_superseded/nsw_legislation/Housing_SEPP_2021_epi-2021-0714_HISTORICAL-2024-05-13_to_2024-06-30_149pp_from-Google-Drive_saved-2026-12-23.pdf` and its `.txt` text | Verified in official text, historical version | NSW legislation website, Housing SEPP 2021 as in force 13 May to 30 June 2024, all 149 pages. Read: Chapter 2 Part 2 section 19 (in-fill standards), Chapter 4 sections 148 and 149. It has no Chapter 6 (low and mid rise) and no section 22A |
| 2026-12-23 | `all_councils/penrith_dcp/current_from_2026-10-01/` (C2 Residential Development, B7 Transport access and parking, B11, B1, B5, Part A, D11 Penrith, the council's comparison table, and the council page with the Amendment No. 18 notice) | Verified in official text | penrithcity.nsw.gov.au. Penrith DCP 2014 was renumbered in force from 1 October 2026: D2 is now C2, C10 is now B7 |
| 2026-12-23 | `_superseded/all_councils/penrith_dcp_before_2026-10-01/` (the 2022 volumes, Part B principles, F1 to F3, c1, d2, d3, d5, f4) | Superseded | Old-structure DCP, moved here when the new structure was saved |
| 2026-12-23 | `nsw_transport/Guide_to_Transport_Impact_Assessment_TS00085_v1.1_Sep-2024_saved-2026-12-23.pdf` | Verified in official text | standards.transport.nsw.gov.au, Transport for NSW, TS 00085 version 1.1, 168 pages, effective 4 November 2024 |
| 2026-12-23 | `nsw_legislation/EPandA_Act_1979_act-1979-203_CURRENT-2026-12-03_342pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 3 December 2026, accessed 23 December 2026 |
| 2026-12-23 | `nsw_legislation/EPandA_Regulation_2021_sl-2021-0759_CURRENT-2026-12-18_322pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 18 December 2026 |
| 2026-12-23 | `nsw_legislation/SEPP-Housing_2021_epi-2021-0714_CURRENT-2026-12-16_188pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 16 December 2026 (includes the amendment commencing 16 December 2026; Chapter 6 low and mid rise and section 148 are in this version, unlike the 2024 historical copy above) |
| 2026-12-23 | `nsw_legislation/SEPP-Sustainable-Buildings_2022_epi-2022-0521_CURRENT-2025-10-31_25pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 31 October 2025 |
| 2026-12-23 | `nsw_legislation/SEPP-Resilience-and-Hazards_2021_epi-2021-0730_CURRENT-2023-08-04_32pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 4 August 2023 |
| 2026-12-23 | `nsw_legislation/SEPP-Transport-and-Infrastructure_2021_epi-2021-0732_CURRENT-2026-11-06_432pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 6 November 2026 |
| 2026-12-23 | `nsw_legislation/SEPP-Biodiversity-and-Conservation_2021_epi-2021-0722_CURRENT-2026-12-11_156pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 11 December 2026 |
| 2026-12-23 | `all_councils/penrith_lep/Penrith-LEP_2010_epi-2010-0540_CURRENT-2026-11-17_201pp_saved-2026-12-23.pdf` | Verified in official text | legislation.nsw.gov.au, current version for 17 November 2026 |

## Not yet in this folder

Nothing from the 2026-12-23 gap list remains: the EP&A Act and Regulation, the Housing, Sustainable Buildings, Resilience and Hazards, Transport and Infrastructure and Biodiversity and Conservation SEPPs, Penrith LEP 2010 and the TfNSW Guide to Transport Impact Assessment are all saved above as current in-force whole PDFs, currency read from page 1 of each file.

Removed 2026-12-23 at the owner's instruction: `AU/NSW SEEP legislation.pdf` was not a PDF but a Google sign-in page saved as HTML with a .pdf name (1,309,744 bytes); it was moved to the Mac Trash. The real Drive copy it came from is the 2024 historical Housing SEPP saved under `_superseded/` above.
