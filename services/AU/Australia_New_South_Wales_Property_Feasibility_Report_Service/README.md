# AI Property Development Feasibility Platform

**G0 synthetic CLI** · From the root after [setup](../../README.md), send one [request](schemas/intake/request-v1.json) on stdin. Start with version and query alone to list candidates. Try 1 Demo Lane (single), 2 Demo Lane (two lots), 4 Demo Lane (unsupported) or a fixture Lot/DP. Include or exclude each candidate exactly once.

```sh
echo '{"version":"g0.v1","query":"2 Demo Lane","purpose":"Housing","included":["2/DP100"],"excluded":["3/DP100"]}' | npm run --silent g0 --workspace @aiyo/australia_new_south_wales_property_feasibility_report_service
```

Review the [result](schemas/intake/result-v1.json). For `confirmation_required`, resend the same fields with `"confirm":"<revision>"` using the returned hash. Check status even on exit 0. Invalid input exits 2. Eligibility simulates the scope check only. Nothing is stored or billed.

**G1 synthetic CLI** · Send one [screening request](schemas/screening/request-v1.json) on stdin.

```sh
echo '{"version":"g1.v1","query":"5 Clean Lane","purpose":"Housing"}' | npm run --silent g1 --workspace @aiyo/australia_new_south_wales_property_feasibility_report_service
```

Try 1 Demo Lane (conflicting FSR and a failed flood layer, delivery blocked), 4 Demo Lane (unsupported), 6 Excluded Lane (every option excluded) or 5 Clean Lane (one option worth investigating). A completed [result](schemas/screening/result-v1.json) prints a `revision`; feed it to the report step.

```sh
npm run --silent g1 --workspace @aiyo/australia_new_south_wales_property_feasibility_report_service < request.json | npm run --silent report --workspace @aiyo/australia_new_south_wales_property_feasibility_report_service -- --out ./out --address "5 Clean Lane"
```

The report writes a merged PDF, `01_Address_Match.json` and `Sources.csv` sharing one report ID, revision and parcel IDs, then prints a manifest with their SHA-256 hashes. Screening returns only `worth_investigating`, `conditional_on_unknown`, `conditional_on_conflict` or `likely_excluded`; capacity stays `concept`. A missing critical check blocks delivery instead of reading as no risk. The one exception is a flood map gap, which the report discloses as `FLOOD NOT CHECKED`. Nothing is stored or billed.

**Layout** · This folder is one service. Shared code lives in `packages/`.

| Folder | Holds |
|---|---|
| [src](src) | Screening workflows, reports, intake and commissioning |
| [schemas](schemas) | Request and result formats |
| [tests](tests) | Service tests |
| [All countries shared](../../packages/All_Countries_Shared/README.md) | Evidence rules, intake model, PDF writer and massing preview |
| [NSW shared](../../packages/Australia_New_South_Wales_Shared/README.md) | Public data, spatial checks, land use rules and Penrith tables |

Run NSW commands from the repository root:

```sh
uv run --all-packages --locked python -B -m aiyo_au_nsw_feasibility_report.workflows.screen "64 Union Road Penrith" --out /tmp/screen
```

This service belongs to [AIYO Property](../../README.md). It helps a client decide whether a site warrants further study. It shares the Property workspace and has no independent deployment command.

**First proposed paid milestone** — G0 confirms parcels, exclusions and scope. G1 screening documents candidate uses, reasons for exclusion, missing evidence and the next checks. A recommendation to stop can be a valid outcome.

Use the [service PRD](docs/prd.md) for acceptance criteria, the [report catalogue](docs/report-catalogue.md) for deliverables and the [study process](AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md) for case gates. A massing preview alone cannot establish approved capacity.

Read [service instructions](AGENTS.md) and the [Property handoff index](../../governance/property/dev-logs/INDEX.md). Run `npm test --workspace @aiyo/australia_new_south_wales_property_feasibility_report_service` at the repository root for structural checks. These checks do not render models or validate planning conclusions.

**DA blank forms** · Blank official forms for every lodgement pathway (common / local DA / [State significant development (SSD)](../../governance/property/docs/TECHNICAL_TERMS.md#ssd) / [Complying development certificate (CDC)](../../governance/property/docs/TECHNICAL_TERMS.md#cdc) / integrated) are registered in [templates/blank-forms/00-index.md](templates/blank-forms/00-index.md). Copy a blank form into the case folder and fill the copy; the downloaded official PDFs stay local-only.

**Terminology** · Authoritative term and abbreviation definitions live in [terms.en.json](../../governance/property/docs/terms.en.json) and [TECHNICAL_TERMS.md](../../governance/property/docs/TECHNICAL_TERMS.md); newcomers start with the [terminology guide](TERMINOLOGY_GUIDE.md). Rules for writing and linking abbreviations are in [project-terminology section 6](../../governance/project-terminology.md).
