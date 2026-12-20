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
- **Mistakes become tests.** Each modelling error found so far is recorded in a [pitfalls register](docs/04_quality/3d_pitfalls_register.md) and guarded by an automated test.
- **Continuous integration.** More than 400 automated tests, plus a visual diff of every changed drawing sheet on each pull request.
- **Modular services.** Site modelling, drawing, feasibility reporting and development application services are independent. They share code only through `packages/` and exchange data through JSON contracts.

## Scope and limitations

AIYO provides concept-stage screening, not certainty. It is not legal, planning, tax or financial advice, and its drawings are not for construction. Survey, planning and engineering holds are listed with every output so a qualified professional knows exactly what to verify next.

## Repository layout

| Path | Contents |
|---|---|
| `packages/All_Countries_Shared` | Georeferencing, cadastre client, landscape layout, drawing and massing helpers |
| `packages/Australia_New_South_Wales_Shared` | NSW planning data and controls |
| `services/AU/Australia_New_South_Wales_Existing_Site_Model_Service` | Point cloud and orthophoto to `existing_site_model.json` |
| `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service` | Drawing sheets, 3D payload, parking, local web server |
| `services/AU/..._Feasibility_Report_Service`, `..._Development_Application_Service` | Feasibility and development application document services |
| `apps/sheet_catalog` | Browser front end: sheet catalogue and 3D viewer |
| `docs/` | Requirements, design handbook, architecture and quality records |

## Quick start

Requires [uv](https://github.com/astral-sh/uv) for Python and npm for the viewer's front-end assets.

```sh
uv sync
uv run --all-packages python -m pytest packages/*/tests services/AU/*/tests

# Serve the drawing catalogue and 3D viewer for the bundled sample project
uv run --all-packages aiyo-draw serve --port 8765
# then open http://127.0.0.1:8765/3d
```

Client case data, such as drone surveys and point clouds, is kept out of the repository in the git-ignored `local_workspace/` folder.

## Documentation

- [Product vision and business models](docs/01_requirements/vision.md)
- [Product requirements](docs/01_requirements/product_requirements.md)
- [System architecture](docs/03_architecture/system_architecture.md)
- [3D interactive site handbook](docs/02_design/3d_interactive_site_handbook.md)
- [3D pitfalls register](docs/04_quality/3d_pitfalls_register.md)
- [Contributing](CONTRIBUTING.md) and [rules for AI assistants](AGENTS.md)

## About the name

AIYO is pronounced *āi-yō*, after the Mandarin interjection 哎呦: the small, pleased surprise at how far one address can take you.

## Contact

AIYO is looking for development partners, investors and first clients. For a feasibility study on a site, or to discuss a partnership, see the [case study and contact page](https://jason-resume-brown.vercel.app/property-feasibility-analysis.html).
