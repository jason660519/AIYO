# Packages (Shared Code Libraries)

> **Important:** This directory contains **shared executable code packages** (Python / Node.js libraries with `src/`, `tests/`, `pyproject.toml`, or `package.json`) that are imported by multiple services under `services/`.
>
> **Do NOT place raw PDFs, DA case studies, or standalone building regulation documents here.**
> - Contributing a DA / planning case study? Place it in [`case_studies/`](../case_studies/) and follow [`CONTRIBUTING.md`](../CONTRIBUTING.md).
> - Contributing building/planning regulation references or Markdown guides? Place them in `regulations/<Country>/<State>/` (e.g., `regulations/AU/NSW/`, `regulations/TW/TPE/`).

## Current Packages

| Package | Status | Purpose |
| --- | --- | --- |
| [`All_Countries_Shared`](./All_Countries_Shared/) | Active | Cross-country shared Python/Node utilities and preview tooling (`aiyo_all_countries_shared`) |
| [`Australia_New_South_Wales_Shared`](./Australia_New_South_Wales_Shared/) | Active | NSW shared code library: public data adapters, spatial checks, land-use rule tables, and council tables (`aiyo_au_nsw_shared`) |
| [`Taiwan_Taipei_City_Shared`](./Taiwan_Taipei_City_Shared/) | Scaffold | Reserved placeholder for future Taipei City shared code library (`tw-tpe`); not yet implemented |

## Rules for Adding or Modifying Packages

1. A package belongs here only when its code or structured lookup tables are **imported by two or more services** (or explicitly planned as a jurisdiction runtime library).
2. Every active package must include a manifest (`pyproject.toml` and/or `package.json`), `src/`, and `tests/`.
3. Follow the repo-wide English ASCII naming rule in [`CONTRIBUTING.md`](../CONTRIBUTING.md).
