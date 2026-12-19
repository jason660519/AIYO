# AIYO

AIYO is a toolchain for early-stage property development feasibility. Starting from a street address, it builds a georeferenced model of the existing site, tests development options on it, and presents the result as CAD drawing sets and an interactive 3D viewer. The first jurisdiction is New South Wales, Australia; Taipei is in progress.

Everything here is concept-stage design support. It is not for construction, and survey, planning and engineering holds are listed alongside every output.

| Ground level: driveway, hold zone and car lift | Basement B1: lift to assigned bay |
|---|---|
| ![EV approaching the car lift over the georeferenced orthophoto](docs/images/aiyo-ev-lift-ground.jpg) | ![EV driving from the lift to its basement bay](docs/images/aiyo-ev-lift-b1.jpg) |

## What it does

- **Existing site model.** It fits the lot to a drone orthophoto, applying grid convergence for true north. It then extracts poles, trees and neighbour roofs from the WebODM point cloud and checks each lot against the NSW cadastre. The result is a single JSON contract with a JSON Schema.
- **Neighbours by lot.** Each neighbouring lot has its own file, with its cadastral lot ID, boundary and measured massing. Development options choose which lots to show and which to amalgamate.
- **Development options.** Apartments, shop-top housing, boarding houses, childcare and joint ventures each declare their geometry and financial files in an `option.json`.
- **Parking and access.** A driverless-EV car-lift deck has a straight-in approach and no ramps. Bay layouts are checked for clashes, and driveway conflicts with poles and street trees are reported as FAIL.
- **Landscape.** A country-neutral deep-soil and planting layout is checked against state rules; for NSW that is ADG 3E-1.
- **Outputs.** A 79-sheet CAD register rendered to SVG, and a three.js viewer. The viewer covers sun studies, a section cut, layer and neighbour toggles, and the EV parking animation.

## Repository layout

| Path | Contents |
|---|---|
| `packages/All_Countries_Shared` | Georeferencing, cadastre client, landscape layout, drawing and massing helpers |
| `packages/Australia_New_South_Wales_Shared` | NSW planning data and controls |
| `services/AU/Australia_New_South_Wales_Existing_Site_Model_Service` | Point cloud and orthophoto to `existing_site_model.json` |
| `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service` | Drawing sheets, 3D payload, parking, local web server |
| `services/AU/..._Feasibility_Report_Service`, `..._Development_Application_Service` | Feasibility and DA document services |
| `apps/sheet_catalog` | Browser front end: sheet catalogue and 3D viewer |
| `docs/` | Architecture, design handbook, quality and pitfalls register |

Services never import each other. Shared code lives in `packages/`, and services exchange data through JSON contracts.

## Quick start

Python is managed with [uv](https://github.com/astral-sh/uv); Node is only used for front-end assets.

```sh
uv sync
uv run --all-packages python -m pytest packages/*/tests services/AU/*/tests

# Serve the drawing catalogue and 3D viewer for the bundled sample fixture
uv run --all-packages aiyo-draw serve --port 8765
# then open http://127.0.0.1:8765/3d
```

Case data such as drone surveys, point clouds and client folders lives in the git-ignored `local_workspace/` folder.

## Documentation

- [3D interactive site handbook](docs/02_design/3d_interactive_site_handbook.md): stages, coordinate systems, data sources and conflict checks
- [3D pitfalls register](docs/04_quality/3d_pitfalls_register.md): past mistakes, each tied to an automated guard
- [System architecture](docs/03_architecture/system_architecture.md)
- [Contributing](CONTRIBUTING.md)
- [Rules for AI assistants](AGENTS.md)
