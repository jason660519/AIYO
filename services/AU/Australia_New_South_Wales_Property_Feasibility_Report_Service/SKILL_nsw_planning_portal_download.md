# NSW Planning Portal download (指定地址全資料)

Use when the user asks to download all NSW Planning Portal / Spatial Viewer
documents for a specific NSW address into a specified folder (often on their
Mac Google Drive), with an md report. Full cross-platform prompt:
`~/workspace/your_files/指定地址下載All_NSW Planning Portal Data_Prompt.md`.

## Workflow (fast + token-saving)

1. Confirm target folder exists on the Mac (`files.list`); create subfolders:
   `00_Prompt-and-Skill`, `01_Search-Results_and_LEP`, `02_SEPP`,
   `03_Development-Control-Plans`, `04_Contribution-Plans`,
   `05_Contribution-Plans_Portal-live-extra` (only if live list differs),
   `06_Housing-and-Productivity-Contribution`.
2. Parallelise discovery, never serialise:
   - Live browser: Spatial Viewer search for the address, expand ALL panels
     (Search Results incl. collapsed, [State Environmental Planning Policy (SEPP)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#sepp-zh), [Development Control Plan (DCP)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#dcp-zh), Contribution, [Housing and Productivity Contribution (HPC)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#hpc-zh)),
     generate + download the Property Report, toggle Flood Planning and
     Bush Fire Prone Land layers and report overlay on the lot.
     Wait for "Fetching results..." to finish — panels can show a stale list
     first, then refresh. If the user's screenshot list differs from the live
     list, download BOTH and report the discrepancy.
   - Subagents in parallel: (a) SEPP in-force texts + EPI numbers,
     (b) DCP + contribution plan PDFs (check council site for newer versions;
     Portal labels are often stale), (c) [Local Environmental Plan (LEP)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#lep-zh) instrument/maps, [Building Sustainability Index (BASIX)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#basix-zh) maps,
     HPC order/maps, Regional Plan, bushfire/flood official sources.
3. Download by script, not browser clicks: build a manifest
   (folder, filename, verbatim URL, portal title, note), batch-download with
   Python `requests` streaming to staging, verify HTTP 200 + `%PDF` magic +
   size + SHA256, write `_download-results.json`. Only use URLs that appeared
   verbatim in tool output; never construct/guess URLs.
4. legislation.nsw.gov.au usually blocks scripted downloads (Cloudflare 403).
   Try `…/view/whole/pdf/inforce/current/<epi-id>`; if blocked, save a
   `.url`/link `.md` per SEPP and mark it in the report — never claim a
   download that did not happen. Use in-force current text, never as-made
   skeletal versions.
5. Transfer verified files to the Mac target folder (`files.write` with
   `vm_path`, ≤50 MB each), then list the Mac folder to verify.
6. Write `00_下載報告_<地址>_<日期>.md` in the target root: property basics,
   key-controls table (flag standard-vs-actual contradictions, e.g. lot-size
   standard larger than the lot), full download table with source URLs and
   applicability, missing-items table with reasons, list discrepancies,
   purpose-based key findings + next steps (e.g. order s10.7(2)+(5);
   Spatial Viewer layers do not replace it), disclaimer line.
7. Reply with only: key data, file count/total size, missing items, report
   location. Do not paste the whole report.

## Applicability rules

- Contribution Plans are LGA-based: flag each as could-apply /
  geographically cannot apply (other precinct) / check boundary map.
  Download all as requested, but never present a precinct plan as applying
  to the address.
- DCP: Portal version labels may be years stale; also fetch the council
  current version, name files with version dates, mark `_CURRENT`.
- Regional Plan layer may lag reality (Greater Sydney Region Plan was
  revoked 13 Aug 2026, replaced by The Sydney Plan, while the layer still
  says "Greater Sydney") — verify currency.
- Flood/bushfire layer absence is an indication only; s10.7 certificate is
  authoritative. Say so.

## Known EPI numbers (verify each run, they get amended)

Housing epi-2021-0714; Biodiversity and Conservation epi-2021-0722;
Industry and Employment epi-2021-0723; Planning Systems epi-2021-0724;
Primary Production epi-2021-0729; Resilience and Hazards epi-2021-0730;
Resources and Energy epi-2021-0731; Transport and Infrastructure
epi-2021-0732; Codes epi-2008-0572; Sustainable Buildings epi-2022-0521.
Penrith LEP 2010 epi-2010-0540.
