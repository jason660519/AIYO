# AIYO

**Address is all you need.** AIYO turns a single street address into an early-stage development feasibility study: a georeferenced model of the existing site, tested development options, a CAD drawing set and an interactive 3D model.

The first jurisdiction is New South Wales, Australia. Taipei is in development.

<table>
  <tr>
    <th width="50%">Ground level: straight-in driveway to the car lift</th>
    <th width="50%">Basement B1: from the lift to an assigned bay</th>
  </tr>
  <tr>
    <td><a href="docs/images/aiyo-ev-lift-ground.mp4"><img src="docs/images/aiyo-ev-lift-ground.webp" alt="Animated section through the 3D model: a driverless EV drives in from the street, boards the car lift and is lowered to the basement"></a></td>
    <td><a href="docs/images/aiyo-ev-lift-b1.mp4"><img src="docs/images/aiyo-ev-lift-b1.webp" alt="Animated top view of the B1 deck: the EV leaves the car lift and follows a straight route to its assigned bay"></a></td>
  </tr>
</table>

<sub>Rendered from the AIYO 3D viewer for the 64 Union Road, Penrith case study (concept stage). Click either animation for the full-resolution video.</sub>

## The problem

Before buying or committing to a development site, an investor, landowner or agent needs to know whether the site is worth a closer look. Today that first answer takes a planner, an architect and several weeks, and most sites fail on a single control that could have been found on day one.

AIYO answers that first question quickly and shows its working. Every figure is traced to its source, and every unknown is named rather than hidden.

## What AIYO produces

| Output | What it contains |
|---|---|
| **Site screening** | Zoning, permitted uses, height and FSR controls, heritage and flood flags for the lot, each with its data source and date |
| **Existing site model** | The lot fitted to a drone survey with true north corrected for grid convergence; poles, street trees and neighbouring roofs extracted from the point cloud; every neighbour checked against the NSW cadastre |
| **Development options** | Apartments, shop-top housing, boarding houses, childcare and joint-venture schemes, each tested against the same site model |
| **CAD drawing set** | A 79-sheet register rendered to SVG: site and floor plans, elevations, sections, parking, separation and compliance checks |
| **Interactive 3D model** | A browser viewer with sun studies, section cuts, neighbour and layer toggles, and parking and access animations |
| **Parking and access** | Car-lift and bay layouts checked for clashes with columns, poles and street trees; any conflict is reported as a failure, not a footnote |

## How it works

1. **Address to lot.** The address is resolved to its cadastral lot, and the planning controls for that lot are retrieved from public NSW sources.
2. **Existing site.** Drone imagery and point clouds become a single JSON site model, validated against a published JSON Schema.
3. **Options.** Each development option declares its geometry and assumptions in an `option.json` file and is checked against the site model.
4. **Outputs.** The drawing service renders the sheet register, and the viewer renders the same data in 3D, so drawings and model never drift apart.

## Engineering standards

- **Traceable data.** Every landmark carries its source and confidence. Survey and cadastre coordinate systems are never mixed without a datum transform.
- **Mistakes become tests.** Each modelling error found so far is recorded in a pitfalls register and guarded by an automated test.
- **Continuous integration.** More than 400 automated tests, plus a visual diff of every changed drawing sheet on each pull request.
- **Modular services.** Site modelling, drawing, feasibility reporting and development application services are independent. They share code only through shared packages and exchange data through JSON contracts.

## Scope and limitations

AIYO provides concept-stage screening, not certainty. It is not legal, planning, tax or financial advice, and its drawings are not for construction. Survey, planning and engineering holds are listed with every output so a qualified professional knows exactly what to verify next.

## Working with AIYO as a partner engineer

AIYO is built by a small core team with specialist partners. If you are a surveyor, planner, architect, structural or software engineer looking to collaborate, this repository is where you start.

**What you can see here.** Product requirements, the system architecture, every architecture decision record, the PostgreSQL schema and the third-party API specifications. Together they define the contracts the engine works to, so you can judge fit and scope a piece of work before signing anything.

**What stays private.** The engine source (drawing, feasibility, site model and development application services, standard packs, cost data and the 3D viewer) lives in a private repository. Partners get access per engagement, under a written agreement. See [ADR-002](docs/03_architecture/adr_002_data_storage_paywall_open_core.md) for why.

**Where partners help most today.**

| Area | Examples | Start with |
|---|---|---|
| Jurisdiction packs | Council and state planning controls for new LGAs or for Taipei, each value cited to its clause | [ADR-001](docs/03_architecture/adr_001_drawing_engine_layering.md), [`regulations/`](regulations/) |
| Geodata adapters | Elevation, cadastre, flood and heritage sources behind a single adapter contract | [Geodata API spec](docs/03_architecture/api_specification/third_party_geodata_api/elevation_and_site_context_api.md) |
| Drawing tools | Mark-up and PDF review integrations | [Drawing tool spec](docs/03_architecture/api_specification/third_party_drawing_tools/open_pdf_studio.json) |
| Professional review | Planning, survey and structural review of concept outputs | [Product requirements](docs/01_requirements/product_requirements.md) |
| Data and platform | Storage, entitlements and job orchestration | [Database schema](database/schemas/core_v1.sql), [ADR-002](docs/03_architecture/adr_002_data_storage_paywall_open_core.md) |

**How to engage.** Open an issue here for questions about the docs, schemas or API specifications, or get in touch through the [AIYO website](https://aiyo-site.vercel.app) to discuss an engagement. Pull requests to this repository follow [CONTRIBUTING.md](CONTRIBUTING.md): feature branches, Conventional Commits and English-only documents.

## Repository layout

| Path | Contents |
|---|---|
| [`docs/01_requirements/`](docs/01_requirements/) | Product vision, business models and requirements |
| [`docs/03_architecture/`](docs/03_architecture/) | System architecture, ADRs and third-party API specifications |
| [`docs/00_management/`](docs/00_management/) | Owner decision log and documentation map |
| [`database/schemas/`](database/schemas/) | PostgreSQL schema for projects, scenarios, compute jobs and artifacts (source of truth) |
| [`case_studies/`](case_studies/) | Public NSW development application records used as reference cases |
| [`regulations/`](regulations/) | Index of the planning and building regulations the engine follows |
| [`terminology/`](terminology/) | English to Traditional Chinese technical term registries |
| [`tools/en_to_entw_translation/`](tools/en_to_entw_translation/) | Translation tooling for bilingual documents |

Client case data, such as drone surveys and point clouds, never enters either repository.

## Licence

All rights reserved. This repository is published for reference and evaluation; see [LICENSE](LICENSE). Public records under `case_studies/` and `regulations/` remain under their publishers' terms.

## About the name

AIYO is pronounced *āi-yō*, after the Mandarin interjection 哎呦: the small, pleased surprise at how far one address can take you.

## Contact

AIYO is looking for development partners, investors and first clients. For a feasibility study on a site, or to discuss a partnership, visit the [AIYO website](https://aiyo-site.vercel.app). The 64 Union Road, Penrith work is written up as a [case study](https://jason-resume-brown.vercel.app/property-feasibility-analysis.html).
